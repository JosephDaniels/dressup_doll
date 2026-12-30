"""Draws the placeholder body and clothing art, plus each item's JSON file.

Run from the project folder:  python tools/make_placeholders.py
It never overwrites files that already exist, so your own art is safe.
Use --force to redraw everything.
"""

import json
import math
import os
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 500, 720          # every body/clothing image is this size
S = 3                    # draw 3x bigger, then shrink for smooth edges
FORCE = "--force" in sys.argv

SKIN = (240, 208, 180)
LINE = (120, 90, 70)
HAIR = (92, 58, 38)


def canvas():
    return pygame.Surface((W * S, H * S), pygame.SRCALPHA)


def pts(points):
    return [(x * S, y * S) for x, y in points]


def mirror(points):
    return [(W - x, y) for x, y in points]


def poly(surf, color, points, line=True):
    pygame.draw.polygon(surf, color, pts(points))
    if line:
        pygame.draw.polygon(surf, shade(color, 0.6), pts(points), 2 * S)


def oval(surf, color, x, y, w, h, line=True):
    r = pygame.Rect(x * S, y * S, w * S, h * S)
    pygame.draw.ellipse(surf, color, r)
    if line:
        pygame.draw.ellipse(surf, shade(color, 0.6), r, 2 * S)


def stroke(surf, color, points, width=2):
    pygame.draw.lines(surf, color, False, pts(points), width * S)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# Shapes for the screen-left side; mirror() gives the other side.
ARM = [(196, 164), (180, 172), (164, 214), (150, 290), (140, 368),
       (156, 372), (172, 302), (190, 240), (204, 206)]
LEG = [(202, 340), (250, 376), (248, 420), (240, 510), (236, 600),
       (232, 650), (212, 650), (208, 590), (204, 510), (196, 430), (196, 376)]
TORSO = [(232, 140), (268, 140), (270, 156), (304, 164), (308, 190),
         (296, 210), (288, 290), (298, 340), (304, 376), (262, 400),
         (238, 400), (196, 376), (202, 340), (212, 290), (204, 210),
         (192, 190), (196, 164), (230, 156)]


def draw_body():
    s = canvas()
    oval(s, shade(HAIR, 0.8), 196, 36, 108, 122, line=False)
    dark = shade(SKIN, 0.62)
    shapes = [TORSO, ARM, mirror(ARM), LEG, mirror(LEG)]
    feet = [(196, 642, 40, 24), (264, 642, 40, 24)]
    hands = [(132, 362, 28, 40), (340, 362, 28, 40)]
    # outline first, fill on top, so overlapping parts merge into one body
    for shape in shapes:
        pygame.draw.polygon(s, dark, pts(shape), 4 * S)
    for x, y, w, h in feet + hands:
        oval(s, dark, x - 2, y - 2, w + 4, h + 4, line=False)
    for shape in shapes:
        poly(s, SKIN, shape, line=False)
    for x, y, w, h in feet + hands:
        oval(s, SKIN, x, y, w, h, line=False)
    oval(s, SKIN, 213, 50, 74, 100)
    oval(s, HAIR, 208, 40, 84, 46, line=False)
    for x in (233, 267):
        oval(s, (255, 255, 255), x - 9, 94, 18, 11)
        oval(s, (72, 104, 68), x - 5, 94, 10, 11, line=False)
        stroke(s, HAIR, [(x - 9, 85), (x, 82), (x + 9, 85)])
    stroke(s, LINE, [(248, 114), (250, 118), (254, 117)])
    stroke(s, (200, 90, 105), [(238, 129), (250, 134), (262, 129)], 3)
    return s


def sleeves(s, color, length):
    """length: 'short' stops above the elbow, 'long' reaches the wrist."""
    if length == "short":
        shape = [(198, 160), (180, 170), (164, 218), (192, 232), (208, 196)]
    else:
        shape = [(198, 160), (178, 172), (160, 214), (146, 290), (135, 364),
                 (161, 370), (176, 302), (194, 242), (208, 196)]
    poly(s, color, shape)
    poly(s, color, mirror(shape))


def top(s, color, hem, arms, pad=0):
    body = [(230 - pad, 154), (250, 172), (270 + pad, 154),
            (306 + pad, 164), (296 + pad, 214), (290 + pad, 290),
            (300 + pad, hem), (200 - pad, hem), (210 - pad, 290),
            (204 - pad, 214), (194 - pad, 164)]
    if arms:
        sleeves(s, color, arms)
    poly(s, color, body)


def trousers(s, color, bottom):
    shape = [(204, 318), (296, 318), (309, 378), (307, 430), (298, 510),
             (290, bottom), (254, bottom), (251, 510), (250, 406), (249, 510),
             (246, bottom), (210, bottom), (202, 510), (193, 430), (191, 378)]
    poly(s, color, shape)
    stroke(s, shade(color, 0.6), [(205, 332), (295, 332)])


def footwear(s, color, side, top_y, sole=None):
    shape = [(208, top_y), (235, top_y), (237, 646), (236, 668), (222, 671),
             (200, 668), (194, 658), (206, 644)]
    if side == "right":
        shape = mirror(shape)
    poly(s, color, shape)
    if sole:
        x = 193 if side == "left" else 263
        pygame.draw.rect(s, sole, pygame.Rect(x * S, 662 * S, 45 * S, 10 * S),
                         border_radius=4 * S)


def briefs(s, c):
    poly(s, c, [(203, 338), (297, 338), (304, 374), (262, 402), (250, 392),
                (238, 402), (196, 374)])


def tank(s, c):
    poly(s, c, [(220, 160), (232, 158), (250, 190), (268, 158), (280, 160),
                (292, 214), (288, 290), (298, 344), (202, 344), (212, 290),
                (208, 214)])


def tshirt(s, c):
    top(s, c, 344, "short")


def sweater(s, c):
    top(s, c, 354, "long", pad=4)
    stroke(s, shade(c, 0.75), [(197, 342), (303, 342)], 3)


def hoodie(s, c, up):
    if up:
        oval(s, shade(c, 0.85), 188, 22, 124, 150)
        oval(s, (0, 0, 0, 0), 212, 48, 76, 108, line=False)
    else:
        oval(s, shade(c, 0.85), 206, 134, 88, 46)
    top(s, c, 368, "long", pad=9)
    stroke(s, (235, 235, 235), [(240, 170), (238, 228)])
    stroke(s, (235, 235, 235), [(260, 170), (262, 228)])
    stroke(s, shade(c, 0.65), [(215, 330), (232, 286), (268, 286), (285, 330)], 3)


def jeans(s, c):
    trousers(s, c, 636)


def shorts(s, c):
    poly(s, c, [(204, 318), (296, 318), (308, 378), (298, 452), (256, 456),
                (250, 404), (244, 456), (202, 452), (192, 378)])


def skirt(s, c):
    poly(s, c, [(204, 314), (296, 314), (309, 372), (324, 470), (176, 470), (191, 372)])
    for x in (226, 250, 274):
        stroke(s, shade(c, 0.75), [(x, 340), (x + (x - 250), 468)])


def dress(s, c):
    poly(s, c, [(222, 160), (232, 158), (250, 186), (268, 158), (278, 160),
                (294, 214), (284, 300), (330, 500), (170, 500), (216, 300),
                (206, 214)])
    stroke(s, shade(c, 0.6), [(216, 300), (284, 300)], 3)


def cap(s, c):
    oval(s, c, 207, 30, 86, 58)
    pygame.draw.rect(s, (0, 0, 0, 0), pygame.Rect(200 * S, 70 * S, 100 * S, 22 * S))
    poly(s, c, [(208, 66), (292, 66), (316, 78), (210, 78)])


def sock(side):
    return lambda s, c: footwear(s, c, side, 584)


def shoes(s, c):
    for side in ("left", "right"):
        footwear(s, c, side, 636, sole=(235, 232, 225))


TORSO_ARMS = ["torso", "shoulders", "arms"]
TOP_SHORT = ["torso", "shoulders", "left_arm", "right_arm"]
LEGS_FULL = ["hips", "left_thigh", "right_thigh", "left_knee", "right_knee",
             "left_leg", "right_leg", "left_ankle", "right_ankle"]
SKIRT = ["hips", "left_thigh", "right_thigh"]


def one(name, layer, colour, rgb, slots, draw, durability=80, **extra):
    return dict(name=name, layer=layer, colour=colour, durability=durability,
                modes=[("default", slots, lambda s: draw(s, rgb))], **extra)


def socks(item_id, name, colour, rgb):
    return item_id, dict(
        name=name, layer="underwear", colour=colour, durability=40,
        modes=[(side, [side + "_foot", side + "_ankle"],
                lambda s, side=side: sock(side)(s, rgb))
               for side in ("left", "right")])


ITEMS = [
    ("briefs", one("pink briefs", "underwear", "pink", (226, 152, 180),
                   ["hips", "groin"], briefs, 50)),
    ("tank_top", one("white tank top", "underwear", "white", (238, 238, 234),
                     ["torso"], tank, 40)),
    ("white_tshirt", one("white t-shirt", "base", "white", (246, 244, 240),
                         TOP_SHORT, tshirt)),
    ("red_tshirt", one("red t-shirt", "base", "red", (196, 72, 72),
                       TOP_SHORT, tshirt)),
    ("blue_jeans", one("blue jeans", "base", "blue", (78, 106, 162),
                       LEGS_FULL, jeans, 90, draw_order=1)),
    ("shorts", one("khaki shorts", "base", "brown", (176, 150, 108),
                   SKIRT, shorts, draw_order=1)),
    ("skirt", one("purple skirt", "base", "purple", (142, 88, 176),
                  SKIRT, skirt, 60, draw_order=2)),
    ("dress", one("green dress", "base", "green", (84, 156, 96),
                  ["torso", "shoulders", "hips", "left_thigh", "right_thigh"],
                  dress, 70, draw_order=2)),
    ("blue_sweater", one("blue sweater", "mid", "blue", (90, 122, 204),
                         TORSO_ARMS, sweater, 90)),
    ("grey_hoodie", dict(
        name="grey hoodie", layer="outer", colour="grey", durability=100,
        modes=[("hood_down", TORSO_ARMS,
                lambda s: hoodie(s, (156, 152, 146), False)),
               ("hood_up", TORSO_ARMS + ["top_of_head"],
                lambda s: hoodie(s, (156, 152, 146), True))])),
    socks("white_sock", "white sock", "white", (232, 232, 236)),
    socks("striped_sock", "yellow sock", "yellow", (226, 204, 92)),
    ("sneakers", one("sneakers", "outer", "black", (70, 68, 72),
                     ["feet"], shoes, 120)),
    ("red_cap", one("red cap", "accessory", "red", (196, 60, 60),
                    ["top_of_head"], cap, 40)),
]

# Hit areas on the body: [x, y, width, height] in image pixels.
SLOT_RECTS = {
    "top_of_head": [213, 42, 74, 40], "face": [218, 82, 64, 66],
    "ears": [206, 92, 88, 24], "neck": [232, 140, 36, 24],
    "torso": [202, 164, 96, 130], "belly": [208, 288, 84, 50],
    "back": [212, 170, 76, 160], "hips": [198, 332, 104, 48],
    "groin": [232, 364, 36, 36],
}
for _name, _r in {"shoulder": [188, 160, 30, 36], "arm": [164, 196, 34, 72],
                  "forearm": [142, 268, 36, 80], "wrist": [138, 346, 24, 22],
                  "hand": [132, 366, 30, 36], "thigh": [198, 380, 50, 100],
                  "knee": [206, 480, 36, 40], "leg": [208, 520, 32, 90],
                  "ankle": [208, 610, 28, 32], "foot": [194, 642, 44, 28]}.items():
    x, y, w, h = _r
    SLOT_RECTS["left_" + _name] = [x, y, w, h]
    SLOT_RECTS["right_" + _name] = [W - x - w, y, w, h]


def save_image(path, surface):
    if FORCE or not os.path.exists(path):
        pygame.image.save(pygame.transform.smoothscale(surface, (W, H)), path)


def save_json(path, data):
    if FORCE or not os.path.exists(path):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
            f.write("\n")


def main():
    body_dir = os.path.join(ROOT, "assets", "body")
    clothing_dir = os.path.join(ROOT, "assets", "clothing")
    os.makedirs(body_dir, exist_ok=True)
    os.makedirs(clothing_dir, exist_ok=True)
    save_image(os.path.join(body_dir, "body.png"), draw_body())
    save_json(os.path.join(body_dir, "body.json"),
              {"size": [W, H], "slots": SLOT_RECTS})
    for item_id, spec in ITEMS:
        modes = []
        for mode_name, slots, draw in spec["modes"]:
            suffix = "" if mode_name == "default" else "_" + mode_name
            filename = item_id + suffix + ".png"
            surface = canvas()
            draw(surface)
            save_image(os.path.join(clothing_dir, filename), surface)
            modes.append({"name": mode_name, "slots": slots, "image": filename})
        save_json(os.path.join(clothing_dir, item_id + ".json"), {
            "name": spec["name"], "layer": spec["layer"],
            "colour": spec["colour"], "durability": spec["durability"],
            "draw_order": spec.get("draw_order", 0), "modes": modes})
    print("assets ready in", os.path.join(ROOT, "assets"))


if __name__ == "__main__":
    main()
