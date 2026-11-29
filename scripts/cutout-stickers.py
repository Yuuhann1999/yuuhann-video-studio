#!/usr/bin/env python3
"""
Flood-fill exterior white background from PNG stickers while keeping interior
whites (eyes, glasses highlights, coffee mug, fur) 100% opaque.

Usage:
  python3 cutout-stickers.py <input_png> <output_png>
"""

import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image


def is_bg_candidate(rgb: np.ndarray) -> np.ndarray:
    """Near-white low-chroma pixel mask: R,G,B >= 242 and max-min <= 16."""
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    return (r >= 242) & (g >= 242) & (b >= 242) & ((cmax - cmin) <= 16)


def exterior_floodfill(candidate: np.ndarray) -> np.ndarray:
    """4-connected BFS starting from all 4 image borders through candidate pixels."""
    h, w = candidate.shape
    ext = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if candidate[0, x] and not ext[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if candidate[h - 1, x] and not ext[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(1, h - 1):
        if candidate[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if candidate[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        y, x = q.popleft()
        if y > 0 and candidate[y - 1, x] and not ext[y - 1, x]:
            ext[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and candidate[y + 1, x] and not ext[y + 1, x]:
            ext[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and candidate[y, x - 1] and not ext[y, x - 1]:
            ext[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and candidate[y, x + 1] and not ext[y, x + 1]:
            ext[y, x + 1] = True
            q.append((y, x + 1))

    return ext


def dilate4(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def dilate8(mask: np.ndarray) -> np.ndarray:
    d4 = dilate4(mask)
    out = d4.copy()
    out[1:, 1:] |= d4[:-1, :-1]
    out[1:, :-1] |= d4[:-1, 1:]
    out[:-1, 1:] |= d4[1:, :-1]
    out[:-1, :-1] |= d4[1:, 1:]
    return out


def cutout_sticker(input_path: Path, output_path: Path, pad: int = 24) -> tuple[int, int]:
    im = Image.open(input_path).convert("RGBA")
    arr = np.array(im, dtype=np.uint8)
    rgb = arr[:, :, :3].astype(np.int16)

    cand = is_bg_candidate(rgb)
    ext = exterior_floodfill(cand)

    # Ring 1 (directly adjacent to exterior bg) and Ring 2 (~1.5px soft edge zone)
    d1 = dilate4(ext) & (~ext)
    d2 = dilate8(ext) & (~ext) & (~d1)

    alpha = np.full(ext.shape, 255.0, dtype=np.float32)
    alpha[ext] = 0.0

    # Soften anti-aliased fringe pixels along exterior silhouette
    lum = (rgb[:, :, 0] * 0.299 + rgb[:, :, 1] * 0.587 + rgb[:, :, 2] * 0.114).astype(np.float32)
    chroma = (np.max(rgb, axis=2) - np.min(rgb, axis=2)).astype(np.float32)

    # For pixels right on the 1px boundary: fade neutral bright fringe smoothly, keep dark outlines crisp
    fringe1 = d1 & (lum > 180.0) & (chroma < 32.0)
    fade1 = np.clip((250.0 - lum) / (250.0 - 170.0), 0.12, 1.0)
    alpha[fringe1] = 255.0 * fade1[fringe1]

    # Gentle half-step feather for very bright outer halo on 1.5px diagonal ring
    fringe2 = d2 & (lum > 225.0) & (chroma < 20.0)
    fade2 = np.clip((254.0 - lum) / (254.0 - 205.0), 0.55, 1.0)
    alpha[fringe2] = 255.0 * fade2[fringe2]

    # Decontaminate white background bleed from partially transparent boundary pixels
    out_rgba = arr.copy().astype(np.float32)
    mask_decontam = (alpha > 0.0) & (alpha < 254.0)
    a_norm = np.where(mask_decontam, np.maximum(alpha / 255.0, 0.25), 1.0)
    for c in range(3):
        ch = out_rgba[:, :, c]
        recovered = (ch - 255.0 * (1.0 - a_norm)) / a_norm
        out_rgba[:, :, c] = np.where(mask_decontam, np.clip(recovered, 0.0, 255.0), ch)

    out_rgba[:, :, 3] = np.clip(np.round(alpha), 0, 255)
    res_arr = out_rgba.astype(np.uint8)

    # Trim excess transparent outer borders, keep tidy transparent padding
    nz = np.argwhere(res_arr[:, :, 3] > 8)
    if len(nz) > 0:
        y0, x0 = nz.min(axis=0)
        y1, x1 = nz.max(axis=0) + 1
        cropped = res_arr[y0:y1, x0:x1]
        ch, cw = cropped.shape[:2]
        padded = np.zeros((ch + pad * 2, cw + pad * 2, 4), dtype=np.uint8)
        padded[pad : pad + ch, pad : pad + cw] = cropped
        res_im = Image.fromarray(padded, mode="RGBA")
    else:
        res_im = Image.fromarray(res_arr, mode="RGBA")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    res_im.save(output_path, format="PNG", optimize=True)
    return res_im.size


def main() -> None:
    if len(sys.argv) < 3 or len(sys.argv) % 2 == 0:
        print("Usage: cutout-stickers.py <input1> <output1> [<input2> <output2> ...]", file=sys.stderr)
        sys.exit(2)

    pairs = list(zip(sys.argv[1::2], sys.argv[2::2]))
    for src, dst in pairs:
        size = cutout_sticker(Path(src), Path(dst))
        print(f"Cutout saved: {dst} ({size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
