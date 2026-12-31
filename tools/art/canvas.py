"""Shared drawing tools and the measurements of the mannequin.

All points are pixels in the SOURCE picture (art/mannequin.jpg), so you can
read them off in any image editor. "left" means the left side of the screen.
"""

import json
import os

import cv2
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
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
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


# ---- shapes ----

def points(text):
    return np.array([tuple(map(int, p.split(","))) for p in text.split()])


def curve(pts, closed=True, steps=12):
    """A smooth line through the points (Catmull-Rom)."""
    p = points(pts).astype(np.float32) if isinstance(pts, str) else pts
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i + k) % n] if closed
                      else p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t +
                              (2 * a - 5 * b + 4 * c - d) * t * t +
                              (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.round(out).astype(np.int32)


def _fill(pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [pts], 255)
    return m > 0


def poly(text):
    """Straight edges."""
    return _fill(points(text))


def blob(text):
    """Rounded edges."""
    return _fill(curve(text))


def ellipse(centre, radii, angle=0):
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, centre, radii, angle, 0, 360, 255, -1)
    return m > 0


def band(top, bottom):
    return (YY >= top) & (YY <= bottom)


def grow(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px * 2 + 1,) * 2)
    return cv2.dilate(mask.astype(np.uint8), k) > 0


def shrink(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px * 2 + 1,) * 2)
    return cv2.erode(mask.astype(np.uint8), k) > 0


# ---- parts of the body ----

ARM_L = poly("352,262 300,262 280,345 255,450 243,560 230,710 305,710 "
             "292,600 309,520 326,450 339,385 338,320")
ARM_R = poly("492,262 535,280 545,360 568,480 592,580 615,640 615,710 "
             "555,710 555,605 530,545 508,485 497,440 499,390 514,345 508,300")
ARMS = BODY & (ARM_L | ARM_R)
TRUNK = BODY & ~ARMS
HANDS = ARMS & poly("200,590 650,590 650,720 200,720")


def part(mask, thickness):
    """A layer of cloth lying on part of the body."""
    return grow(mask & BODY, thickness)


# ---- painting ----

def empty():
    return np.zeros((H, W, 4), np.float32)


def noise(seed, size, stretch=1.0):
    """Smooth random bumps from about -1 to 1."""
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), size, sigmaY=size * stretch)
    return n / (np.abs(n).max() * 0.5 + 1e-6)


def paint(mask, rgb, pleats=0, outline=True, grain=0.035, wrinkle=0.05,
          alpha_value=255, seed=1):
    """Colour a mask, shaded by the light on the mannequin, with fabric
    grain and soft creases."""
    shade = np.clip(LUM / 185.0, 0.45, 1.15)
    if pleats:  # loose cloth has its own folds instead of body shading
        shade = 0.92 + 0.13 * np.sin(XX / pleats) - np.abs(XX - 420) / 1600.0
    shade = cv2.GaussianBlur(shade, (0, 0), 2)
    shade = shade * (1 + wrinkle * noise(seed, 7, 0.4)
                     + grain * noise(seed + 1, 0.8))
    # darken towards the edge so the cloth looks rounded
    depth = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    shade = shade * (0.82 + 0.18 * np.clip(depth / 14.0, 0, 1))
    colour = np.clip(np.array(rgb[::-1], np.float32) * shade[..., None], 0, 255)
    if outline:
        colour[mask & ~shrink(mask, 2)] *= 0.55
    out = np.dstack([colour, mask * np.float32(alpha_value)]).astype(np.float32)
    out[~mask] = 0
    return out


def over(*layers):
    """Stack layers, the last one on top."""
    out = layers[0].copy()
    for layer in layers[1:]:
        a = layer[..., 3:] / 255.0
        below = out[..., 3:] / 255.0 * (1 - a)
        total = a + below
        rgb = (layer[..., :3] * a + out[..., :3] * below) / np.maximum(total, 1e-6)
        out = np.dstack([rgb, total * 255]).astype(np.float32)
    return out


def _stroke(pts, width, dash):
    m = np.zeros((H, W), np.uint8)
    p = curve(pts, closed=False)
    if dash:
        for i in range(0, len(p) - 2, 4):
            cv2.line(m, tuple(map(int, p[i])), tuple(map(int, p[i + 2])), 255,
                     width, cv2.LINE_AA)
    else:
        cv2.polylines(m, [p], False, 255, width, cv2.LINE_AA)
    return m.astype(np.float32) / 255.0


def lines(layer, rgb, pts, width=3, dash=False, loose=False):
    """Seams, stitching and drawstrings. Kept inside the garment unless
    `loose` is set."""
    a = _stroke(pts, width, dash)
    if not loose:
        a = a * (layer[..., 3] > 0)
    mark = empty()
    mark[..., :3] = rgb[::-1]
    mark[..., 3] = a * 255
    return over(layer, mark)


def dots(layer, rgb, centres, radius=4):
    """Buttons and studs."""
    out = layer.copy()
    for x, y in points(centres):
        ring = ellipse((int(x), int(y)), (radius + 1, radius + 1))
        face = ellipse((int(x), int(y)), (radius - 1, radius - 1))
        out[ring] = (40, 40, 45, 255)
        out[face] = (*rgb[::-1], 255)
    return out


def trim(layer, mask, rgb, px=6):
    """A coloured band (hem, collar, cuff) where `mask` meets the garment."""
    where = (layer[..., 3] > 0) & mask
    out = layer.copy()
    if where.any():
        out[where, :3] = layer[where, :3] * 0.35 + np.array(rgb[::-1]) * 0.65
    return out


def edge_of(layer, px=6):
    """The rim of a garment, for trims and lace."""
    m = layer[..., 3] > 0
    return m & ~shrink(m, px)


def wrap(mask):
    """For every pixel, the angle around the limb it is on (-1.57 to 1.57),
    so patterns curve with the body instead of lying flat."""
    u = np.zeros((H, W), np.float32)
    for y in np.where(mask.any(axis=1))[0]:
        xs = np.where(mask[y])[0]
        for run in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1):
            half = max((run[-1] - run[0]) / 2.0, 1.0)
            t = np.clip((run - run[0] - half) / half, -0.98, 0.98)
            u[y, run] = np.arcsin(t)
    return u


# ---- saving ----

def shrink_to_canvas(layer):
    """Shrink to the game's canvas. Colour is premultiplied to avoid fringes."""
    a = layer[..., 3:] / 255.0
    pre = np.dstack([layer[..., :3] * a, layer[..., 3]]).astype(np.float32)
    matrix = np.float32([[SCALE, 0, OFF_X], [0, SCALE, OFF_Y]])
    pre = cv2.GaussianBlur(pre, (0, 0), 0.6)
    small = cv2.warpAffine(pre, matrix, (OUT_W, OUT_H), flags=cv2.INTER_LINEAR)
    sa = small[..., 3:] / 255.0
    rgb = np.where(sa > 0, small[..., :3] / np.maximum(sa, 1e-4), 0)
    return np.clip(np.dstack([rgb, small[..., 3]]), 0, 255).astype(np.uint8)


def save(layer, *name):
    cv2.imwrite(path("assets", *name), shrink_to_canvas(layer))


def save_item(item_id, name, layer, category, colour, slots, image,
              durability=80, draw_order=0, back=None):
    """Save a one-mode item: its picture(s), and its .json if missing."""
    save(image, "clothing", item_id + ".png")
    mode = {"name": "default", "slots": slots, "image": item_id + ".png"}
    if back is not None:
        save(back, "clothing", item_id + "_back.png")
        mode["back_image"] = item_id + "_back.png"
    json_path = path("assets", "clothing", item_id + ".json")
    if not os.path.exists(json_path):
        with open(json_path, "w") as f:
            json.dump({"name": name, "layer": layer, "category": category,
                       "colour": colour, "durability": durability,
                       "draw_order": draw_order, "modes": [mode]}, f, indent=2)
            f.write("\n")
