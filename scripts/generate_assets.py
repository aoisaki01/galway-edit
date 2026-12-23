"""Generate reusable high-resolution editorial plates for headless AE & Python edits:
- rc_graph_paper.png: warm archival graph paper with subtle fiber grain, dust specks & vignette
- lcd_rgb_triad_1920x1080.png: calibrated physical RGB subpixel triad + black-matrix Multiply mask
- vignette_61.png & bottom_shade.png: clean studio vignette & lower-third caption shade overlays
"""

import argparse
from pathlib import Path
import cv2
import numpy as np


def make_graph_paper(out_path: Path, width: int = 1920, height: int = 1080, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    img = np.zeros((height, width, 3), dtype=np.float32)
    img[:, :, 0] = 215.0  # B (#DFDDD7)
    img[:, :, 1] = 221.0  # G
    img[:, :, 2] = 223.0  # R

    grain = rng.normal(0.0, 2.8, (height, width)).astype(np.float32)
    grain_soft = cv2.GaussianBlur(grain, (0, 0), 1.4)
    for ch in range(3):
        img[:, :, ch] += grain_soft * 1.4 + grain * 0.45

    step = 46
    grid_col = np.array([187.0, 194.0, 197.0], dtype=np.float32)
    for x in range(23, width, step):
        img[:, x : x + 2, :] = img[:, x : x + 2, :] * 0.55 + grid_col * 0.45
    for y in range(23, height, step):
        img[y : y + 2, :, :] = img[y : y + 2, :, :] * 0.55 + grid_col * 0.45

    for _ in range(42):
        sx = int(rng.integers(60, width - 60))
        sy = int(rng.integers(60, height - 60))
        rad = int(rng.choice([1, 2, 2, 3]))
        col = (int(rng.integers(75, 115)), int(rng.integers(80, 120)), int(rng.integers(95, 140)))
        cv2.circle(img, (sx, sy), rad, col, -1, cv2.LINE_AA)

    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    dx = (xx - width * 0.5) / (width * 0.54)
    dy = (yy - height * 0.5) / (height * 0.56)
    dist2 = dx * dx + dy * dy
    vig = np.clip(1.0 - 0.24 * np.power(np.clip(dist2 - 0.15, 0.0, 4.0), 1.35), 0.62, 1.0)
    img *= vig[:, :, None]
    cv2.imwrite(str(out_path), np.clip(img, 0, 255).astype(np.uint8))


def make_lcd_rgb_triad(out_path: Path, width: int = 1920, height: int = 1080) -> None:
    """Physical RGB subpixel triad + horizontal black-matrix mask for Multiply blend inside Monitor Precomps."""
    tile = np.full((6, 6, 3), 210, dtype=np.float32)  # BGR
    # Vertical R, G, B subpixel columns (subtle physical tint + inter-column dark matrix)
    tile[:, 0:2, :] = [155, 165, 255]  # R subpixel
    tile[:, 2:4, :] = [160, 255, 165]  # G subpixel
    tile[:, 4:6, :] = [255, 165, 155]  # B subpixel
    tile[:, 5, :] *= 0.80              # thin vertical subpixel gap
    tile[5, :, :] *= 0.62              # horizontal scanline black matrix
    mask = np.tile(tile, (height // 6 + 1, width // 6 + 1, 1))[:height, :width]
    cv2.imwrite(str(out_path), np.clip(mask, 0, 255).astype(np.uint8))


def make_vignette(out_path: Path, width: int = 1920, height: int = 1080) -> None:
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    dx = (xx - width * 0.5) / (width * 0.52)
    dy = (yy - height * 0.48) / (height * 0.55)
    alpha = np.clip((dx * dx + dy * dy - 0.32) * 1.05, 0.0, 1.0) ** 1.35
    bgra = np.zeros((height, width, 4), dtype=np.uint8)
    bgra[:, :, 3] = np.clip(alpha * 190, 0, 255).astype(np.uint8)
    cv2.imwrite(str(out_path), bgra)


def make_bottom_shade(out_path: Path, width: int = 1920, height: int = 1080) -> None:
    yy = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    alpha = np.clip((yy - 0.52) / 0.48, 0.0, 1.0) ** 1.5
    bgra = np.zeros((height, width, 4), dtype=np.uint8)
    bgra[:, :, 3] = np.repeat(np.clip(alpha * 225, 0, 255).astype(np.uint8), width, axis=1)
    cv2.imwrite(str(out_path), bgra)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out_dir", type=Path, help="Destination folder for generated PNG plates.")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    make_graph_paper(args.out_dir / "rc_graph_paper.png", args.width, args.height)
    make_lcd_rgb_triad(args.out_dir / "lcd_rgb_triad_1920x1080.png", args.width, args.height)
    make_vignette(args.out_dir / "vignette_61.png", args.width, args.height)
    make_bottom_shade(args.out_dir / "bottom_shade.png", args.width, args.height)
    print(f"Generated 4 editorial plates in {args.out_dir}")


if __name__ == "__main__":
    main()
