"""body.png and the clickable hit areas (body.json)."""

import json

import cv2
import numpy as np

from .canvas import (OFF_X, OFF_Y, OUT_H, OUT_W, SCALE, alpha, path, photo,
                     points, save)


# ---- hit areas ----

SLOTS = {
    "hair": "325,55 495,290",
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


def build():
    soft = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    save(np.dstack([photo, soft]).astype(np.float32), "body", "body.png")
    make_slots()
