"""Builds body.png and all clothing images from the mannequin picture.

    python tools/make_mannequin.py          # overwrites the generated PNGs

Inputs:  art/mannequin.jpg       the source picture
         art/mannequin_mask.png  white where the mannequin is
Needs:   pip install opencv-python-headless numpy   (only for this tool)

All points below are pixels in the SOURCE picture, so you can read them off
in any image editor. "left" means the left side of the screen.
"""

import json
import os

import cv2
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_W, OUT_H = 500, 720
SCALE, OFF_X, OFF_Y = 0.6, -3, -22


def path(*parts):
    return os.path.join(ROOT, *parts)


photo = cv2.imread(path("art", "mannequin.jpg"))
alpha = cv2.imread(path("art", "mannequin_mask.png"), cv2.IMREAD_GRAYSCALE)
if photo is None or alpha is None:
    raise SystemExit("missing art/mannequin.jpg or art/mannequin_mask.png")
alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
H, W = alpha.shape
BODY = alpha > 127
LUM = cv2.cvtColor(photo, cv2.COLOR_BGR2GRAY).astype(np.float32)
LUM[~BODY] = 0
LUM = cv2.dilate(LUM, np.ones((31, 31), np.uint8)) * ~BODY + LUM * BODY


def points(text):
    return np.array([tuple(map(int, p.split(","))) for p in text.split()])


def poly(text):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [points(text)], 255)
    return m > 0


def grow(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px * 2 + 1,) * 2)
    return cv2.dilate(mask.astype(np.uint8), k) > 0


# ---- parts of the body ----

ARM_L = poly("352,262 300,262 280,345 255,450 243,560 230,710 305,710 "
             "292,600 309,520 326,450 339,385 338,320")
ARM_R = poly("492,262 535,280 545,360 568,480 592,580 615,640 615,710 "
             "555,710 555,605 530,545 508,485 497,440 499,390 514,345 508,300")
ARMS = BODY & (ARM_L | ARM_R)
TRUNK = BODY & ~ARMS
HANDS = ARMS & poly("200,590 650,590 650,720 200,720")


def ellipse(centre, radii, angle=0):
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, centre, radii, angle, 0, 360, 255, -1)
    return m > 0


def band(top, bottom):
    return poly("0,%d %d,%d %d,%d 0,%d" % (top, W, top, W, bottom, bottom))


def part(mask, thickness):
    """A layer of cloth lying on part of the body."""
    return grow(mask & BODY, thickness)


# ---- drawing ----

def paint(mask, rgb, pleats=0, outline=True):
    """Colour a mask, shaded by the light on the mannequin."""
    shade = np.clip(LUM / 185.0, 0.45, 1.15)
    if pleats:  # loose cloth has its own folds instead of body shading
        x = np.arange(W, dtype=np.float32)[None, :].repeat(H, 0)
        shade = 0.92 + 0.13 * np.sin(x / pleats) - np.abs(x - 420) / 1600.0
    shade = cv2.GaussianBlur(shade, (0, 0), 2)
    colour = np.clip(np.array(rgb[::-1], np.float32) * shade[..., None], 0, 255)
    m = mask.astype(np.uint8)
    if outline:
        edge = (m - cv2.erode(m, np.ones((5, 5), np.uint8))) > 0
        colour[edge] *= 0.55
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = colour
    out[..., 3] = m * 255
    out[m == 0] = 0
    return out


def over(*layers):
    """Stack layers, the last one on top."""
    out = layers[0].copy()
    for layer in layers[1:]:
        a = layer[..., 3:] / 255.0
        out = layer * a + out * (1 - a)
    return out


def lines(layer, rgb, pts, width=4):
    """Seams and drawstrings, kept inside the garment."""
    img = layer[..., :3].copy()
    cv2.polylines(img, [points(pts)], False, rgb[::-1], width, cv2.LINE_AA)
    out = layer.copy()
    out[..., :3] = np.where(layer[..., 3:] > 0, img, layer[..., :3])
    return out


def save(layer, *name):
    """Shrink to the game's canvas. Colour is premultiplied to avoid fringes."""
    a = layer[..., 3:] / 255.0
    pre = np.dstack([layer[..., :3] * a, layer[..., 3]]).astype(np.float32)
    matrix = np.float32([[SCALE, 0, OFF_X], [0, SCALE, OFF_Y]])
    pre = cv2.GaussianBlur(pre, (0, 0), 0.6)
    small = cv2.warpAffine(pre, matrix, (OUT_W, OUT_H), flags=cv2.INTER_LINEAR)
    sa = small[..., 3:] / 255.0
    rgb = np.where(sa > 0, small[..., :3] / np.maximum(sa, 1e-4), 0)
    cv2.imwrite(path("assets", *name), np.clip(
        np.dstack([rgb, small[..., 3]]), 0, 255).astype(np.uint8))


# ---- the clothes ----

def make_body():
    soft = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    save(np.dstack([photo, soft]).astype(np.float32), "body", "body.png")


def make_clothes():
    def item(mask, rgb, name, **kw):
        save(paint(mask, rgb, **kw), "clothing", name + ".png")

    pink, white = (226, 140, 172), (236, 238, 244)
    item(part(TRUNK & poly("300,548 560,540 545,575 448,640 412,642 320,585"),
              3) & ~ARMS, pink, "briefs")

    tank = TRUNK & poly("352,250 380,248 392,305 428,330 460,305 468,252 "
                        "490,262 502,330 545,360 540,520 325,520 325,340 345,300")
    item(part(tank, 3) & ~ARMS, (205, 220, 240), "tank_top")

    neckline = poly("250,252 388,235 405,268 428,282 455,245 575,235 "
                    "600,720 230,720")

    def top(hem, sleeve_end, px):
        trunk = part(TRUNK & neckline & band(0, hem), px)
        arms = part(ARMS & neckline & band(0, sleeve_end), px)
        return (trunk | arms) & ~HANDS

    short = top(540, 390, 5)
    item(short, white, "white_tshirt")
    item(short, (196, 58, 62), "red_tshirt")

    blue = (78, 112, 196)
    sweater = paint(top(575, 592, 9), blue)
    sweater = lines(sweater, (50, 74, 135), "320,555 420,566 535,552", 5)
    save(sweater, "clothing", "blue_sweater.png")

    grey = (150, 150, 154)
    hoodie = paint(top(610, 596, 13), grey)
    hoodie = lines(hoodie, (235, 235, 235), "400,285 392,390", 4)
    hoodie = lines(hoodie, (235, 235, 235), "445,285 448,390", 4)
    hoodie = lines(hoodie, (85, 85, 90), "350,580 378,500 470,498 505,575", 4)
    collar = paint(poly("350,262 360,222 392,230 415,268 440,232 470,215 "
                        "498,262 440,285 395,288"), (128, 128, 134))
    save(over(hoodie, collar), "clothing", "grey_hoodie_hood_down.png")
    hood = (ellipse((414, 148), (74, 106), 8)
            | poly("346,170 362,262 415,285 492,262 482,170"))
    face = ellipse((397, 150), (44, 70), 8)
    save(over(hoodie, paint(hood & ~face, grey)),
         "clothing", "grey_hoodie_hood_up.png")

    denim = (74, 104, 160)
    # the right foot sits higher in the picture, so that leg ends sooner
    waist = poly("0,505 832,505 832,1092 420,1092 420,1142 0,1142")
    jeans = paint(part(TRUNK & waist, 5) & ~ARMS, denim)
    jeans = lines(jeans, (190, 150, 90), "325,528 425,540 530,524", 3)
    jeans = lines(jeans, (190, 150, 90), "428,540 430,625", 3)
    save(jeans, "clothing", "blue_jeans.png")

    item(part(TRUNK & band(505, 735), 6) & ~ARMS, (178, 154, 112), "shorts")

    skirt = poly("353,500 505,497 535,570 560,660 590,775 440,800 285,785 "
                 "310,660 330,575")
    item((skirt | part(TRUNK & band(505, 640), 5)) & ~HANDS & ~ARMS,
         (136, 84, 172), "skirt", pleats=11)

    bodice = part(tank & band(0, 478), 5)
    flare = poly("352,465 500,462 535,560 565,700 600,850 440,880 265,860 "
                 "295,700 320,585")
    dress = over(paint(flare & ~HANDS & ~ARMS, (70, 146, 92), pleats=17),
                 paint(bodice & ~ARMS, (70, 146, 92),
                       outline=False))
    dress = lines(dress, (40, 92, 58), "350,472 425,484 505,468", 6)
    save(dress, "clothing", "dress.png")

    for name, rgb in (("white_sock", white), ("striped_sock", (232, 196, 70))):
        for side, half in (("left", poly("0,0 420,0 420,1248 0,1248")),
                           ("right", poly("420,0 832,0 832,1248 420,1248"))):
            item(part(TRUNK & half & band(1045 if side == "left" else 1005, H), 4), rgb,
                 "%s_%s" % (name, side))

    feet = part(TRUNK & poly("0,1142 420,1142 420,1095 832,1095 832,1248 "
                             "0,1248"), 8)
    moved = np.zeros_like(feet)
    moved[9:] = feet[:-9]
    save(over(paint(moved & ~grow(feet, 0) | moved & band(1170, H),
                    (225, 222, 214)),
              paint(feet, (62, 60, 68))), "clothing", "sneakers.png")

    dome = part(TRUNK & band(0, 122), 8) & band(0, 126)
    brim = poly("352,108 425,116 420,132 385,140 322,140 318,130")
    save(over(paint(dome, (196, 52, 56)), paint(brim, (160, 40, 46))),
         "clothing", "red_cap.png")


# ---- hit areas ----

SLOTS = {
    "top_of_head": "355,70 462,125", "face": "355,125 445,215",
    "ears": "400,135 462,180", "neck": "380,200 450,250",
    "torso": "345,270 505,500", "belly": "360,450 500,560",
    "back": "360,270 500,520", "hips": "330,530 525,610",
    "groin": "395,590 450,640",
    "left_shoulder": "295,260 355,320", "right_shoulder": "478,262 532,322",
    "left_arm": "280,320 342,430", "right_arm": "500,320 552,430",
    "left_forearm": "252,430 325,578", "right_forearm": "510,430 582,578",
    "left_wrist": "246,570 292,605", "right_wrist": "552,570 592,605",
    "left_hand": "240,600 295,700", "right_hand": "558,600 605,697",
    "left_thigh": "308,600 420,790", "right_thigh": "425,600 535,790",
    "left_knee": "305,790 385,870", "right_knee": "455,790 530,870",
    "left_leg": "280,870 365,1090", "right_leg": "462,870 532,1060",
    "left_ankle": "275,1090 325,1150", "right_ankle": "482,1060 535,1120",
    "left_foot": "268,1145 342,1205", "right_foot": "482,1105 585,1180",
}


def make_slots():
    slots = {}
    for name, corners in SLOTS.items():
        (x1, y1), (x2, y2) = points(corners)
        slots[name] = [int(round(x1 * SCALE + OFF_X)),
                       int(round(y1 * SCALE + OFF_Y)),
                       int(round((x2 - x1) * SCALE)),
                       int(round((y2 - y1) * SCALE))]
    with open(path("assets", "body", "body.json"), "w") as f:
        json.dump({"size": [OUT_W, OUT_H], "slots": slots}, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    make_body()
    make_clothes()
    make_slots()
    print("body, clothing and hit areas rebuilt")
