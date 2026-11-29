#!/usr/bin/env python3
"""
Portable EDL cutter + asset normalizer + Remotion timeline/subtitle compiler
for 1.25x raw screen-recording / talking-head re-edits (Lane B).

Converts selected word-timestamp EDL ranges cleanly to locked 30fps CFR (H.264)
& 48kHz stereo MP3 at pitch-preserved 1.25x speed, generating a frame-accurate
Remotion `edlTimeline.json` with synchronized subtitle highlights and chunk marks.

Customize `build_cut_spec()` and paths via CLI arguments for each project.
"""

import argparse
import json
import pathlib
import shutil
import subprocess
from typing import Any, Dict, List

FPS = 30
SPEED = 1.25
CHAP_FRAMES = 42       # 1.4s snappy dark/light chapter card
OUTRO_TAIL_FRAMES = 0  # Set e.g. 115 if appending a normalized channel outro.mp4

# Example webcam squircle crop inside a 1976x1080 Screen Studio capture.
# Adjust coordinates after inspecting a sample frame; follow up with stabilize-pip.py
# if Screen Studio dynamically scales the webcam PIP between large/small states.
DEFAULT_PIP_CROP = "crop=332:332:55:689,scale=360:360"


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


def build_cut_spec() -> List[Dict[str, Any]]:
    """
    Replace these example raw 1.0x [start, end] EDL chunks with intervals derived
    from your `faster-whisper` word-level ASR output.

    Each chunk tuple:
      (raw_start_sec, raw_end_sec, mark_tag, post_gap_1x_sec, subtitle_lines)
    where subtitle_lines is a list of:
      (frac_start_0_to_1, frac_end_0_to_1, display_text, highlight_keywords_or_None)
    """
    return [
        {
            "id": "s00_hook",
            "title": "Cold Open Hook",
            "chapter": None,
            "need_pip": True,
            "chunks": [
                (120.00, 125.50, "s00_hook_stat", 0.08, [
                    (0.0, 1.0, "开场直接甩出最反直觉的实测结果！", ["最反直觉"]),
                ]),
            ],
        },
        {
            "id": "s01_intro",
            "title": "Topic & Method Intro",
            "chapter": {"num": "01", "title": "实测对比", "subtitle": "ROUND 01 · BENCHMARK"},
            "need_pip": True,
            "chunks": [
                (4.20, 12.80, "s01_welcome", 0.06, [
                    (0.0, 0.50, "今天用同一套标准测试几个高频工作流", ["同一套标准"]),
                    (0.50, 1.0, "直接看它们在真实任务里的表现差距", ["真实任务"]),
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
) -> Dict[str, Any]:
    sid = scene_spec["id"]
    chunks = scene_spec["chunks"]
    need_pip = scene_spec.get("need_pip", True)

    audio_parts: List[pathlib.Path] = []
    pip_parts: List[pathlib.Path] = []

    cursor_sec = 0.0
    subtitles: List[Dict[str, Any]] = []
    chunk_marks: Dict[str, int] = {}

    for idx, (rs, re_sec, tag, post_gap_1x, lines) in enumerate(chunks):
        chunk_marks[tag] = round(cursor_sec * FPS)

        # 1.25x pitch-preserved voiceover + highpass + gentle compression + 10ms anti-click fades
        a_out = tmp_dir / f"{sid}_{idx:02d}_a.wav"
        run([
            "ffmpeg", "-y", "-ss", f"{rs:.3f}", "-to", f"{re_sec:.3f}", "-i", str(src_video),
            "-vn",
            "-af", (
                f"atempo={SPEED},"
                "highpass=f=85,"
                "acompressor=threshold=-20dB:ratio=2.8:attack=5:release=60,"
                "volume=4.5dB,"
                "afade=t=in:st=0:d=0.010,"
                "areverse,afade=t=in:st=0:d=0.012,areverse"
            ),
            "-ar", "48000", "-ac", "2", str(a_out),
        ])
        chunk_dur = probe_duration(a_out)
        audio_parts.append(a_out)

        for f0, f1, txt, hl in lines:
            st_f = round((cursor_sec + f0 * chunk_dur) * FPS)
            en_f = max(st_f + 8, round((cursor_sec + f1 * chunk_dur) * FPS) - 1)
            subtitles.append({
                "startFrame": st_f,
                "endFrame": en_f,
                "text": txt,
                "highlights": hl or [],
            })

        if need_pip:
            p_out = tmp_dir / f"{sid}_{idx:02d}_pip.mp4"
            run([
                "ffmpeg", "-y", "-ss", f"{rs:.3f}", "-to", f"{re_sec:.3f}", "-i", str(src_video),
                "-an",
                "-vf", f"{pip_crop},setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "fast",
                str(p_out),
            ])
            pip_parts.append(p_out)

        cursor_sec += chunk_dur

        if post_gap_1x > 0:
            gap_sec = round(post_gap_1x / SPEED, 4)
            gap_a = tmp_dir / f"{sid}_{idx:02d}_gap.wav"
            run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", f"{gap_sec:.4f}", str(gap_a),
            ])
            audio_parts.append(gap_a)
            if need_pip and pip_parts:
                gap_p = tmp_dir / f"{sid}_{idx:02d}_pip_gap.mp4"
                run([
                    "ffmpeg", "-y", "-sseof", "-0.04", "-i", str(pip_parts[-1]),
                    "-vf", f"tpad=stop_mode=clone:stop_duration={gap_sec:.4f},trim=duration={gap_sec:.4f},fps={FPS}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "fast",
                    str(gap_p),
                ])
                pip_parts.append(gap_p)
            cursor_sec += gap_sec

    concat_a_txt = tmp_dir / f"{sid}_audio_list.txt"
    concat_a_txt.write_text("\n".join(f"file '{p}'" for p in audio_parts), encoding="utf-8")
    final_audio = edl_dir / f"{sid}_audio.mp3"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_a_txt),
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", str(final_audio),
    ])

    final_dur = probe_duration(final_audio)
    speech_frames = max(30, round(final_dur * FPS))

    if need_pip and pip_parts:
        concat_p_txt = tmp_dir / f"{sid}_pip_list.txt"
        concat_p_txt.write_text("\n".join(f"file '{p}'" for p in pip_parts), encoding="utf-8")
        final_pip = edl_dir / f"{sid}_pip.mp4"
        run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_p_txt),
            "-vf", f"fps={FPS}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-g", "15",
            "-movflags", "+faststart", str(final_pip),
        ])

    chap = scene_spec["chapter"]
    chap_offset = CHAP_FRAMES if chap else 0
    total_frames = chap_offset + speech_frames

    return {
        "id": sid,
        "title": scene_spec["title"],
        "chapter": chap,
        "chapterFrames": chap_offset,
        "speechFrames": speech_frames,
        "durationInFrames": total_frames,
        "chunkMarks": {k: v + chap_offset for k, v in chunk_marks.items()},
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
    parser = argparse.ArgumentParser(description="Compile 1.25x EDL media + Remotion timeline JSON.")
    parser.add_argument("--src", type=pathlib.Path, required=True, help="Raw 1.0x source MP4 recording")
    parser.add_argument("--remotion-dir", type=pathlib.Path, default=pathlib.Path("./remotion"), help="Remotion project directory")
    parser.add_argument("--pip-crop", type=str, default=DEFAULT_PIP_CROP, help="FFmpeg crop+scale filter for webcam PIP")
    parser.add_argument("--outro-frames", type=int, default=OUTRO_TAIL_FRAMES, help="Appended outro length in frames")
    args = parser.parse_args()

    edl_dir = args.remotion_dir / "public" / "edl"
    timeline_json = args.remotion_dir / "src" / "edlTimeline.json"
    tmp_dir = args.remotion_dir.parent / "tmp_cuts"
    edl_dir.mkdir(parents=True, exist_ok=True)
    timeline_json.parent.mkdir(parents=True, exist_ok=True)
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    specs = build_cut_spec()
    scenes_out = []
    global_subs = []
    cursor_f = 0

    for sc in specs:
        res = cut_chunk_files(args.src, edl_dir, tmp_dir, sc, args.pip_crop)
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
        print(f"  {res['id']:18s}: start={res['startFrame']:4d}, dur={res['durationInFrames']:4d}f")

    # Add trailing 18f warm cushion before channel outro or fadeout
    scenes_out[-1]["durationInFrames"] += 18
    scenes_out[-1]["endFrame"] += 18
    cursor_f += 18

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
