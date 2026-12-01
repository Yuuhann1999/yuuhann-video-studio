#!/usr/bin/env python3
"""
Stabilize Screen Studio webcam PIP clips (360x360 cropped around the large PIP area)
where Screen Studio dynamically toggles between LARGE and SMALL (anchored bottom-left)
modes during playback.

Supports BOTH shapes:
  - --shape squircle (default): rounded-square webcam PIP (~332x332 <-> ~218x218)
  - --shape circle: circular webcam PIP (~294px <-> ~204px), cropping tight inner squares
    (330x330 LARGE / 224x224 SMALL) so ZERO white page bleed or curved drop-shadow appears.

Usage:
  python3 stabilize-pip.py <input.mp4> [output.mp4] [--shape squircle|circle] [--ref-mp4 <large_ref.mp4>] [--ref-frame 100]
"""

import argparse
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def read_raw_rgb(mp4: Path, size: int = 360) -> np.ndarray:
    raw = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp4),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    frame_bytes = size * size * 3
    if len(raw) == 0 or len(raw) % frame_bytes != 0:
        raise RuntimeError(f"Unexpected raw byte count {len(raw)} for {size}x{size} video: {mp4}")
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, size, size, 3)


def dilate_mask(raw_small: np.ndarray, dilate_frames: int = 6) -> np.ndarray:
    n = len(raw_small)
    small = raw_small.copy()
    for d in range(-dilate_frames, dilate_frames + 1):
        if d < 0:
            small[: n + d] |= raw_small[-d:]
        elif d > 0:
            small[d:] |= raw_small[: n - d]
    return small


def auto_pick_large_ref(frames: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Infer neutral indoor ceiling/corner patch from smoothest low-chroma LARGE candidate frames."""
    tl = frames[:, 25:75, 25:75]
    tr = frames[:, 25:75, 265:325]
    tl_mean = tl.mean(axis=(1, 2))
    tr_mean = tr.mean(axis=(1, 2))
    tl_std = tl.std(axis=(1, 2)).mean(axis=1)
    tr_std = tr.std(axis=(1, 2)).mean(axis=1)

    tr_chroma = np.ptp(tr_mean, axis=1)
    tr_lum = tr_mean.mean(axis=1)
    score = tl_std + tr_std + tr_chroma * 0.8 + np.where((tr_lum > 45) & (tr_lum < 190), 0.0, 50.0)
    best_idx = np.argsort(score)[: max(1, min(15, len(frames) // 10))]
    return tl_mean[best_idx].mean(axis=0), tr_mean[best_idx].mean(axis=0)


def compute_squircle_schedule(
    frames: np.ndarray,
    tl_ref: np.ndarray,
    tr_ref: np.ndarray,
    dilate_frames: int = 6,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    tl_dist = np.linalg.norm(frames[:, 25:75, 25:75].mean(axis=(1, 2)) - tl_ref, axis=1)
    tr_dist = np.linalg.norm(frames[:, 25:75, 265:325].mean(axis=(1, 2)) - tr_ref, axis=1)
    raw_small = (tr_dist > 19.0) | (tl_dist > 23.0)
    small = dilate_mask(raw_small, dilate_frames=dilate_frames)

    x0 = np.where(small, 14.0, 16.0)
    y0 = np.where(small, 136.0, 16.0)
    sz = np.where(small, 210.0, 328.0)
    return x0, y0, sz, small


def compute_circle_schedule(
    frames: np.ndarray,
    dilate_frames: int = 6,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Detect LARGE vs SMALL circular Screen Studio PIP per frame:
    - In LARGE state, upper-right inside circle (x=248..292, y=68..112) and top-center (x=155..205, y=24..56)
      show smooth low-chroma indoor wall/ceiling (lum ~70..195, chroma < 24, std < 26).
    - In SMALL state, those patches fall outside the circle onto bright webpage or high-contrast UI.
    """
    patch = frames[:, 68:112, 248:292]
    p_mean = patch.mean(axis=(1, 2))
    p_lum = p_mean.mean(axis=1)
    p_chroma = np.ptp(p_mean, axis=1)
    p_std = patch.std(axis=(1, 2)).mean(axis=1)

    top_p = frames[:, 24:56, 155:205]
    t_lum = top_p.mean(axis=(1, 2, 3))
    t_std = top_p.std(axis=(1, 2)).mean(axis=1)

    is_large = (
        (p_lum > 70) & (p_lum < 192) & (p_chroma < 24) & (p_std < 26)
        & (t_lum > 70) & (t_lum < 195) & (t_std < 26)
    )
    small = dilate_mask(~is_large, dilate_frames=dilate_frames)

    # Tight inner squares strictly inside the circular mask (anchored bottom-left)
    x0 = np.where(small, 14.0, 14.0)
    y0 = np.where(small, 124.0, 16.0)
    sz = np.where(small, 224.0, 330.0)
    return x0, y0, sz, small


def stabilize(
    in_path: Path,
    out_path: Path,
    shape: str = "squircle",
    ref_mp4: Path | None = None,
    ref_frame: int = 100,
    fps: int = 30,
) -> None:
    frames = read_raw_rgb(in_path, size=360)

    if shape == "circle":
        x0, y0, sz, small = compute_circle_schedule(frames)
    else:
        if ref_mp4 is not None:
            ref_frames = read_raw_rgb(ref_mp4, size=360)
            idx = min(max(0, ref_frame), len(ref_frames) - 1)
            tl_ref = ref_frames[idx, 25:75, 25:75].mean(axis=(0, 1))
            tr_ref = ref_frames[idx, 25:75, 265:325].mean(axis=(0, 1))
        else:
            tl_ref, tr_ref = auto_pick_large_ref(frames)
        x0, y0, sz, small = compute_squircle_schedule(frames, tl_ref, tr_ref)

    tmp_out = out_path.with_suffix(".stabilized_tmp.mp4")
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "360x360",
            "-framerate",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-g",
            "15",
            "-movflags",
            "+faststart",
            str(tmp_out),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    assert proc.stdin is not None
    for i in range(len(frames)):
        xi = int(round(x0[i]))
        yi = int(round(y0[i]))
        si = int(round(sz[i]))
        crop = Image.fromarray(frames[i, yi : yi + si, xi : xi + si]).resize(
            (360, 360), Image.Resampling.BICUBIC
        )
        proc.stdin.write(np.asarray(crop).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed while encoding stabilized PIP: {out_path}")

    tmp_out.replace(out_path)
    print(f"Stabilized ({shape}) {out_path.name}: {len(frames)}f total, {int(small.sum())}f SMALL / {len(frames) - int(small.sum())}f LARGE")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stabilize Screen Studio webcam PIP MP4s (360x360).")
    parser.add_argument("input_mp4", type=Path, help="Input 360x360 PIP MP4")
    parser.add_argument("output_mp4", nargs="?", type=Path, help="Optional output MP4 (defaults to in-place)")
    parser.add_argument("--shape", choices=["squircle", "circle"], default="squircle", help="Webcam PIP shape (default: squircle)")
    parser.add_argument("--ref-mp4", type=Path, default=None, help="Optional known LARGE PIP MP4 for squircle ceiling color ref")
    parser.add_argument("--ref-frame", type=int, default=100, help="Frame index in --ref-mp4 (default: 100)")
    args = parser.parse_args()

    out_path = args.output_mp4 or args.input_mp4
    stabilize(args.input_mp4, out_path, shape=args.shape, ref_mp4=args.ref_mp4, ref_frame=args.ref_frame)


if __name__ == "__main__":
    main()
