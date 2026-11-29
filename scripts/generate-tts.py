#!/usr/bin/env python3
"""
Portable Microsoft Edge-TTS voiceover & timestamp generator for yuuhann-video-studio.

Requires:
  - Python >= 3.10 and `edge-tts` (`pip install edge-tts`)
  - `ffmpeg` and `ffprobe` on PATH (`brew install ffmpeg` on macOS)

Examples:
  # List Chinese neural voices
  python3 scripts/generate-tts.py --list-voices --filter zh-CN

  # Single line quick test
  python3 scripts/generate-tts.py "先看效果，再看拆解。" \
    --voice zh-CN-YunxiNeural --rate +18% --normalize -o out.mp3

  # Script file -> line-locked timing.json + SRT + normalized MP3
  python3 scripts/generate-tts.py \
    --text-file script.txt --by-line \
    --voice zh-CN-YunxiNeural --rate +18% --gap 0.14 --normalize \
    --srt narration.srt --timing-json timing.json -o narration.mp3
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

try:
    import edge_tts
except ImportError:
    edge_tts = None  # Checked inside main() so --help still works cleanly

TICK_SECONDS = 10_000_000.0  # Edge-TTS boundary timestamps use 100ns ticks


def require_dependencies() -> None:
    """Verify edge-tts and ffmpeg/ffprobe are available before running synthesis."""
    if edge_tts is None:
        print(
            "Error: Python package 'edge-tts' is not installed.\n"
            "Install it with: pip install edge-tts",
            file=sys.stderr,
        )
        raise SystemExit(1)
    for binary in ("ffmpeg", "ffprobe"):
        if shutil.which(binary) is None:
            print(
                f"Error: '{binary}' not found on PATH.\n"
                "Install FFmpeg first (e.g. `brew install ffmpeg` on macOS).",
                file=sys.stderr,
            )
            raise SystemExit(1)


def split_text_chunks(text: str, max_chars: int) -> list[str]:
    """Split long narration by paragraph and punctuation without exceeding max_chars."""
    chunks: list[str] = []
    for raw_para in text.splitlines():
        para = raw_para.strip()
        if not para:
            continue
        if len(para) <= max_chars:
            chunks.append(para)
            continue
        parts = re.split(r"(?<=[。！？.!?;；\n])\s*", para)
        buf = ""
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if len(part) > max_chars:
                if buf:
                    chunks.append(buf)
                    buf = ""
                for i in range(0, len(part), max_chars):
                    chunks.append(part[i : i + max_chars])
            elif not buf:
                buf = part
            elif len(buf) + 1 + len(part) <= max_chars:
                buf = f"{buf} {part}"
            else:
                chunks.append(buf)
                buf = part
        if buf:
            chunks.append(buf)
    return chunks


def probe_duration(path: Path) -> float:
    """Return exact media duration in seconds via ffprobe."""
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def format_srt_time(seconds: float) -> str:
    """Format seconds as SRT timestamp HH:MM:SS,mmm."""
    total_ms = max(0, int(round(seconds * 1000)))
    ms = total_ms % 1000
    total_s = total_ms // 1000
    secs = total_s % 60
    total_m = total_s // 60
    mins = total_m % 60
    hours = total_m // 60
    return f"{hours:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def write_srt(cues: list[dict[str, Any]], srt_path: Path) -> None:
    """Write sequential cues [{'text', 'start', 'duration'}] to an SRT file."""
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    for idx, cue in enumerate(cues, start=1):
        start_s = float(cue["start"])
        end_s = start_s + float(cue["duration"])
        clean_text = " ".join(str(cue["text"]).splitlines()).strip()
        lines.append(f"{idx}\n{format_srt_time(start_s)} --> {format_srt_time(end_s)}\n{clean_text}\n")
    srt_path.write_text("\n".join(lines), encoding="utf-8")


async def synth_one_clip(
    text: str,
    out_mp3: Path,
    voice: str,
    rate: str,
    pitch: str,
    volume: str,
    retries: int,
) -> list[dict[str, Any]]:
    """Synthesize a single chunk with retries and return any boundary timings."""
    last_err: Exception | None = None
    for attempt in range(retries + 1):
        try:
            communicate = edge_tts.Communicate(
                text,
                voice=voice,
                rate=rate,
                volume=volume,
                pitch=pitch,
                boundary="SentenceBoundary",
            )
            boundaries: list[dict[str, Any]] = []
            with out_mp3.open("wb") as audio_fh:
                async for msg in communicate.stream():
                    msg_type = msg.get("type")
                    if msg_type == "audio":
                        audio_fh.write(msg["data"])
                    elif msg_type in ("SentenceBoundary", "WordBoundary"):
                        offset_s = float(msg.get("offset", 0)) / TICK_SECONDS
                        dur_s = float(msg.get("duration", 0)) / TICK_SECONDS
                        seg_text = str(msg.get("text", "")).strip()
                        if seg_text:
                            boundaries.append(
                                {
                                    "text": seg_text,
                                    "start": offset_s,
                                    "duration": dur_s,
                                }
                            )
            if not out_mp3.exists() or out_mp3.stat().st_size == 0:
                raise RuntimeError("Received empty audio stream from Edge-TTS.")
            return boundaries
        except Exception as err:
            last_err = err
            if attempt < retries:
                await asyncio.sleep(0.8 * (2**attempt))
    raise RuntimeError(f"Edge-TTS synthesis failed after {retries + 1} attempts: {last_err}")


def render_final_audio(
    clip_paths: list[Path],
    gap_sec: float,
    output_path: Path,
    fmt: str,
    normalize: bool,
    tmp_dir: Path,
) -> None:
    """Concatenate MP3 clips with clean PCM intermediate gaps, optional loudnorm, and export."""
    wav_parts: list[Path] = []
    silence_wav = tmp_dir / "silence.wav"
    if gap_sec > 0 and len(clip_paths) > 1:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "anullsrc=r=48000:cl=mono",
                "-t",
                f"{gap_sec:.6f}",
                "-c:a",
                "pcm_s16le",
                str(silence_wav),
            ],
            capture_output=True,
            check=True,
        )

    concat_list = tmp_dir / "concat.txt"
    with concat_list.open("w", encoding="utf-8") as fh:
        for idx, clip in enumerate(clip_paths):
            wav_clip = tmp_dir / f"part_{idx:04d}.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(clip),
                    "-ar",
                    "48000",
                    "-ac",
                    "1",
                    "-c:a",
                    "pcm_s16le",
                    str(wav_clip),
                ],
                capture_output=True,
                check=True,
            )
            wav_parts.append(wav_clip)
            fh.write(f"file '{wav_clip.as_posix()}'\n")
            if gap_sec > 0 and idx < len(clip_paths) - 1:
                fh.write(f"file '{silence_wav.as_posix()}'\n")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    af_filters = []
    if normalize:
        af_filters.append("loudnorm=I=-16:TP=-1.5:LRA=9")

    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list)]
    if af_filters:
        cmd.extend(["-af", ",".join(af_filters)])

    if fmt == "wav":
        cmd.extend(["-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(output_path)])
    else:
        cmd.extend(["-ar", "48000", "-ac", "2", "-b:a", "192k", "-c:a", "libmp3lame", str(output_path)])

    subprocess.run(cmd, capture_output=True, check=True)


async def list_matching_voices(filter_str: str | None) -> None:
    """Print available Edge-TTS neural voices, optionally filtered by substring."""
    voices = await edge_tts.list_voices()
    needle = filter_str.lower() if filter_str else None
    matched = []
    for v in voices:
        short = v.get("ShortName", "")
        locale = v.get("Locale", "")
        gender = v.get("Gender", "")
        friendly = v.get("FriendlyName", "")
        hay = f"{short} {locale} {gender} {friendly}".lower()
        if needle and needle not in hay:
            continue
        matched.append((short, locale, gender, friendly))
    for short, locale, gender, friendly in sorted(matched):
        print(f"{short:34s}  {locale:10s}  {gender:8s}  {friendly}")
    print(f"\nTotal matched voices: {len(matched)}")


async def run_synthesis(args: argparse.Namespace) -> None:
    """Synthesize script text, preserve exact timeline alignment, and write outputs."""
    if args.text_file:
        raw_text = Path(args.text_file).read_text(encoding="utf-8")
    elif args.text:
        raw_text = args.text
    else:
        raise SystemExit("Error: provide either positional text or --text-file.")

    if args.by_line:
        units = [line.strip() for line in raw_text.splitlines() if line.strip()]
    else:
        units = split_text_chunks(raw_text, max_chars=args.max_chars)

    if not units:
        raise SystemExit("Error: input text is empty.")

    output_path = Path(args.output)
    fmt = args.format
    if not fmt:
        fmt = "wav" if output_path.suffix.lower() == ".wav" else "mp3"

    with tempfile.TemporaryDirectory(prefix="yuuhann_tts_") as td:
        tmp_dir = Path(td)
        clip_paths: list[Path] = []
        cues: list[dict[str, Any]] = []
        cursor = 0.0

        for idx, unit_text in enumerate(units):
            clip_mp3 = tmp_dir / f"raw_{idx:04d}.mp3"
            boundaries = await synth_one_clip(
                text=unit_text,
                out_mp3=clip_mp3,
                voice=args.voice,
                rate=args.rate,
                pitch=args.pitch,
                volume=args.volume,
                retries=args.retries,
            )
            dur = probe_duration(clip_mp3)
            clip_paths.append(clip_mp3)

            if args.by_line or not boundaries:
                cues.append(
                    {
                        "text": unit_text,
                        "start": round(cursor, 3),
                        "duration": round(dur, 3),
                    }
                )
            else:
                for b in boundaries:
                    b_start = cursor + b["start"]
                    b_dur = b["duration"] if b["duration"] > 0 else max(0.05, dur - b["start"])
                    cues.append(
                        {
                            "text": b["text"],
                            "start": round(b_start, 3),
                            "duration": round(b_dur, 3),
                        }
                    )

            cursor += dur + (args.gap if idx < len(units) - 1 else 0.0)

        render_final_audio(
            clip_paths=clip_paths,
            gap_sec=args.gap,
            output_path=output_path,
            fmt=fmt,
            normalize=args.normalize,
            tmp_dir=tmp_dir,
        )

    final_dur = probe_duration(output_path)
    if args.srt:
        write_srt(cues, Path(args.srt))
    if args.timing_json:
        timing_path = Path(args.timing_json)
        timing_path.parent.mkdir(parents=True, exist_ok=True)
        timing_path.write_text(json.dumps(cues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "output": os.path.abspath(output_path),
        "voice": args.voice,
        "rate": args.rate,
        "format": fmt,
        "units": len(units),
        "cues": len(cues),
        "duration_sec": round(final_dur, 3),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Synthesize natural AI narration via Microsoft Edge-TTS with optional SRT & Remotion timing JSON."
    )
    parser.add_argument("text", nargs="?", help="Inline text to synthesize (omit if using --text-file)")
    parser.add_argument("--text-file", help="Path to UTF-8 narration script")
    parser.add_argument("--voice", default="zh-CN-YunxiNeural", help="Edge-TTS neural voice ID (default: zh-CN-YunxiNeural)")
    parser.add_argument("--rate", default="+18%", help="Speech rate adjustment, e.g. +18%%, +25%%, +0%%")
    parser.add_argument("--pitch", default="+0Hz", help="Pitch adjustment, e.g. +0Hz, -2Hz")
    parser.add_argument("--volume", default="+0%", help="Volume adjustment, e.g. +0%%")
    parser.add_argument("--by-line", action="store_true", help="Treat each non-empty line in --text-file as one timing cue")
    parser.add_argument("--gap", type=float, default=0.14, help="Silence gap (seconds) between units (default: 0.14)")
    parser.add_argument("--max-chars", type=int, default=280, help="Max characters per chunk when not using --by-line")
    parser.add_argument("--normalize", action="store_true", help="Apply FFmpeg EBU R128 loudness normalization (-16 LUFS)")
    parser.add_argument("--format", choices=("mp3", "wav"), help="Output format (auto-detected from -o extension if omitted)")
    parser.add_argument("--srt", help="Output path for SRT subtitle file")
    parser.add_argument("--timing-json", help="Output path for Remotion-compatible timing JSON")
    parser.add_argument("-o", "--output", default="narration.mp3", help="Output audio path (default: narration.mp3)")
    parser.add_argument("--list-voices", action="store_true", help="List available Edge-TTS neural voices and exit")
    parser.add_argument("--filter", help="Substring filter for --list-voices (e.g. zh-CN or en-US)")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts per unit on transient network errors")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    require_dependencies()
    if args.list_voices:
        asyncio.run(list_matching_voices(args.filter))
        return
    asyncio.run(run_synthesis(args))


if __name__ == "__main__":
    main()
