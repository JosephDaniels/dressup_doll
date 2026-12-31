"""Socks, stockings, fishnets and sneakers. Left and right are separate."""

import numpy as np

from .canvas import (TRUNK, YY, band, edge_of, grow, lines, over, paint, part,
                     poly, save, save_item, trim, wrap)

HALF = {"left": poly("0,0 420,0 420,1248 0,1248"),
        "right": poly("420,0 832,0 832,1248 420,1248")}
THIGH_TOP = {"left": 735, "right": 728}
LEG_SLOTS = ["thigh", "knee", "leg", "ankle", "foot"]


def leg(side, top, px=3):
    return part(TRUNK & HALF[side] & band(top, 1248), px)


def sock(side, rgb):
    mask = leg(side, 1045 if side == "left" else 1005, 4)
    g = paint(mask, rgb, grain=0.08)
    top = 1045 if side == "left" else 1005
    rib = tuple(int(c * 0.7) for c in rgb)
    for y in (top + 8, top + 18, top + 28):
        g = lines(g, rib, "200,%d 420,%d 640,%d" % (y, y + 4, y), 3)
    return g


def lace_band(g, side, rgb):
    """The decorated top of a stocking."""
    top = THIGH_TOP[side]
    g = over(g, paint(leg(side, top, 3) & band(top - 6, top + 34), rgb))
    for y, dash in ((top + 6, True), (top + 28, False)):
        g = lines(g, (200, 195, 210), "200,%d 420,%d 640,%d" % (y, y + 5, y),
                  2, dash=dash)
    for y in (top + 17,):
        g = lines(g, (225, 220, 235), "200,%d 420,%d 640,%d" % (y, y + 5, y),
                  5, dash=True)
    return g


def stocking(side):
    mask = leg(side, THIGH_TOP[side], 2)
    g = paint(mask, (48, 40, 50), grain=0.05, wrinkle=0.02, alpha_value=165)
    g = lines(g, (20, 16, 24), "%s" % (
        "372,745 350,850 325,960 308,1100 300,1150" if side == "left"
        else "485,740 490,860 508,960 505,1090 540,1140"), 2)
    return lace_band(g, side, (38, 32, 42))


def fishnet(side):
    top = THIGH_TOP[side]
    mask = leg(side, top, 2)
    around = wrap(mask) * 46.0
    a = (around + YY * 0.75) % 17.0
    b = (around - YY * 0.75) % 17.0
    net = mask & ((a < 2.9) | (b < 2.9) | edge_of(paint(mask, (0, 0, 0)), 2))
    g = paint(net, (30, 26, 34), outline=False, grain=0, wrinkle=0)
    return lace_band(g, side, (30, 26, 34))


def sneakers():
    feet = part(TRUNK & poly("0,1142 420,1142 420,1095 832,1095 832,1248 "
                             "0,1248"), 8)
    moved = np.zeros_like(feet)
    moved[9:] = feet[:-9]
    sole = paint(moved & ~feet | moved & band(1170, 1248), (232, 228, 220))
    upper = paint(feet, (62, 60, 68), grain=0.08)
    white = (235, 235, 240)
    for row in ("285,1160 305,1166 322,1158", "284,1170 306,1177 326,1168",
                "505,1118 520,1130 540,1126", "512,1132 530,1143 550,1138",
                "280,1148 302,1154 320,1146", "498,1105 514,1116 532,1112"):
        upper = lines(upper, white, row, 3)
    upper = lines(upper, white, "272,1188 300,1178 335,1188", 2, dash=True)
    upper = lines(upper, white, "520,1158 548,1145 578,1165", 2, dash=True)
    return over(sole, upper)


def build():
    save(sneakers(), "clothing", "sneakers.png")
    for name, rgb in (("white_sock", (236, 238, 244)),
                      ("striped_sock", (232, 196, 70))):
        for side in ("left", "right"):
            image = sock(side, rgb)
            if name == "striped_sock":
                for y in range(1070, 1200, 26):
                    image = trim(image, band(y, y + 9), (60, 60, 90))
            save(image, "clothing", "%s_%s.png" % (name, side))
    for side in ("left", "right"):
        slots = ["%s_%s" % (side, s) for s in LEG_SLOTS]
        save_item("stocking_" + side, side + " stocking", "underwear", "legs",
                  "black", slots, stocking(side), 30)
        save_item("fishnet_" + side, side + " fishnet", "underwear", "legs",
                  "black", slots, fishnet(side), 30)
