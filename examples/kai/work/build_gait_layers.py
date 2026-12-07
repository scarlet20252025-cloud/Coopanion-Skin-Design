"""Extract the two visible legs and the coat overlap from the pinned master."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "art-source" / "master.png"
DONOR = ROOT / "work" / "kai-gait-backfill.png"
USER_LEG = ROOT / "work" / "left-leg-user.png"
SOCK_REPAIR = ROOT / "work" / "left-leg-user-polished.png"
OUTPUT = ROOT / "pack" / "kai" / "tex"
NEAR_LEG_BOX = (550, 985, 716, 1262)
FAR_LEG_BOX = (680, 985, 812, 1255)
JOIN = 804
NEAR_LEG = (
    (638, 995), (659, 998), (664, 995), (702, 1000), (696, 1019),
    (690, 1037), (682, 1064), (672, 1090), (663, 1109), (656, 1135),
    (651, 1159), (648, 1175), (656, 1180), (662, 1187), (667, 1194),
    (663, 1199), (670, 1203), (675, 1212), (678, 1223), (680, 1235),
    (680, 1248), (677, 1253), (668, 1256), (648, 1259), (619, 1259),
    (599, 1257), (583, 1253), (579, 1248), (575, 1250), (559, 1247),
    (555, 1243), (553, 1224), (555, 1211), (557, 1195), (562, 1183),
    (566, 1180), (569, 1154), (573, 1132), (579, 1106), (596, 1112),
    (601, 1108), (610, 1089), (621, 1062), (627, 1037), (634, 1010),
)
FAR_LEG = (
    (702, 998), (705, 999), (733, 998), (753, 996), (768, 995), (782, 993),
    (780, 1010), (776, 1033), (771, 1055), (767, 1080), (763, 1100),
    (761, 1124), (761, 1149), (764, 1168), (765, 1176), (775, 1182),
    (782, 1190), (785, 1199), (796, 1205), (803, 1212), (808, 1223),
    (809, 1236), (807, 1244), (797, 1248), (776, 1251), (754, 1251),
    (729, 1249), (716, 1245), (712, 1242), (710, 1245), (697, 1244),
    (687, 1241), (684, 1236), (683, 1226), (683, 1211), (687, 1191),
    (693, 1175), (691, 1160), (688, 1137), (687, 1111), (688, 1093),
    (690, 1078), (689, 1052), (690, 1036), (696, 1016),
)
LEFT_HEM = (
    (470, 979), (640, 978), (637, 1010), (628, 1038), (622, 1063),
    (611, 1090), (602, 1108), (596, 1112), (574, 1108), (540, 1099),
    (497, 1082), (470, 1063), (467, 1055),
)
RIGHT_HEM = (
    (781, 977), (861, 974), (868, 1010), (879, 1041), (890, 1072),
    (888, 1077), (870, 1092), (849, 1104), (834, 1108), (829, 1106),
    (825, 1081), (805, 1064), (774, 1057), (778, 1030),
)


def outline(size, points):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return np.array(mask) > 0


def align_donor(master, path=DONOR, fixed_boxes=((325, 695, 925, 985), (350, 985, 580, 1120))):
    h, w = master.shape[:2]
    with Image.open(path) as image:
        donor = np.array(image.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS))
    gray = lambda rgba: cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
    stable = np.zeros((h, w), np.uint8)
    for left, top, right, bottom in fixed_boxes:
        stable[top:bottom, left:right] = 255
    affine = np.array([[1.003, 0, 0], [0, 1.003, -2]], np.float32)
    score, affine = cv2.findTransformECC(
        gray(master), gray(donor), affine, cv2.MOTION_AFFINE,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 50, 1e-5), stable,
    )
    if score < 0.8 or np.max(np.abs(affine[:, :2] - np.eye(2))) > 0.05:
        raise ValueError(f"Back-hair donor doesn't fit the costume: {score:.3f}")
    print(f"Back-hair registration {score:.3f}: {affine}")
    return cv2.warpAffine(donor, affine, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def export(name, rgba, box):
    path = OUTPUT / f"{name}.png"
    temporary = path.with_suffix(".tmp.png")
    Image.fromarray(rgba).crop(box).save(temporary)
    temporary.replace(path)


def register_leg(source, edit, landmarks, shoe_start):
    # Register the edit on the isolated leg, using its own stripe and shoe.
    with Image.open(source) as image:
        original = np.array(image.convert("RGBA"))
    width, height = original.shape[1] * 2, original.shape[0] * 2
    guide = Image.new("RGBA", (width + 56, height + 28))
    guide.paste(Image.fromarray(original).resize((width, height), Image.Resampling.LANCZOS), (28, 14))
    with Image.open(edit) as image:
        donor = np.array(image.convert("RGBA").resize(guide.size, Image.Resampling.LANCZOS))

    def gray(rgba):
        return cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY).astype(np.float32) * (rgba[..., 3] / 255).astype(np.float32)

    fixed = np.zeros((guide.height, guide.width), np.uint8)
    for x0, y0, x1, y1 in landmarks:
        fixed[y0:y1, x0:x1] = 255
    score, affine = cv2.findTransformECC(
        gray(np.asarray(guide)), gray(donor), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 160, 1e-6), fixed,
    )
    if score < 0.95:
        raise ValueError(f"{edit.name} moved the original landmarks: {score:.3f}")
    registered = cv2.warpAffine(donor, affine, guide.size, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    patch = np.array(Image.fromarray(registered[14:14 + height, 28:28 + width]).resize(
        (original.shape[1], original.shape[0]), Image.Resampling.LANCZOS))

    # Keep the original shoe's internal ink and highlights. The edit supplies its clean edge.
    shoe_interior = cv2.erode(np.minimum(original[..., 3], patch[..., 3]), np.ones((5, 5), np.uint8))
    y = np.arange(patch.shape[0])[:, None]
    weight = (shoe_interior / 255) * np.clip((y - shoe_start) / 9, 0, 1)
    patch[..., :3] = np.rint(patch[..., :3] * (1 - weight[..., None]) +
                             original[..., :3] * weight[..., None]).astype(np.uint8)
    return patch


def registered_near_leg():
    return register_leg(USER_LEG, SOCK_REPAIR, [(140, 114, 324, 170), (12, 390, 315, 574)], 184)


def main():
    with Image.open(MASTER) as image:
        master = np.array(image.convert("RGBA"))
    h, w = master.shape[:2]
    near = outline((w, h), NEAR_LEG)
    far = outline((w, h), FAR_LEG) & ~near
    legs = near | far
    front = (outline((w, h), LEFT_HEM) | outline((w, h), RIGHT_HEM)) & ~legs

    rear = master.copy()
    donor = align_donor(master)
    # A narrow overlap behind the cut follows the donor's continuous hair.
    blend = cv2.GaussianBlur(cv2.dilate(legs.astype(np.uint8) * 255,
                                      np.ones((7, 7), np.uint8)), (5, 5), 0)
    blend = np.maximum(blend, legs.astype(np.uint8) * 255)[..., None] / 255
    rear = np.rint(rear * (1 - blend) + donor * blend).astype(np.uint8)
    rear[1178:] = 0
    rear[front] = 0
    foreground = np.where(front[..., None], master, 0)
    export("gait-base", rear, (0, JOIN, w, h))
    export("gait-hem", foreground, (450, 970, 900, 1120))
    x0, y0, x1, y1 = NEAR_LEG_BOX
    export("gait-leg-near", registered_near_leg(), (0, 0, x1 - x0, y1 - y0))
    right = register_leg(ROOT / "work" / "right-leg-original.png", ROOT / "work" / "right-leg-refined.png",
                         [(42, 111, 248, 176), (24, 390, 294, 550)], 185)
    x0, y0, x1, y1 = FAR_LEG_BOX
    export("gait-leg-far", right, (0, 0, x1 - x0, y1 - y0))


if __name__ == "__main__":
    main()
