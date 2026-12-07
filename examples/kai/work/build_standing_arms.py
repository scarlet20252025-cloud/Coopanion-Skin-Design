"""Register full sleeve artwork and the standing garment and hair behind it."""

import cv2
import numpy as np
from PIL import Image, ImageDraw

from build_coat_layers import MASK, NEAR_HAND, FAR_HAND, SKIRT, local_outline, rear_hair_overlap
from build_gait_layers import JOIN, MASTER, OUTPUT, ROOT, export, outline

ART = ROOT / "work" / "arm-art"
CONTEXT = (347, 660, 960, 1135)
BODY_BOX = (0, 670, 1312, 1178)
COAT_BOX = (440, 665, 912, 1132)
NEAR_BOX = (449, 675, 671, 995)
FAR_BOX = (728, 680, 922, 986)
LAPEL_BOX = (490, 668, 847, 875)
FAR_COAT_BOX = (685, 665, 912, 1132)

# The visible edges in the pinned master. The inner edge of the far sleeve is
# behind the front panel, and the donor supplies the material there.
NEAR_VISIBLE = (
    (545, 739), (560, 745), (580, 757), (599, 770), (613, 782),
    (609, 797), (604, 817), (598, 834), (592, 847), (586, 856),
    (583, 872), (580, 893), (576, 904), (570, 910), (555, 917),
    (541, 921), (535, 936), (540, 946), (537, 960), (528, 970),
    (517, 978), (504, 983), (492, 982), (487, 978), (478, 976),
    (468, 967), (464, 955), (464, 946), (467, 935), (473, 922),
    (470, 920), (473, 909), (480, 893), (474, 883), (469, 873),
    (467, 863), (469, 852), (475, 843), (486, 833), (500, 821),
    (501, 809), (501, 802), (506, 797), (517, 783), (530, 761),
)
FAR_VISIBLE = (
    (798, 751), (810, 767), (824, 788), (839, 807), (841, 825),
    (847, 833), (861, 843), (873, 854), (879, 866), (877, 878),
    (873, 891), (879, 905), (880, 915), (879, 920), (885, 930),
    (890, 941), (891, 948), (889, 959), (883, 967), (875, 974),
    (868, 976), (859, 950), (852, 930), (848, 917), (845, 904),
    (840, 893), (831, 883), (827, 867), (818, 845), (809, 823),
    (800, 798), (790, 776), (789, 767),
)


def painted_outline(size, points):
    # Rasterize at 4× so the silhouette's fine ink stays antialiased after cutting.
    x0, y0 = np.min(points, axis=0) - 4
    x1, y1 = np.max(points, axis=0) + 5
    w, h = x1 - x0, y1 - y0
    local = Image.new("L", (w * 4, h * 4))
    ImageDraw.Draw(local).polygon([((x - x0) * 4, (y - y0) * 4) for x, y in points], fill=255)
    mask = Image.new("L", size)
    mask.paste(local.resize((w, h), Image.Resampling.LANCZOS), (x0, y0))
    return np.asarray(mask, dtype=np.float32) / 255


def master_sleeve(master, donor, points, hidden, transition):
    size = (master.shape[1], master.shape[0])
    visible = painted_outline(size, points)
    overlap = painted_outline(size, hidden)
    # Keep only the generated cloth needed under the collar or front panel.
    # The exact visible shoulder, hand, and stripe come from the original.
    patch = donor.copy()
    patch[..., 3] = np.rint(patch[..., 3] * overlap).astype(np.uint8)
    source = master.copy()
    source[..., 3] = np.rint(source[..., 3] * visible).astype(np.uint8)
    shoulder = np.asarray(Image.alpha_composite(Image.fromarray(patch), Image.fromarray(source)))
    rows = np.arange(master.shape[0])
    weight = np.interp(rows, transition, (0, 1)).astype(np.float32)[:, None]
    weight = weight * weight * (3 - 2 * weight)
    shoulder_alpha = shoulder[..., 3] * (1 - weight)
    donor_alpha = donor[..., 3] * weight
    alpha = shoulder_alpha + donor_alpha
    rgb = shoulder[..., :3] * shoulder_alpha[..., None] + donor[..., :3] * donor_alpha[..., None]
    result = np.empty_like(master)
    result[..., :3] = np.rint(rgb / np.maximum(alpha[..., None], 1)).astype(np.uint8)
    result[..., 3] = np.rint(alpha).astype(np.uint8)
    return result

def register_background(master):
    x0, y0, x1, y1 = CONTEXT
    size = (x1 - x0, y1 - y0)
    with Image.open(ART / "standing-body-donor.png") as image:
        drawn = np.array(image.convert("RGBA").resize(size, Image.Resampling.LANCZOS))
    with Image.open(ART / "no-coat-reference.png") as image:
        target = np.array(image.convert("RGBA"))
    value = lambda rgba: cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
    stable = np.zeros(target.shape[:2], np.uint8)
    for left, top, right, bottom in ((215, 0, 450, 88), (282, 94, 405, 250),
                                    (20, 311, 99, 427), (518, 313, 592, 431), (155, 355, 490, 475)):
        stable[top:bottom, left:right] = 255
    score, matrix = cv2.findTransformECC(
        value(target), value(drawn), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 80, 1e-6), stable,
    )
    if score < 0.87:
        raise ValueError(f"Standing underdrawing lost alignment: {score:.3f}")
    fitted = cv2.warpAffine(drawn, matrix, (target.shape[1], target.shape[0]),
                            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    result = np.zeros_like(master)
    result[y0:y1, x0:x1] = fitted
    return result


def place_part(source, shape, landmarks, targets):
    matrix, *_ = np.linalg.lstsq(np.c_[landmarks, np.ones(len(landmarks))], targets, rcond=None)
    return cv2.warpAffine(source, matrix.T, (shape[1], shape[0]), flags=cv2.INTER_LINEAR)


def locate_sleeves():
    with Image.open(ART / "sleeves-stripes.png") as image:
        original = np.array(image.convert("RGBA"))
    with Image.open(ART / "sleeves-joined-donor.png") as image:
        width, height = original.shape[1], original.shape[0]
        donor = np.array(image.convert("RGBA").resize((width, height), Image.Resampling.LANCZOS))

    def register(x0, x1):
        # Only the existing stripe, forearm and cuff pin registration.
        def value(rgba):
            return cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY) * (rgba[..., 3] / 255).astype(np.float32)

        ref = original[:, x0:x1]
        replacement = donor[:, x0:x1]
        stable = np.zeros(ref.shape[:2], np.uint8)
        stable[185:670] = 255
        score, transform = cv2.findTransformECC(
            value(ref), value(replacement), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
            (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 100, 1e-6), stable,
        )
        if score < 0.85:
            raise ValueError(f"Repainted sleeve moved beyond the original reference: {score:.3f}")
        result = np.zeros_like(original)
        result[:, x0:x1] = cv2.warpAffine(replacement, transform, (x1 - x0, height),
                                        flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        return result

    return register(190, 800), register(1310, 1970)


def build_body(master):
    height, width = master.shape[:2]
    with Image.open(OUTPUT / "costume-base.png") as image:
        legacy_base = np.array(image.convert("RGBA"))
    with Image.open(MASK) as image:
        exposed_coat = np.array(image) > 0
    hands = local_outline((width, height), NEAR_HAND) | local_outline((width, height), FAR_HAND)
    # The rear layer uses the art with both sleeves and coat removed. The full coat and
    # sleeves are drawn back as independent sprites in the one standing composition.
    occupied = exposed_coat | hands
    mask = cv2.dilate(occupied.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    weight = cv2.GaussianBlur(mask, (5, 5), 0).astype(np.float32) / 255
    body = np.zeros_like(master)
    body[JOIN:] = legacy_base
    upper_rear = rear_hair_overlap((width, height)) > 0
    upper_rear[JOIN:] = False
    body[upper_rear] = master[upper_rear]
    y = np.arange(height)[:, None]
    weight *= np.clip((CONTEXT[3] - y) / 18, 0, 1)
    under = register_background(master)
    body = np.rint(body * (1 - weight[..., None]) + under * weight[..., None]).astype(np.uint8)
    body[outline((width, height), SKIRT)] = 0
    export("standing-body", body, BODY_BOX)


def follow_near_seam(near):
    ys = np.arange(near.shape[0])
    visible = near[..., 3] > 128
    left = visible.argmax(axis=1)
    right = near.shape[1] - 1 - visible[:, ::-1].argmax(axis=1)
    # Coordinates on the pinned master, following the outer red mark below the lapel.
    seam_y = [788, 800, 842, 895, 940, 981, 1025]
    seam_x = [595, 586, 559, 535, 515, 496, 481]
    toward_seam = np.interp(ys, [784, 800, 981, 1025], [0, 1, 1, 0])
    new_left = left + (np.interp(ys, seam_y, seam_x) - left) * toward_seam
    xs = np.arange(near.shape[1])
    scale = np.maximum(right - left, 1) / np.maximum(right - new_left, 1)
    xmap = (right[:, None] + (xs - right[:, None]) * scale[:, None]).astype(np.float32)
    ymap = np.broadcast_to(ys[:, None], xmap.shape).astype(np.float32)
    return cv2.remap(near, xmap, ymap, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def trim_far_coat():
    with Image.open(ART / "far-coat-trim-input.png") as image:
        original = np.array(image.convert("RGBA"))
    height, width = original.shape[:2]
    with Image.open(ART / "far-coat-trim-donor.png") as image:
        donor = np.array(image.convert("RGBA").resize((width, height), Image.Resampling.LANCZOS))

    def value(rgba):
        return cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY) * (rgba[..., 3] / 255).astype(np.float32)

    stable = np.zeros((height, width), np.uint8)
    stable[14:88, 20:170] = 255
    stable[300:451, 62:] = 255
    score, transform = cv2.findTransformECC(
        value(original), value(donor), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 100, 1e-5), stable,
    )
    if score < 0.96:
        raise ValueError(f"The far coat edit moved the lapel or hem: {score:.3f}")
    aligned = cv2.warpAffine(donor, transform, (width, height),
                             flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)

    x0, y0, _, _ = FAR_COAT_BOX
    rows = np.arange(height) + y0
    filled = aligned[..., 3] > 128
    left = filled.argmax(axis=1)
    right = width - 1 - filled[:, ::-1].argmax(axis=1)
    original_edge = width - 1 - (original[..., 3] > 128)[:, ::-1].argmax(axis=1)
    # Inner edge of the red marking, mapped from the user's preview to the master canvas.
    seam_y = [750, 761, 775, 789, 828, 858, 887, 929, 958, 970]
    seam_x = [802, 791, 783, 786, 799, 809, 823, 839, 851, 855]
    interior = np.interp(rows, seam_y, seam_x) - x0
    strength = np.interp(rows, [746, 763, 963, 982], [0, 1, 1, 0])
    strength = strength * strength * (3 - 2 * strength)
    change = strength * (interior - original_edge)
    edge = original_edge + cv2.GaussianBlur(change[:, None], (1, 9), 0)[:, 0]
    scale = np.maximum(right - left, 1) / np.maximum(edge - left, 1)
    xs = left[:, None] + (np.arange(width) - left[:, None]) * scale[:, None]
    ys = np.broadcast_to(np.arange(height)[:, None], xs.shape)
    narrowed = cv2.remap(aligned, xs.astype(np.float32), ys.astype(np.float32), cv2.INTER_LINEAR)

    # The edited span has one opaque traced edge. Preserve the original on
    # the collar and hem terminals and blend paint only where both have coverage.
    fade = np.interp(rows, [739, 756, 977, 990], [0, 1, 1, 0])[:, None]
    color = np.maximum(fade, 1 - original[..., 3] / 255)[..., None]
    active = (rows > 739) & (rows < 990)
    result = original.copy()
    result[active, :, :3] = np.rint(
        original[active, :, :3] * (1 - color[active]) + narrowed[active, :, :3] * color[active]
    ).astype(np.uint8)
    result[active, :, 3] = narrowed[active, :, 3]
    return result


def lapel_ink(master):
    """Keep the master lapel edge without baking any moving sleeve pixels into it."""
    y, x = np.ogrid[:master.shape[0], :master.shape[1]]
    near_x = [510, 522, 532, 541, 550, 560, 570, 580, 590, 600, 610, 620, 630, 640, 647]
    near_y = [723, 729, 735, 739, 743, 748, 750, 756, 762, 769, 777, 787, 799, 814, 828]
    near_ink = np.interp(x, near_x, near_y)
    near = np.clip((24 - np.abs(y - near_ink)) / 8, 0, 1)
    near *= np.clip((near_ink + 1.7 - y) / 1.6, 0, 1)
    near *= np.interp(x, [510, 525, 643, 653], [0, 1, 1, 0])
    near *= np.interp(y, [816, 823], [1, 0])

    far_y = [735, 738, 746, 753, 760, 767, 775, 783, 791, 799, 810, 817]
    far_x = [819, 816, 807, 801, 796, 792, 788, 786, 782, 780, 779, 777]
    far_ink = np.interp(y, far_y, far_x)
    far = np.clip((11 - np.abs(x - far_ink)) / 4, 0, 1)
    far *= np.clip((far_ink + 1.7 - x) / 1.6, 0, 1)
    far *= np.interp(y, [736, 746, 809, 817], [0, 1, 1, 0])

    seam = master.copy()
    seam[..., 3] = np.rint(seam[..., 3] * np.maximum(near, far)).astype(np.uint8)
    return Image.fromarray(seam)


def build_coat(master):
    shape = master.shape
    x0, y0, x1, y1 = CONTEXT
    with Image.open(ART / "coat-seam-donor.png") as image:
        art = np.array(image.convert("RGBA").resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS))
    near = np.zeros(shape, np.uint8)
    near[y0:y1, x0:x1] = art
    near[:, 685:] = 0
    near = follow_near_seam(near)
    far = np.zeros(shape, np.uint8)
    left, top, right, bottom = FAR_COAT_BOX
    far[top:bottom, left:right] = trim_far_coat()
    coat = np.where((near[..., 3] > 0)[..., None], near, far)
    export("standing-coat", coat, COAT_BOX)
    # The foreground is the lapel itself. Its local edge can cover the swivel
    # without clipping or opening the sleeve's painted silhouette.
    lapel = outline((shape[1], shape[0]), (
        (490, 700), (653, 668), (667, 810), (661, 862), (647, 870),
        (642, 846), (636, 820), (625, 798), (613, 783), (599, 770), (583, 758),
        (564, 746), (545, 735), (525, 724), (503, 715), (490, 710),
    ))
    base = Image.fromarray(np.where(lapel[..., None], near, 0))
    export("standing-lapel", np.array(Image.alpha_composite(base, lapel_ink(master))), LAPEL_BOX)
    path = ROOT / "parts" / "coat.png"
    temporary = path.with_suffix(".tmp.png")
    Image.fromarray(coat).save(temporary)
    temporary.replace(path)


def main():
    with Image.open(MASTER) as image:
        master = np.array(image.convert("RGBA"))
    near, far = locate_sleeves()

    build_body(master)
    build_coat(master)

    fitted = place_part(near, master.shape,
                        [(542, 126), (417, 218), (275, 407), (292, 526), (424, 560), (350, 674)],
                        [(563, 746), (526, 779), (469, 864), (471, 918), (538, 939), (501, 982)])
    sleeve = master_sleeve(master, fitted, NEAR_VISIBLE, (
        (542, 741), (556, 723), (602, 720), (629, 735), (643, 782),
        (638, 827), (620, 825), (600, 795), (580, 773), (557, 753),
    ), (820, 847))
    export("standing-arm-near", sleeve, NEAR_BOX)

    fitted = place_part(far, master.shape,
                        [(1565, 125), (1660, 220), (1790, 399), (1800, 512), (1825, 625), (1790, 666)],
                        [(803, 749), (817, 778), (877, 865), (875, 917), (889, 949), (867, 973)])
    sleeve = master_sleeve(master, fitted, FAR_VISIBLE, (
        (757, 746), (785, 738), (809, 750), (810, 772), (811, 799),
        (823, 835), (838, 869), (850, 911), (863, 938), (872, 958),
        (865, 977), (842, 975), (819, 892), (794, 825), (770, 780),
    ), (811, 838))
    export("standing-arm-far", sleeve, FAR_BOX)


if __name__ == "__main__":
    main()
