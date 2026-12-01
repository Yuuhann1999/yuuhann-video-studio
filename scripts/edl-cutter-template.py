#!/usr/bin/env python3
"""
Portable Waveform-Precision EDL Cutter + Triple-Track Synchronizer + Remotion Timeline Compiler
for 1.25x raw screen-recording / talking-head re-edits (Lane B).

Key capabilities:
1. 10ms RMS waveform energy edge-snapping & automatic internal breath/dead-air excision
   (tightens any internal pause >= 0.22s down to a crisp ~0.07s micro-breath in lockstep
   across audio, 1080p full-screen recording, and 360x360 webcam PIP).
2. Pitch-preserved 1.25x speed + highpass(85Hz) + gentle room denoise(afftdn) + compression
   + smooth cosine (qsin) 12ms/14ms anti-click micro-fades + per-scene -16 LUFS loudnorm.
3. Outputs locked 30fps CFR H.264 screen & PIP MP4s, 48kHz stereo MP3, and frame-accurate
   Remotion `edlTimeline.json` with merged subtitles and beat marks.

Customize `build_cut_spec()` and pass --src / --remotion-dir / --pip-crop per project.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
from typing import Any, Dict, List, Tuple

import numpy as np

FPS = 30
SPEED = 1.25
CHAP_FRAMES = 0        # Set e.g. 42 if prepending a chapter card before each scene
OUTRO_TAIL_FRAMES = 0  # Set e.g. 144 if appending a normalized channel outro.mp4

# Acoustic silence-tightening parameters (1.0x source seconds)
MIN_INTERNAL_SILENCE_1X = 0.22  # Any internal pause >= 0.22s gets tightened
KEEP_TAIL_1X = 0.045            # Preserve natural consonant/vowel decay
KEEP_HEAD_1X = 0.025            # Preserve initial plosive attack
MIN_SPEECH_ISLAND_1X = 0.08     # Drop isolated mouth clicks / inhale blips < 80ms

# Example webcam crop inside Screen Studio capture; measure a sample frame before running!
# Follow up with `stabilize-pip.py --shape circle|squircle` if Screen Studio auto-scales PIP.
DEFAULT_PIP_CROP = "crop=300:300:50:728,scale=360:360"
SCREEN_VF = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#F6F4F0"


def run(cmd: List[str]) -> str:
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr[-1200:]}")
    return res.stdout


def probe_duration(path: pathlib.Path) -> float:
    out = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ])
    return float(out.strip())


def compute_rms_curve(src_video: pathlib.Path) -> Tuple[np.ndarray, float]:
    """Compute 10ms-resolution RMS dB curve and adaptive speech energy threshold."""
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(src_video), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 160  # 10ms at 16kHz
    n_frames = len(samples) // hop
    frames = samples[: n_frames * hop].reshape(n_frames, hop)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(frames**2, axis=1)) + 1e-7)
    p15 = float(np.percentile(rms_db, 15))
    p85 = float(np.percentile(rms_db, 85))
    speech_thresh = max(p15 + 12.0, p85 - 22.0)
    print(f"RMS analysis: floor(p15)={p15:.1f}dB, speech(p85)={p85:.1f}dB, thresh={speech_thresh:.1f}dB")
    return rms_db, speech_thresh


def refine_span_with_rms(
    rs: float,
    re_sec: float,
    rms_db: np.ndarray,
    speech_thresh: float,
    tighten_internal: bool = True,
) -> List[Tuple[float, float]]:
    """
    Snap [rs, re_sec] to acoustic speech boundaries (10ms precision) and automatically
    excise internal dead pauses / breaths >= MIN_INTERNAL_SILENCE_1X.
    """
    n_tot = len(rms_db)
    i0 = max(0, int(round(rs * 100)))
    i1 = min(n_tot, int(round(re_sec * 100)))
    if i1 <= i0 + 5:
        return [(rs, re_sec)]

    seg_active = rms_db[i0:i1] >= speech_thresh
    if not np.any(seg_active):
        return [(rs, re_sec)]

    active_idx = np.where(seg_active)[0]
    first_act = int(active_idx[0])
    last_act = int(active_idx[-1]) + 1

    trim_start = max(rs, (i0 + first_act) * 0.01 - KEEP_HEAD_1X)
    trim_end = min(re_sec, (i0 + last_act) * 0.01 + KEEP_TAIL_1X)
    if trim_end - trim_start < 0.08:
        return [(rs, re_sec)]

    if not tighten_internal:
        return [(round(trim_start, 3), round(trim_end, 3))]

    j0 = max(0, int(round(trim_start * 100)))
    j1 = min(n_tot, int(round(trim_end * 100)))
    act = rms_db[j0:j1] >= speech_thresh

    islands: List[List[int]] = []
    in_sp = False
    s0 = 0
    for idx, val in enumerate(act):
        if val and not in_sp:
            in_sp = True
            s0 = idx
        elif not val and in_sp:
            in_sp = False
            islands.append([s0, idx])
    if in_sp:
        islands.append([s0, len(act)])

    if not islands:
        return [(round(trim_start, 3), round(trim_end, 3))]

    min_gap_frames = int(round(MIN_INTERNAL_SILENCE_1X * 100))
    merged: List[List[int]] = [islands[0]]
    for isl in islands[1:]:
        if isl[0] - merged[-1][1] < min_gap_frames:
            merged[-1][1] = isl[1]
        else:
            merged.append(isl)

    min_isl_frames = int(round(MIN_SPEECH_ISLAND_1X * 100))
    clean = [m for m in merged if (m[1] - m[0]) >= min_isl_frames] or merged

    spans: List[Tuple[float, float]] = []
    for a, b in clean:
        sa = max(trim_start, (j0 + a) * 0.01 - KEEP_HEAD_1X)
        sb = min(trim_end, (j0 + b) * 0.01 + KEEP_TAIL_1X)
        if spans and sa <= spans[-1][1] + 0.02:
            spans[-1] = (spans[-1][0], round(sb, 3))
        else:
            spans.append((round(sa, 3), round(sb, 3)))

    return spans or [(round(trim_start, 3), round(trim_end, 3))]


def build_cut_spec() -> List[Dict[str, Any]]:
    """
    Replace these example raw 1.0x [start, end] EDL chunks with word-accurate ranges
    from `faster-whisper` after deleting stumbles, fillers ("然后/好的/那么"), and repeats.

    Each chunk tuple:
      (raw_start_sec, raw_end_sec, mark_tag, post_gap_1x_sec, subtitle_lines)
    where subtitle_lines is a list of:
      (frac_start_0_to_1, frac_end_0_to_1, display_text, highlight_keywords_or_None)
    """
    return [
        {
            "id": "s01_intro",
            "title": "Opening Hook",
            "chapter": None,
            "need_screen": True,
            "need_pip": True,
            "chunks": [
                (2.04, 6.66, "s01_hello", 0.04, [
                    (0.0, 1.0, "朋友们大家好，今天分享一套实战视频工作流", ["实战视频工作流"]),
                ]),
                (10.80, 15.44, "s01_demo", 0.08, [
                    (0.0, 1.0, "直接看它在真实项目里的剪辑与动效表现", ["真实项目"]),
                ]),
            ],
        },
    ]


def cut_chunk_files(
    src_video: pathlib.Path,
    edl_dir: pathlib.Path,
    tmp_dir: pathlib.Path,
    scene_spec: Dict[str, Any],
    pip_crop: str,
    rms_db: np.ndarray,
    speech_thresh: float,
    tighten_silence: bool,
) -> Dict[str, Any]:
    sid = scene_spec["id"]
    chunks = scene_spec["chunks"]
    need_screen = scene_spec.get("need_screen", True)
    need_pip = scene_spec.get("need_pip", True)

    audio_parts: List[pathlib.Path] = []
    screen_parts: List[pathlib.Path] = []
    pip_parts: List[pathlib.Path] = []

    cursor_sec = 0.0
    subtitles: List[Dict[str, Any]] = []
    chunk_marks: Dict[str, int] = {}
    micro_idx = 0
    total_excised = 0.0

    for idx, (rs, re_sec, tag, post_gap_1x, lines) in enumerate(chunks):
        chunk_marks[tag] = round(cursor_sec * FPS)
        chunk_start = cursor_sec

        micro_spans = (
            refine_span_with_rms(rs, re_sec, rms_db, speech_thresh, tighten_internal=True)
            if tighten_silence
            else [(rs, re_sec)]
        )
        total_excised += max(0.0, (re_sec - rs) - sum(b - a for a, b in micro_spans))

        for ms0, ms1 in micro_spans:
            a_out = tmp_dir / f"{sid}_{micro_idx:03d}_a.wav"
            run([
                "ffmpeg", "-y", "-ss", f"{ms0:.3f}", "-to", f"{ms1:.3f}", "-i", str(src_video),
                "-vn",
                "-af", (
                    f"atempo={SPEED},"
                    "highpass=f=85,"
                    "afftdn=nr=6:nf=-52,"
                    "acompressor=threshold=-20dB:ratio=2.6:attack=5:release=60,"
                    "volume=4.0dB,"
                    "afade=t=in:st=0:d=0.012:curve=qsin,"
                    "areverse,afade=t=in:st=0:d=0.014:curve=qsin,areverse"
                ),
                "-ar", "48000", "-ac", "2", str(a_out),
            ])
            cdur = probe_duration(a_out)
            audio_parts.append(a_out)

            if need_screen:
                s_out = tmp_dir / f"{sid}_{micro_idx:03d}_scr.mp4"
                run([
                    "ffmpeg", "-y", "-ss", f"{ms0:.3f}", "-to", f"{ms1:.3f}", "-i", str(src_video),
                    "-an",
                    "-vf", f"{SCREEN_VF},setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}",
                    "-t", f"{cdur:.4f}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast",
                    str(s_out),
                ])
                screen_parts.append(s_out)

            if need_pip:
                p_out = tmp_dir / f"{sid}_{micro_idx:03d}_pip.mp4"
                run([
                    "ffmpeg", "-y", "-ss", f"{ms0:.3f}", "-to", f"{ms1:.3f}", "-i", str(src_video),
                    "-an",
                    "-vf", f"{pip_crop},setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}",
                    "-t", f"{cdur:.4f}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "fast",
                    str(p_out),
                ])
                pip_parts.append(p_out)

            cursor_sec += cdur
            micro_idx += 1

        chunk_dur = cursor_sec - chunk_start
        for f0, f1, txt, hl in lines:
            st_f = round((chunk_start + f0 * chunk_dur) * FPS)
            en_f = max(st_f + 6, round((chunk_start + f1 * chunk_dur) * FPS) - 1)
            if subtitles and subtitles[-1]["text"] == txt and st_f <= subtitles[-1]["endFrame"] + 3:
                subtitles[-1]["endFrame"] = en_f
            else:
                subtitles.append({"startFrame": st_f, "endFrame": en_f, "text": txt, "highlights": hl or []})

        if post_gap_1x > 0:
            gap_sec = round(post_gap_1x / SPEED, 4)
            gap_a = tmp_dir / f"{sid}_{idx:02d}_gap.wav"
            run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", f"{gap_sec:.4f}", str(gap_a),
            ])
            audio_parts.append(gap_a)

            if need_screen and screen_parts:
                gap_s = tmp_dir / f"{sid}_{idx:02d}_scr_gap.mp4"
                run([
                    "ffmpeg", "-y", "-sseof", "-0.05", "-i", str(screen_parts[-1]),
                    "-vf", f"tpad=stop_mode=clone:stop_duration={gap_sec:.4f},trim=duration={gap_sec:.4f},fps={FPS}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast", str(gap_s),
                ])
                screen_parts.append(gap_s)

            if need_pip and pip_parts:
                gap_p = tmp_dir / f"{sid}_{idx:02d}_pip_gap.mp4"
                run([
                    "ffmpeg", "-y", "-sseof", "-0.05", "-i", str(pip_parts[-1]),
                    "-vf", f"tpad=stop_mode=clone:stop_duration={gap_sec:.4f},trim=duration={gap_sec:.4f},fps={FPS}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "fast", str(gap_p),
                ])
                pip_parts.append(gap_p)

            cursor_sec += gap_sec

    concat_a_txt = tmp_dir / f"{sid}_audio_list.txt"
    concat_a_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in audio_parts), encoding="utf-8")
    final_audio = edl_dir / f"{sid}_audio.mp3"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_a_txt),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", str(final_audio),
    ])

    final_dur = probe_duration(final_audio)
    speech_frames = max(30, round(final_dur * FPS))

    if need_screen and screen_parts:
        concat_s_txt = tmp_dir / f"{sid}_scr_list.txt"
        concat_s_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in screen_parts), encoding="utf-8")
        final_scr = edl_dir / f"{sid}_screen.mp4"
        run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_s_txt),
            "-vf", f"fps={FPS}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-g", "15",
            "-movflags", "+faststart", str(final_scr),
        ])

    if need_pip and pip_parts:
        concat_p_txt = tmp_dir / f"{sid}_pip_list.txt"
        concat_p_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in pip_parts), encoding="utf-8")
        final_pip = edl_dir / f"{sid}_pip.mp4"
        run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_p_txt),
            "-vf", f"fps={FPS}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-g", "15",
            "-movflags", "+faststart", str(final_pip),
        ])

    chap = scene_spec.get("chapter")
    chap_offset = CHAP_FRAMES if chap else 0
    total_frames = chap_offset + speech_frames
    print(f"  {sid:18s}: dur={final_dur:.2f}s ({total_frames}f), micro_segs={micro_idx}, excised={total_excised:.2f}s")

    return {
        "id": sid,
        "title": scene_spec["title"],
        "chapter": chap,
        "chapterFrames": chap_offset,
        "speechFrames": speech_frames,
        "durationInFrames": total_frames,
        "marks": {k: v + chap_offset for k, v in chunk_marks.items()},
        "subtitles": [
            {
                "startFrame": s["startFrame"] + chap_offset,
                "endFrame": s["endFrame"] + chap_offset,
                "text": s["text"],
                "highlights": s["highlights"],
            }
            for s in subtitles
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile waveform-tightened 1.25x EDL media + Remotion timeline JSON.")
    parser.add_argument("--src", type=pathlib.Path, required=True, help="Raw 1.0x source MP4 recording")
    parser.add_argument("--remotion-dir", type=pathlib.Path, default=pathlib.Path("./remotion-app"), help="Remotion project directory")
    parser.add_argument("--pip-crop", type=str, default=DEFAULT_PIP_CROP, help="FFmpeg crop+scale filter for webcam PIP")
    parser.add_argument("--outro-frames", type=int, default=OUTRO_TAIL_FRAMES, help="Appended outro length in frames")
    parser.add_argument("--no-tighten-silence", action="store_true", help="Disable automatic 10ms RMS internal silence tightening")
    args = parser.parse_args()

    edl_dir = args.remotion_dir / "public" / "edl"
    timeline_json = args.remotion_dir / "src" / "data" / "edlTimeline.json"
    tmp_dir = args.remotion_dir.parent / "tmp_cuts"
    edl_dir.mkdir(parents=True, exist_ok=True)
    timeline_json.parent.mkdir(parents=True, exist_ok=True)
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    rms_db, speech_thresh = compute_rms_curve(args.src)
    specs = build_cut_spec()
    scenes_out = []
    global_subs = []
    cursor_f = 0

    for sc in specs:
        res = cut_chunk_files(
            args.src, edl_dir, tmp_dir, sc, args.pip_crop,
            rms_db, speech_thresh, tighten_silence=not args.no_tighten_silence,
        )
        res["startFrame"] = cursor_f
        res["endFrame"] = cursor_f + res["durationInFrames"]
        for s in res["subtitles"]:
            global_subs.append({
                "startFrame": cursor_f + s["startFrame"],
                "endFrame": cursor_f + s["endFrame"],
                "text": s["text"],
                "highlights": s["highlights"],
            })
        scenes_out.append(res)
        cursor_f = res["endFrame"]

    scenes_out[-1]["durationInFrames"] += 12
    scenes_out[-1]["endFrame"] += 12
    cursor_f += 12

    payload = {
        "fps": FPS,
        "mainEndFrame": cursor_f,
        "outroFrames": args.outro_frames,
        "totalFrames": cursor_f + args.outro_frames,
        "scenes": {s["id"]: s for s in scenes_out},
        "sceneOrder": [s["id"] for s in scenes_out],
        "subtitles": global_subs,
    }
    timeline_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"EDL DONE: Main={cursor_f/FPS:.2f}s ({cursor_f}f), Total={(cursor_f + args.outro_frames)/FPS:.2f}s")


if __name__ == "__main__":
    main()
