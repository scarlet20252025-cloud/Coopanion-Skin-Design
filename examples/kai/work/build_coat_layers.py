"""Restore complete coat panels, then put their master pixels back at the same depth."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from build_gait_layers import (
    FAR_LEG, JOIN, MASTER, NEAR_LEG, align_donor, export, outline,
)


ART = Path(__file__).resolve().parent / "coat-art"
MASK = ART / "coat-visible.png"
COAT_BOX = (450, 670, 910, 1120)
SKIRT_BOX = (626, 906, 801, 1005)
SKIRT = (
    (651, 907), (775, 907), (785, 945), (793, 980), (797, 989),
    (789, 993), (780, 996), (752, 998), (749, 1000), (709, 1000),
    (705, 1002), (684, 1001), (664, 999), (660, 997),
    (649, 997), (632, 994), (629, 991), (637, 963), (644, 932),
)


def rear_hair_overlap(size):
    """The rear locks in the portrait's last rows belong behind the moving sleeves."""
    left = ((250, 747), (489, 747), (526, 750), (548, 757), (553, 821), (250, 821))
    right = ((808, 775), (850, 773), (904, 776), (1000, 769), (1000, 821), (808, 821))
    solid = (outline(size, left) | outline(size, right)).astype(np.uint8) * 255
    return cv2.GaussianBlur(solid, (9, 9), 0)

# Contours on the master close-up at 2×, with origin (420, 630).
NEAR_COAT = (
    (170, 184), (195, 166), (231, 147), (278, 126), (323, 112), (375, 106),
    (425, 100), (458, 97), (433, 135), (444, 159), (460, 196), (472, 235),
    (482, 289), (487, 350), (486, 387), (480, 455), (472, 507), (457, 570),
    (441, 637), (426, 707), (417, 753), (405, 808), (399, 847), (387, 850),
    (375, 911), (359, 963), (326, 958), (277, 945), (226, 929), (184, 908),
    (144, 883), (101, 853), (128, 780), (154, 710), (143, 675), (117, 642),
    (105, 588), (110, 566), (123, 529), (111, 510), (100, 486), (98, 462),
    (105, 440), (127, 420), (162, 393), (165, 377), (165, 350), (175, 335),
    (194, 316), (211, 289), (231, 255), (248, 223), (217, 206),
)

FAR_COAT = (
    (601, 110), (640, 116), (685, 130), (737, 146), (780, 164), (824, 183),
    (804, 205), (783, 226), (766, 249), (780, 272), (800, 309), (824, 348),
    (836, 362), (837, 389), (847, 402), (871, 421), (899, 446), (908, 464),
    (909, 489), (900, 511), (889, 528), (903, 554), (913, 568),
    (904, 578), (913, 617), (917, 652), (909, 680), (897, 708),
    (908, 751), (923, 802), (939, 849), (944, 879), (918, 905),
    (884, 926), (851, 943), (824, 952), (813, 917), (807, 875),
    (776, 871), (769, 858), (737, 852), (710, 847), (716, 807),
    (724, 768), (730, 728),
)
FAR_LAPEL_EDGE = (
    (795, 991), (790, 965), (786, 944), (782, 924), (778, 904),
    (774, 884), (770, 864), (767, 844), (765, 824), (763, 804),
    (760, 784), (757, 764), (753, 744), (747, 724), (733, 704), (722, 689),
)

NEAR_HAND = (
    (108, 586), (127, 581), (150, 581), (177, 588), (206, 599), (236, 616),
    (241, 630), (238, 651), (228, 674), (207, 689), (190, 695), (182, 705),
    (173, 710), (157, 709), (142, 701), (127, 694), (113, 682), (99, 666),
    (92, 647), (95, 628), (100, 609),
)
FAR_HAND = (
    (904, 578), (914, 586), (927, 607), (935, 630), (935, 651), (930, 667),
    (920, 681), (909, 688), (893, 694), (883, 662), (873, 629), (862, 604),
    (880, 592),
)
NEAR_HAIR = (
    (170, 80), (370, 64), (375, 84), (389, 130), (398, 162), (420, 197),
    (441, 224), (466, 237), (496, 243), (467, 252), (430, 251), (394, 245),
    (356, 232), (329, 219), (293, 196), (267, 173), (246, 147), (229, 119),
    (209, 145), (195, 166), (175, 183),
)
FAR_HAIR = (
    (790, 53), (1010, 20), (1010, 238), (877, 251), (848, 265), (815, 271),
    (790, 268), (810, 257), (832, 243), (836, 226), (830, 203),
    (821, 181), (807, 154), (801, 131), (797, 95),
)


def local_outline(size, points):
    return outline(size, [(420 + x / 2, 630 + y / 2) for x, y in points])


def load(path, size=None):
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        return np.array(rgba.resize(size, Image.Resampling.LANCZOS) if size else rgba)


def fitted_panel(art, shape, source, target):
    matrix, *_ = np.linalg.lstsq(
        np.c_[source, np.ones(len(source), np.float32)], target, rcond=None,
    )
    h, w = shape
    return cv2.warpAffine(art, matrix.T, (w, h), flags=cv2.INTER_LINEAR)


def registered_repaint(guide):
    left, top, right, bottom = COAT_BOX
    width, height = right - left, bottom - top
    ref = guide[top:bottom, left:right]
    drawn = load(ART / "coat-repaired.png", (width, height))
    gray = lambda rgba: cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
    output = np.zeros_like(ref)
    for start, end in ((0, 235), (250, width)):
        stable = np.zeros((height, width), np.uint8)
        stable[100:430, start:end] = 255
        matrix = np.eye(2, 3, dtype=np.float32)
        score, matrix = cv2.findTransformECC(
            gray(ref), gray(drawn), matrix, cv2.MOTION_AFFINE,
            (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 80, 1e-5), stable,
        )
        if score < 0.94 or np.abs(matrix[:, 2]).max() > 6:
            raise ValueError(f"Repaired coat drifted from its original fixed details: {score:.3f}")
        aligned = cv2.warpAffine(
            drawn, matrix, (width, height), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        )
        output[:, start:end] = aligned[:, start:end]
    result = np.zeros_like(guide)
    result[top:bottom, left:right] = output
    return result


def main():
    master = load(MASTER)
    h, w = master.shape[:2]
    size = w, h
    near = local_outline(size, NEAR_COAT)
    far = local_outline(size, (*FAR_COAT,
        *((2 * (x - 420), 2 * (y - 630)) for x, y in FAR_LAPEL_EDGE)))
    hands = local_outline(size, NEAR_HAND) | local_outline(size, FAR_HAND)
    hair = local_outline(size, NEAR_HAIR) | local_outline(size, FAR_HAIR)
    visible = (near | far) & ~(hands | hair)

    art = load(ART / "coat-donor.png", size)
    near_patch = fitted_panel(
        art, (h, w),
        [(648, 666), (492, 707), (485, 933), (412, 1113), (562, 1127)],
        [(649, 680), (506, 722), (503, 921), (471, 1056), (578, 1068)],
    )
    far_patch = fitted_panel(
        art, (h, w),
        [(694, 674), (847, 723), (875, 918), (870, 1097)],
        [(720, 687), (831, 722), (853, 914), (848, 1051)],
    )
    guide = np.where(visible[..., None], master, 0)
    for side, patch in ((near, near_patch), (far, far_patch)):
        hidden = side & (hands | hair) & (patch[..., 3] > 0)
        guide[hidden] = patch[hidden]
    coat = registered_repaint(guide)
    # Keep repaired cuffs within the original hand overlap when assembled.
    hand_front = np.where((hands & (near | far))[..., None], master, 0)

    under = align_donor(master, ART / "body-repaired.png", ((380, 200, 947, 665),))
    under_upper = np.where((visible & (np.arange(h)[:, None] < JOIN))[..., None], under, 0)
    legs = outline(size, NEAR_LEG) | outline(size, FAR_LEG)
    skirt = outline(size, SKIRT)
    rear = np.where(visible[..., None], under, master)
    blend = cv2.GaussianBlur(cv2.dilate(legs.astype(np.uint8) * 255,
                                      np.ones((7, 7), np.uint8)), (5, 5), 0)
    blend = np.maximum(blend, legs.astype(np.uint8) * 255)[..., None] / 255
    rear = np.rint(rear * (1 - blend) + under * blend).astype(np.uint8)
    rear[1178:] = 0
    rear[skirt] = 0
    # Drop the isolated clipped hair outline seen beside the shoe at full stride.
    _, labels, regions, _ = cv2.connectedComponentsWithStats((rear[JOIN:, :, 3] > 0).astype(np.uint8))
    small = (regions[:, cv2.CC_STAT_AREA] < 160) & (regions[:, cv2.CC_STAT_TOP] > 340)
    rear[JOIN:][small[labels]] = 0

    Image.fromarray(visible.astype(np.uint8) * 255).save(MASK)
    export("costume-coat", coat, COAT_BOX)
    export("costume-underlap", under_upper, (450, 670, 910, JOIN))
    export("costume-hands", hand_front, (460, 900, 900, 1000))
    export("costume-skirt", np.where(skirt[..., None], master, 0), SKIRT_BOX)
    export("costume-base", rear, (0, JOIN, w, h))


if __name__ == "__main__":
    main()
