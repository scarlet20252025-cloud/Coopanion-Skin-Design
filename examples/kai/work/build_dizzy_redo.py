"""Assemble the image-model dizziness face into slot 8; retain every other adopted pixel."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from build_portraits import reaction_window

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'work/dizzy-redo'
TEX = ROOT / 'pack/kai/tex'
INDEX = 8


def replace(atlas, frame, width, height):
    atlas.paste(frame, (INDEX % 4 * width, INDEX // 4 * height))


def main():
    fit = json.loads((ART / 'registration.json').read_text('utf-8'))
    standing = Image.open(TEX / 'costume-portraits-v2.png').convert('RGBA')
    seated = Image.open(TEX / 'seat-head-v2.png').convert('RGBA')
    standing_base = np.array(Image.open(ART / 'dizzy-current.png').convert('RGBA'))
    painted = np.array(Image.open(ART / 'dizzy-generated.png').convert('RGBA').resize(
        (700, 704), Image.Resampling.LANCZOS))
    painted = cv2.warpAffine(painted, np.array(fit['standing_transform'], np.float32), (700, 704),
                             flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REPLICATE)
    # The established complete-face window includes both brows, eyes and mouth.
    # No outlines or expression pixels are procedurally drawn here.
    window = reaction_window((400, 440, 3), 'dizzy')
    base = standing_base[270:670, 195:635, :3].astype(np.float32)
    donor = painted[270:670, 195:635, :3].astype(np.float32)
    delta = (donor - base) * window
    result = standing_base.copy()
    result[270:670, 195:635, :3] = np.clip(np.rint(base + delta), 0, 255).astype(np.uint8)
    replace(standing, Image.fromarray(result), 700, 704)

    seat_neutral = np.array(Image.open(ART / 'seated-dizzy-current.png').convert('RGBA'))
    offset_x, offset_y = fit['seated_face_origin']
    seat_paint = np.array(Image.open(ART / 'seated-dizzy-generated.png').convert('RGBA').resize(
        (930, 720), Image.Resampling.LANCZOS))
    seat_paint = cv2.warpAffine(seat_paint, np.array(fit['seated_head_transform'], np.float32),
                               (930, 720), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                               borderMode=cv2.BORDER_REPLICATE)
    target = seat_neutral[offset_y:offset_y + 400, offset_x:offset_x + 440, :3]
    seat_donor = seat_paint[offset_y:offset_y + 400, offset_x:offset_x + 440, :3]
    target[:] = np.clip(np.rint(target * (1 - window) + seat_donor * window), 0, 255).astype(np.uint8)
    replace(seated, Image.fromarray(seat_neutral), 930, 720)
    standing.save(TEX / 'costume-portraits-v2.png')
    seated.save(TEX / 'seat-head-v2.png')
    Image.fromarray(result).save(ART / 'dizzy-adopted-standing.png')
    Image.fromarray(seat_neutral).save(ART / 'dizzy-adopted-seated.png')
    print('Replaced dizziness slot 8 in standing/seated atlases; other slots and alpha preserved')


if __name__ == '__main__':
    main()
