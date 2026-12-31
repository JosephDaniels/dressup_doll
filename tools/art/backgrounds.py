"""Scenes behind the doll, saved at the window size.

Put any 1100x760 picture in assets/backgrounds/ and it shows up in the game.
"""

import cv2
import numpy as np

from .canvas import path, photo

W, H = 1100, 760
FLOOR = 640
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def gradient(stops):
    """Vertical gradient. stops = [(y, (r, g, b)), ...]"""
    ys = [s[0] for s in stops]
    img = np.zeros((H, W, 3), np.float32)
    for channel in range(3):
        img[..., channel] = np.interp(np.arange(H), ys,
                                      [s[1][2 - channel] for s in stops])[:, None]
    return img


def glow(img, x, y, radius, rgb, strength):
    d = np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / radius ** 2))[..., None]
    img += d * strength * (np.array(rgb[::-1], np.float32) - img)


def box(img, x1, y1, x2, y2, rgb):
    cv2.rectangle(img, (x1, y1), (x2, y2), rgb[::-1], -1, cv2.LINE_AA)


def shadow(img):
    d = np.clip(1 - ((X - 310) / 190.0) ** 2 - ((Y - 700) / 34.0) ** 2, 0, 1)
    img *= 1 - 0.35 * d[..., None]


def save(img, name):
    cv2.imwrite(path("assets", "backgrounds", name + ".jpg"),
                np.clip(img, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 90])


def studio():
    img = gradient([(0, (250, 246, 238)), (FLOOR, (228, 218, 202)),
                    (FLOOR + 2, (196, 180, 160)), (H, (222, 208, 188))])
    glow(img, 310, 280, 330, (255, 252, 246), 0.8)
    shadow(img)
    save(img, "1_studio")


def snowy_night():
    """Built from the empty sides of the mannequin photo."""
    left, right = photo[:, :225], photo[:, 615:]
    tiles = [left, right, left[:, ::-1], right[:, ::-1]]
    wide, i = tiles[0].astype(np.float32), 1
    fade = 70
    while wide.shape[1] < 1850:
        tile = tiles[i % 4].astype(np.float32)
        t = np.linspace(0, 1, fade)[None, :, None]
        seam = wide[:, -fade:] * (1 - t) + tile[:, :fade] * t
        wide = np.hstack([wide[:, :-fade], seam, tile[:, fade:]])
        i += 1
    small = cv2.resize(wide[:, :1833], (W, 749), interpolation=cv2.INTER_AREA)
    img = cv2.copyMakeBorder(small, 0, H - 749, 0, 0, cv2.BORDER_REFLECT)
    shadow(img)
    save(img, "2_snowy_night")


def beach():
    img = gradient([(0, (72, 92, 160)), (250, (232, 138, 120)),
                    (430, (255, 200, 130)), (432, (58, 118, 150)),
                    (560, (90, 165, 180)), (562, (245, 228, 196)),
                    (H, (214, 180, 134))])
    glow(img, 560, 380, 70, (255, 244, 200), 1.0)
    rng = np.random.default_rng(3)
    for _ in range(160):
        x, y = int(rng.integers(0, W)), int(rng.integers(440, 556))
        cv2.line(img, (x, y), (x + int(rng.integers(8, 40)), y),
                 (235, 225, 190), 1, cv2.LINE_AA)
    img += rng.standard_normal((H, W, 1)) * 6 * (Y > 562)[..., None]
    shadow(img)
    save(img, "3_beach")


def bedroom():
    img = gradient([(0, (196, 170, 196)), (FLOOR - 40, (178, 150, 178)),
                    (FLOOR - 38, (150, 108, 76)), (H, (184, 138, 98))])
    for x in range(0, W, 55):                      # wallpaper stripes
        img[:FLOOR - 40, x:x + 16] *= 1.05
    for x in range(-300, W + 300, 110):            # floorboards
        cv2.line(img, (550 + (x - 550) // 2, FLOOR - 38), (x, H),
                 (52, 76, 108), 2, cv2.LINE_AA)
    box(img, 490, 110, 740, 420, (245, 240, 232))  # window
    box(img, 502, 122, 728, 408, (40, 58, 104))
    cv2.circle(img, (680, 180), 26, (215, 240, 250), -1, cv2.LINE_AA)
    box(img, 611, 122, 619, 408, (245, 240, 232))
    box(img, 502, 260, 728, 268, (245, 240, 232))
    for x1 in (462, 728):                          # curtains
        box(img, x1, 95, x1 + 40, 450, (150, 66, 92))
    box(img, 40, 440, 130, FLOOR - 20, (120, 80, 60))  # side table and lamp
    box(img, 80, 370, 90, 440, (70, 60, 55))
    cv2.fillPoly(img, [np.array([(50, 380), (65, 320), (105, 320),
                                 (120, 380)])], (170, 220, 250), cv2.LINE_AA)
    glow(img, 85, 350, 120, (255, 226, 170), 0.55)
    shadow(img)
    save(img, "4_bedroom")


def runway():
    img = gradient([(0, (16, 12, 28)), (FLOOR - 90, (50, 30, 70)),
                    (FLOOR - 88, (30, 26, 40)), (H, (70, 62, 90))])
    cv2.fillPoly(img, [np.array([(180, FLOOR - 88), (440, FLOOR - 88),
                                 (640, H), (-20, H)])], (150, 130, 160),
                 cv2.LINE_AA)
    for x, colour in ((120, (120, 80, 255)), (500, (255, 90, 190)),
                      (720, (80, 200, 255))):
        beam = np.clip(1 - np.abs(X - (x + (310 - x) * Y / H))
                       / (20 + Y * 0.16), 0, 1)[..., None]
        img += beam * 0.28 * np.array(colour[::-1], np.float32)
    for i in range(9):                             # floor lights
        y = FLOOR - 70 + i * 22
        for x in (180 - i * 22, 440 + i * 22):
            glow(img, x, y, 9, (255, 240, 200), 1.0)
    shadow(img)
    save(img, "5_runway")


def build():
    for scene in (studio, snowy_night, beach, bedroom, runway):
        scene()
