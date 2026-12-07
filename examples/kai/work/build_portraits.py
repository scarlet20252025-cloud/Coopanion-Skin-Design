"""Register complete painted expression donors and export the shared head atlas."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops

from build_coat_layers import rear_hair_overlap


PROJECT = Path(__file__).resolve().parents[1]
ART = PROJECT / "work" / "portrait-art"
MASTER = PROJECT / "art-source" / "master.png"
ATLAS = PROJECT / "pack" / "kai" / "tex" / "costume-portraits-v2.png"
COAT_MASK = PROJECT / "work" / "coat-art" / "coat-visible.png"
INPUT_BOX = (470, 370, 910, 770)
HEAD_BOX = (275, 100, 975, 804)
RETOUCH_ORIGIN = (266, 597)
ADDED_FRAMES = ("smug", "pout", "worried", "determined", "flustered", "scared", "excited")
SPEECH_FRAMES = ("talk", "talk_soft")
FRAMES = ("neutral", "half", "closed", "happy", "surprised",
          "angry", "shy", "sad", "dizzy", "talk", "wink", "throw_angry",
          "thinking", "confused", "cry") + ADDED_FRAMES + ("talk_soft",)
REACTION_FRAMES = ("shy", "throw_angry", "thinking", "confused", "cry")
FACE_DELTAS = ("confused",) + ADDED_FRAMES
COLUMNS = 4
SOURCE_NAMES = {
    "closed": "closed-user",
    "shy": "drag-shy",
    "throw_angry": "throw-angry-repaint",
    "confused": "confused-soft",
}


def fade_window(shape, box, feather):
    y, x = np.ogrid[:shape[0], :shape[1]]
    left, top, right, bottom = box
    dx = np.minimum(x - left, right - x)
    dy = np.minimum(y - top, bottom - y)
    t = np.clip(np.minimum(dx, dy) / feather, 0, 1).astype(np.float32)
    return (t * t * (3 - 2 * t))[..., None]


def reaction_window(shape, name):
    if name == "confused":
        brows = fade_window(shape, (140, 90, 417, 132), 7)
        mouth = fade_window(shape, (292, 264, 331, 290), 6)
        return np.maximum(brows, mouth)
    # The full original brow area belongs to the replacement, including the
    # high brow lines above the new angled brows.
    bottom = 319 if name == "throw_angry" else 313
    return fade_window(shape, (76, 79, 439, bottom), 11)


def mix(first, second, weight):
    return np.rint(first * (1 - weight) + second * weight).astype(np.uint8)


def closed_cheek(shape):
    # The far cheek line curves inward under the lash and back out under the
    # forelock. Keep that edge from the neutral master below the closed lash.
    y, x = np.ogrid[:shape[0], :shape[1]]
    edge = np.interp(y, (202, 210, 218, 230, 243, 255), (405, 401, 396, 395, 397, 398))
    cheek = np.clip((x - edge + 2) / 2, 0, 1)
    below_lash = np.clip((y - 202) / 13, 0, 1)
    return (cheek * below_lash).astype(np.float32)[..., None]


def register(source, path, wide_expression=False):
    h, w = source.shape[:2]
    with Image.open(path) as image:
        donor = np.array(image.convert("RGB").resize((w, h), Image.Resampling.LANCZOS))
    gray = lambda rgb: cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    stable = np.zeros((h, w), np.uint8)
    motion = cv2.MOTION_TRANSLATION
    if wide_expression:
        # The wider blush, brows and mouth are edited pixels. Fit the fringe,
        # side locks and collar below them instead.
        stable[12:105, 35:420] = 255
        stable[321:375, 70:382] = 255
        stable[139:267, 23:78] = 255
        stable[121:265, 268:309] = 255
        motion = cv2.MOTION_AFFINE
    else:
        stable[12:134, 35:-20] = 255
        stable[286:375, 50:-30] = 255
        stable[137:278, 16:78] = 255
    transform = np.eye(2, 3, dtype=np.float32)
    score, transform = cv2.findTransformECC(
        gray(source), gray(donor), transform, motion,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 35, 1e-5), stable,
    )
    if score < 0.9 or np.abs(transform[:, 2]).max() > 5 or np.abs(transform[:, :2] - np.eye(2)).max() > 0.025:
        raise ValueError(f"{path.name} does not match the fixed portrait landmarks: {score:.3f}")
    print(f"{path.stem}: registration {score:.3f}, offset {transform[:, 2].round(2)}")
    return cv2.warpAffine(
        donor, transform, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )


def expressions(source):
    donors = {
        name: register(source, ART / f"{SOURCE_NAMES.get(name, name)}.png",
                       wide_expression=name in ("throw_angry", "thinking", "confused", "cry") + ADDED_FRAMES)
        for name in FRAMES
    }
    cheek = fade_window(source.shape, (155, 228, 188, 256), 5)
    neutral = mix(source, donors["neutral"], cheek)
    eyes = fade_window(source.shape, (76, 143, 438, 262), 17)
    mouth = fade_window(source.shape, (281, 258, 339, 300), 9)
    brows = fade_window(source.shape, (76, 94, 438, 262), 17)
    acting = np.maximum(fade_window(source.shape, (76, 80, 438, 272), 11), mouth)
    frames = {"neutral": neutral}
    for name in FRAMES[1:]:
        donor = donors[name]
        if name == "closed":
            frames[name] = mix(neutral, donor, eyes * (1 - closed_cheek(source.shape)))
            continue
        if name in SPEECH_FRAMES:
            frames[name] = mix(neutral, donor, mouth)
            continue
        if name in ADDED_FRAMES:
            frames[name] = mix(neutral, donor, acting * (1 - closed_cheek(source.shape)))
            continue
        if name in REACTION_FRAMES:
            frames[name] = mix(neutral, donor, reaction_window(source.shape, name))
            continue
        if name == "happy":
            donor = mix(donor, donors["neutral"], cheek)
        portrait = mix(neutral, donor, brows if name in ("angry", "sad") else eyes)
        if name in ("happy", "surprised", "angry", "sad", "dizzy"):
            portrait = mix(portrait, donor, mouth)
        frames[name] = portrait
    return frames


def main():
    with Image.open(MASTER) as image:
        master = image.convert("RGBA")
    source = np.array(master.crop(INPUT_BOX).convert("RGB"))
    frames = expressions(source)
    l, t, r, b = HEAD_BOX
    width, height = r - l, b - t
    with Image.open(COAT_MASK) as mask:
        head_alpha = ImageChops.subtract(master.getchannel("A").crop(HEAD_BOX), mask.crop(HEAD_BOX))
    rear = Image.fromarray(rear_hair_overlap(master.size))
    head_alpha = ImageChops.subtract(head_alpha, rear.crop(HEAD_BOX))
    with Image.open(ART / "user-front-lock-retouch.png") as image, Image.open(ART / "user-front-lock-edits.png") as edits:
        retouch = image.convert("RGBA")
        # White records the shared fringe. Gray preserves other manual edits
        # on the default frame, where the user actually painted them.
        shared_edits = edits.point(lambda value: 255 if value == 255 else 0)
        default_edits = edits.point(lambda value: 255 if value else 0)
    out = Image.new("RGBA", (width * COLUMNS, height * ((len(frames) + COLUMNS - 1) // COLUMNS)))
    for index, (name, rgb) in enumerate(frames.items()):
        frame = master.crop(HEAD_BOX)
        painted = Image.fromarray(rgb).convert("RGBA")
        painted.putalpha(master.crop(INPUT_BOX).getchannel("A"))
        frame.paste(painted, (INPUT_BOX[0] - l, INPUT_BOX[1] - t))
        frame.putalpha(head_alpha)
        frame.paste(retouch, RETOUCH_ORIGIN, default_edits if name == "neutral" else shared_edits)
        out.paste(frame, ((index % COLUMNS) * width, (index // COLUMNS) * height))

    temp = ATLAS.with_suffix(".tmp.png")
    out.save(temp)
    temp.replace(ATLAS)


if __name__ == "__main__":
    main()
