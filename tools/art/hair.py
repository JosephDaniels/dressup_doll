"""Hair styles. The front picture goes over the body; the back picture goes
behind it, so long hair hangs behind the shoulders."""

import cv2
import numpy as np

from .canvas import (H, W, XX, YY, blob, curve, ellipse, lines, over, paint,
                     save_item)

FACE = blob("360,112 378,100 396,96 416,104 440,122 448,150 440,185 418,208 "
            "392,212 368,198 354,165 354,135")


def strands(mask, rgb, seed):
    """Paint hair: a flat colour, a shine band and many thin strands."""
    g = paint(mask, rgb, pleats=23, grain=0.06, wrinkle=0.08, seed=seed)
    shine = np.exp(-((YY - 98 - (XX - 405) ** 2 / 260.0) / 14.0) ** 2)
    g[..., :3] = np.clip(g[..., :3] * (1 + 0.55 * shine[..., None]), 0, 255)
    g[~mask] = 0
    # draw all the strands of one tone in a single pass (much faster)
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    dark, light = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    for i in rng.integers(0, len(xs), 260):
        x, y = int(xs[i]), int(ys[i])
        bend = (x - 410) // 9
        target = dark if rng.random() < 0.6 else light
        pts = curve("%d,%d %d,%d %d,%d" % (x, y, x + bend, y + 22,
                                           x + bend, y + 46), closed=False)
        cv2.polylines(target, [pts], False, 255, 1, cv2.LINE_AA)
    for strand, tone in ((dark, 0.65), (light, 1.45)):
        amount = (strand / 255.0 * mask)[..., None]
        g[..., :3] *= 1 + amount * (tone - 1)
    return g.clip(0, 255)


def long_hair():
    rgb = (92, 52, 34)
    front = strands(blob("346,190 336,130 350,80 385,56 425,52 462,70 482,115 "
                         "486,180 498,250 510,330 486,350 468,300 462,230 "
                         "452,170 444,128 415,106 390,112 362,130 356,200 "
                         "350,265 362,330 336,345 322,290 334,230") & ~FACE,
                    rgb, 31)
    back = strands(blob("345,100 380,60 440,58 488,110 505,220 535,330 "
                        "540,430 495,455 455,400 420,430 370,405 320,440 "
                        "296,380 310,270 332,180"), (68, 38, 26), 32)
    return front, back


def bob():
    rgb = (34, 30, 40)
    front = strands(blob("345,205 334,140 346,85 385,56 430,52 468,72 488,120 "
                         "492,190 478,238 452,232 456,180 446,130 420,112 "
                         "395,122 360,128 357,180 362,225 342,230") & ~FACE,
                    rgb, 41)
    back = strands(blob("345,110 385,65 445,66 486,120 494,215 470,248 "
                        "410,235 345,240 330,190"), (24, 21, 30), 42)
    return front, back


def ponytail():
    rgb = (214, 170, 82)
    front = strands(blob("354,142 356,95 380,64 422,54 462,68 480,110 478,165 "
                         "462,190 452,150 444,118 418,100 388,100 366,112")
                    & ~FACE, rgb, 51)
    back = strands(blob("445,80 488,72 520,105 532,190 522,280 540,370 "
                        "505,430 500,340 478,260 484,175 462,125"), rgb, 52)
    tie = paint(ellipse((474, 88), (13, 17), 35), (200, 60, 90))
    return over(front, tie), back


def bun():
    rgb = (150, 62, 40)
    front = strands(blob("354,140 358,94 384,64 424,55 464,72 480,115 476,170 "
                         "458,195 450,148 442,118 416,100 388,100 366,112")
                    & ~FACE, rgb, 61)
    knot = strands(ellipse((448, 55), (38, 33), 20), rgb, 62)
    knot = lines(knot, (90, 34, 22), "420,62 435,38 462,36 476,55 462,74 "
                 "440,70 438,52 455,48", 3)
    for wisp in ("362,120 348,160 354,200", "468,150 480,190 472,228"):
        front = lines(front, rgb, wisp, 3, loose=True)
    return over(knot, front), None


def build():
    for item_id, name, colour, make in (
            ("hair_long", "long brown hair", "brown", long_hair),
            ("hair_bob", "black bob", "black", bob),
            ("hair_ponytail", "blonde ponytail", "yellow", ponytail),
            ("hair_bun", "auburn bun", "red", bun)):
        front, back = make()
        save_item(item_id, name, "hair", "hair", colour, ["hair"], front, 100,
                  back=back)
