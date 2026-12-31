"""Jeans, shorts, skirts and the dress."""

from .canvas import (ARMS, HANDS, TRUNK, band, blob, curve, dots, edge_of,
                     lines, over, paint, part, poly, save, save_item, trim)

GOLD = (200, 155, 90)


def jeans():
    # the right foot sits higher in the picture, so that leg ends sooner
    waist = poly("0,505 832,505 832,1092 420,1092 420,1142 0,1142")
    g = paint(part(TRUNK & waist, 5) & ~ARMS, (74, 104, 160), grain=0.1,
              wrinkle=0.08, seed=3)
    dark = (45, 62, 100)
    g = trim(g, band(498, 532), dark)
    for row in ("325,532 425,540 535,528", "325,515 425,522 535,510"):
        g = lines(g, GOLD, row, 2, dash=True)
    for seam in (
            "428,540 428,590 430,635",                  # fly
            "448,540 450,590 434,612",
            "332,560 360,580 390,570 400,540",          # front pockets
            "460,538 470,572 500,578 532,556",
            "340,600 345,700 330,830 318,940 300,1135",  # outer seams
            "520,600 522,700 515,830 522,940 512,1090",
            "415,640 390,780 355,900 335,1135",
            "445,640 465,780 485,900 495,1090"):
        g = lines(g, GOLD, seam, 2, dash=True)
    for crease in ("335,815 355,835 385,825", "340,850 362,858 380,848",
                   "465,815 490,832 515,818", "300,1100 320,1112 340,1102",
                   "486,1055 505,1068 525,1056"):
        g = lines(g, dark, crease, 3)
    return dots(g, (215, 180, 100), "427,518", 6)


def shorts():
    g = paint(part(TRUNK & band(505, 735), 6) & ~ARMS, (178, 154, 112),
              grain=0.09, seed=4)
    dark = (115, 98, 68)
    g = trim(g, band(498, 532), dark)
    g = trim(g, band(710, 745), (205, 185, 145))
    for seam in ("428,535 430,635", "330,560 365,590 398,545",
                 "465,545 495,590 530,560", "320,708 415,712",
                 "440,712 535,706"):
        g = lines(g, dark, seam, 3, dash=True)
    return dots(g, (90, 70, 50), "428,518", 6)


def pleated(shape_mask, hips_to, rgb, pleats, hem, folds):
    """A loose skirt: a flared shape, a snug waist, pleats and a stitched hem."""
    g = paint((shape_mask | part(TRUNK & band(505, hips_to), 5))
              & ~HANDS & ~ARMS, rgb, pleats=pleats)
    dark = tuple(int(c * 0.6) for c in rgb)
    for fold in folds:
        g = lines(g, dark, fold, 3)
    g = lines(g, tuple(min(255, c + 60) for c in rgb), hem, 2, dash=True)
    return trim(g, band(498, 528), dark)


def skirt():
    shape = blob("353,500 430,494 505,497 540,575 565,665 592,765 540,788 "
                 "490,772 440,796 385,776 335,792 285,772 312,660 330,575")
    return pleated(shape, 640, (136, 84, 172), 11,
                   "292,762 340,778 388,764 440,782 492,760 540,775 585,755",
                   ["390,540 370,650 345,770", "428,540 428,660 428,785",
                    "468,540 488,650 505,765"])


def miniskirt():
    shape = blob("352,498 430,492 506,495 535,560 552,660 500,682 430,690 "
                 "360,682 300,668 318,590")
    g = paint((shape | part(TRUNK & band(505, 630), 5)) & ~HANDS & ~ARMS,
              (50, 48, 58), grain=0.1, seed=21)
    white = (185, 185, 200)
    g = trim(g, band(492, 530), (105, 40, 70))
    for row in ("322,528 430,536 535,522", "312,662 370,674 430,682 "
                "495,674 545,652", "430,532 432,600 430,682",
                "335,560 370,578 398,540", "462,540 492,578 525,555"):
        g = lines(g, white, row, 2, dash=True)
    return dots(g, (215, 180, 100), "430,515 430,556 430,590 430,624", 5)


def dress():
    rgb, dark = (70, 146, 92), (38, 92, 56)
    bodice_shape = blob("362,250 378,246 392,292 412,320 430,330 450,314 "
                        "464,280 474,255 488,262 494,300 505,340 528,362 "
                        "506,420 505,485 340,485 362,420 340,380 340,340 "
                        "352,310 360,275")
    bodice = part(TRUNK & bodice_shape, 5) & ~ARMS
    flare = blob("352,462 425,475 500,460 532,550 565,690 605,838 540,868 "
                 "490,845 440,884 385,852 325,876 262,848 295,700 322,575")
    g = over(paint(flare & ~HANDS & ~ARMS, rgb, pleats=17),
             paint(bodice, rgb, outline=False, seed=6))
    g = trim(g, edge_of(g, 5) & band(0, 450), (210, 235, 215))
    g = lines(g, dark, "348,470 425,486 508,466", 16)
    for fold in ("395,490 372,660 330,850", "428,492 430,670 440,870",
                 "462,488 488,660 500,838", "370,488 340,640 285,830",
                 "485,482 525,640 575,830"):
        g = lines(g, dark, fold, 3)
    g = lines(g, (210, 235, 215), "270,838 325,862 385,840 440,870 490,832 "
              "540,854 598,828", 3, dash=True)
    g = lines(g, (240, 200, 90), "424,482 405,510 398,545", 4, loose=True)
    g = lines(g, (240, 200, 90), "424,482 446,508 455,540", 4, loose=True)
    return dots(g, (240, 200, 90), "425,482", 8)


def build():
    save(jeans(), "clothing", "blue_jeans.png")
    save(shorts(), "clothing", "shorts.png")
    save(skirt(), "clothing", "skirt.png")
    save(dress(), "clothing", "dress.png")
    save_item("miniskirt", "black miniskirt", "base", "bottoms", "black",
              ["hips"], miniskirt(), 50, draw_order=2)
