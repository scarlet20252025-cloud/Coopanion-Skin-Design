"""Register the painted seated pose to the standing face and common floor."""

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from build_portraits import COLUMNS, FACE_DELTAS, FRAMES, INPUT_BOX, MASTER, REACTION_FRAMES, expressions, fade_window, mix, reaction_window


WORK = Path(__file__).resolve().parent / "pose-art"
TEXTURES = WORK.parents[1] / "pack" / "kai" / "tex"
MATCH_BOX = (493, 365, 932, 670)
FLOOR = 1258


def gray(image):
    return cv2.cvtColor(image[:, :, :3].copy(), cv2.COLOR_RGB2GRAY)


def place_pose(master, raw):
    x, y, right, bottom = MATCH_BOX
    reference = gray(master[y:bottom, x:right])
    stable = np.zeros(reference.shape, np.uint8)
    stable[:145] = 255
    stable[:, 20:66] = 255
    stable[:, 397:] = 255
    stable[264:] = 255
    search = gray(raw[:850])
    best = (0, 1, (0, 0))
    for scale in np.arange(0.88, 1.039, 0.009):
        template = cv2.resize(reference, None, fx=scale, fy=scale)
        mask = cv2.resize(stable, template.shape[::-1], interpolation=cv2.INTER_NEAREST)
        scores = cv2.matchTemplate(search, template, cv2.TM_CCOEFF_NORMED, mask=mask)
        _, score, _, point = cv2.minMaxLoc(np.nan_to_num(scores, nan=-1, posinf=-1, neginf=-1))
        if score > best[0]:
            best = score, scale, point
    score, scale, (mx, my) = best
    if score < 0.76:
        raise ValueError(f"Seated pose does not match the original head: {score:.3f}")
    foot = np.nonzero(raw[:, :, 3] > 110)[0].max()
    # A uniform placement keeps the stool and short seated limbs in perspective.
    placement = 0.95 / scale
    tx = round(x - mx * placement)
    ty = round(FLOOR - foot * placement)
    transform = np.array([[placement, 0, tx], [0, placement, ty]], np.float32)
    h, w = master.shape[:2]
    seated = cv2.warpAffine(raw, transform, (w, h), flags=cv2.INTER_LINEAR)
    seated[seated[:, :, 3] < 22] = 0
    offset = (round(mx * placement + tx - x), round(my * placement + ty - y))
    print(f"Seated: head fit {score:.3f}; original head scale {scale:.3f}; y offset {offset[1]}")
    return seated, offset


def local_face_fit(source, target):
    stable = np.zeros(source.shape[:2], np.uint8)
    stable[70:144, 90:390] = 255
    stable[150:272, 48:84] = 255
    stable[282:305, 145:330] = 255
    scale = 1 / 0.95
    transform = np.array([[scale, 0, 23 * (1 - scale)], [0, scale, -5 * (1 - scale)]], np.float32)
    score, transform = cv2.findTransformECC(
        gray(target), gray(source), transform, cv2.MOTION_AFFINE,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 55, 1e-5), stable,
    )
    if score < 0.78 or np.abs(transform[:, :2] - np.eye(2)).max() > 0.15:
        raise ValueError(f"Eye and fringe pose landmarks do not agree: {score:.3f}")
    print(f"Seated face fit: {score:.3f}")
    return transform


def main():
    with Image.open(MASTER) as image, Image.open(WORK / "sit-compact.png") as pose:
        master = np.array(image.convert("RGBA"))
        seated, (dx, dy) = place_pose(master, np.array(pose.convert("RGBA")))
    x0, y0, x1, y1 = INPUT_BOX
    frame_source = master[y0:y1, x0:x1, :3]
    target = seated[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
    h, w = target.shape[:2]
    face_map = local_face_fit(frame_source, target)
    frames = expressions(frame_source)
    near = fade_window(frame_source.shape, (77, 146, 282, 260), 16)
    far = fade_window(frame_source.shape, (315, 141, 439, 253), 17)
    mouth = fade_window(frame_source.shape, (286, 259, 339, 298), 10)
    window = np.maximum(np.maximum(near, far), mouth)[..., 0]
    coverage = cv2.warpAffine(window, face_map, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    reaction_coverage = {
        name: cv2.warpAffine(reaction_window(frame_source.shape, name)[..., 0],
                             face_map, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        for name in REACTION_FRAMES if name not in FACE_DELTAS
    }

    left, right = 138, 1068
    top, join = 138, 787 + dy
    width, height = right - left, join - top
    atlas = Image.new("RGBA", (width * COLUMNS, height * ((len(FRAMES) + COLUMNS - 1) // COLUMNS)))
    overlap_y = min(h, join - (y0 + dy))
    for index, name in enumerate(FRAMES):
        painted = cv2.warpAffine(frames[name], face_map, (w, h),
                                 flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                 borderMode=cv2.BORDER_REPLICATE)
        upper = seated[:join].copy()
        if name in FACE_DELTAS:
            # Transfer only the expression change onto the seated base.
            delta = painted[:overlap_y] - neutral_pixels
            face = np.clip(seated_neutral + delta, 0, 255)
        else:
            face_coverage = reaction_coverage.get(name, coverage)
            face = mix(target[:overlap_y, :, :3], painted[:overlap_y], face_coverage[:overlap_y, :, None])
            if name == "neutral":
                neutral_pixels = painted[:overlap_y].astype(np.int16)
                seated_neutral = face
        upper[y0 + dy:y0 + dy + overlap_y, x0 + dx:x1 + dx, :3] = face
        head = Image.fromarray(upper[top:join, left:right])
        atlas.paste(head, ((index % COLUMNS) * width, (index // COLUMNS) * height))
    atlas.save(TEXTURES / "seat-head-v2.png")
    Image.fromarray(seated[join:, left:right]).save(TEXTURES / "seat-body.png")
    (WORK / "seat-layout.json").write_text(json.dumps({
        "head": [left, top, width, height],
        "body": [left, join, width, seated.shape[0] - join],
        "neck": [680 + dx, 755 + dy],
        "easeStart": 650 + dy,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
