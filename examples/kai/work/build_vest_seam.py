"""Export only the repaired vest seams from the registered costume donor."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image


PROJECT = Path(__file__).resolve().parents[1]
DONOR = PROJECT / "work" / "arm-art" / "vest-seam-donor.png"
OUTPUT = PROJECT / "pack" / "kai" / "tex" / "standing-vest-repair.png"
CROP_X, CROP_Y, WIDTH, HEIGHT = 465, 673, 450, 428
PATCH = (155, 77, 315, 332)
REGISTRATION = np.array([
    [0.99763721, 0.00096321828, 0.35552895],
    [-0.0029373695, 1.0032201, 0.55571938],
], dtype=np.float32)


def seam_band(x, y, centers_x, centers_y, radius):
    distance = np.abs(x - np.interp(y, centers_y, centers_x))
    crossfade = np.clip((radius - distance) / 4, 0, 1)
    end_fade = np.clip(np.minimum(y - centers_y[0], centers_y[-1] - y) / 9, 0, 1)
    return crossfade * end_fade


def main():
    with Image.open(DONOR) as image:
        raw = np.array(image.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS))
    rgb = cv2.warpAffine(raw, REGISTRATION, (WIDTH, HEIGHT), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    y, x = np.ogrid[CROP_Y:CROP_Y + HEIGHT, CROP_X:CROP_X + WIDTH]
    near = seam_band(x, y,
        (662, 663, 665, 665, 665, 663, 658, 654, 651, 650, 646, 644, 640, 635, 631),
        (749, 764, 780, 810, 835, 857, 880, 896, 911, 925, 942, 957, 975, 991, 1005), 12)
    far = seam_band(x, y, (759, 760, 760, 762, 764, 766, 768, 771),
                    (780, 792, 803, 816, 830, 847, 864, 883), 9)
    # A single opaque vest surface spans the old head/torso and torso/skirt
    # joins so neither exposes a straight line when the host canvas stretches.
    vest_rows = (775, 804, 838, 868, 906, 940)
    left = np.interp(y, vest_rows, (667, 656, 656, 650, 646, 639))
    right = np.interp(y, vest_rows, (754, 759, 765, 769, 776, 779))
    horizontal = np.clip(np.minimum(x - left, right - x) / 6, 0, 1)
    vertical = np.clip(np.minimum(y - 775, 940 - y) / 12, 0, 1)
    coverage = np.maximum(np.maximum(near, far), horizontal * vertical)
    repaired = Image.fromarray(rgb)
    repaired.putalpha(Image.fromarray(np.rint(coverage * 255).astype(np.uint8)))
    pending = OUTPUT.with_suffix(".tmp")
    repaired.crop(PATCH).save(pending, format="PNG")
    pending.replace(OUTPUT)


if __name__ == "__main__":
    main()
