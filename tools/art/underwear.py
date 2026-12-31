"""Briefs, thong, bra, bikini and tank top."""

from .canvas import (ARMS, TRUNK, band, blob, dots, edge_of, lines, over,
                     paint, part, poly, save_item, trim)

PINK, BLACK, TEAL = (226, 140, 172), (44, 40, 48), (28, 168, 172)
HIPS = ["hips", "groin"]


def cloth(shape, rgb, px=2, **kw):
    return paint(part(TRUNK & shape, px) & ~ARMS, rgb, **kw)


def cups(rgb, px=2):
    """Two rounded cups."""
    return cloth(blob("352,345 378,322 398,305 410,335 424,365 418,388 "
                      "390,392 358,385 345,368")
                 | blob("432,362 448,332 468,305 488,330 514,350 512,372 "
                        "495,386 462,390 437,384"), rgb, px)


def straps(layer, rgb, width=5):
    layer = lines(layer, rgb, "398,307 388,278 384,252", width, loose=True)
    layer = lines(layer, rgb, "468,307 476,285 478,262", width, loose=True)
    return layer


def briefs():
    g = cloth(blob("325,552 370,548 440,550 510,545 540,545 520,575 470,610 "
                   "445,640 430,648 412,640 375,605 330,580"), PINK)
    g = trim(g, edge_of(g, 7), (250, 200, 220))
    g = lines(g, (250, 215, 230), "326,563 430,565 538,557", 2, dash=True)
    return g


def thong():
    g = cloth(blob("388,590 425,598 470,588 455,615 436,645 420,645 405,618"),
              BLACK, 2)
    g = lines(g, BLACK, "322,560 355,572 392,592 425,600 462,590 500,562 "
              "532,548", 6, loose=True)
    return g


def bra():
    g = cups(BLACK)
    g = straps(g, BLACK, 4)
    g = lines(g, BLACK, "332,378 352,384 390,394 424,375 462,392 500,384 "
              "515,368", 8, loose=True)
    g = trim(g, edge_of(g, 5), (130, 120, 135))
    return dots(g, (200, 180, 120), "425,374", 4)


def bikini_top():
    g = cups(TEAL, 3)
    g = lines(g, TEAL, "398,307 402,270 398,248", 4, loose=True)
    g = lines(g, TEAL, "468,307 462,270 448,248", 4, loose=True)
    g = lines(g, TEAL, "330,372 355,382 392,392 424,366 462,392 505,378 "
              "516,362", 5, loose=True)
    g = trim(g, edge_of(g, 4), (240, 245, 245))
    return dots(g, (240, 200, 90), "424,366", 6)


def bikini_bottom():
    g = cloth(blob("332,568 380,578 425,590 475,575 528,555 515,578 468,608 "
                   "445,640 428,648 412,640 385,612 350,595"), TEAL, 3)
    g = trim(g, edge_of(g, 4), (240, 245, 245))
    for tie in ("332,568 318,590 322,615", "332,568 312,578 305,600",
                "528,555 542,580 540,608", "528,555 548,565 556,590"):
        g = lines(g, TEAL, tie, 4, loose=True)
    return dots(g, (240, 200, 90), "333,569 527,556", 5)


def tank_top():
    shape = blob("362,250 378,246 390,290 410,318 430,328 452,312 464,278 "
                 "474,255 488,262 494,300 505,340 530,362 510,400 505,470 "
                 "525,520 430,528 335,522 345,470 362,420 340,380 340,340 "
                 "352,310 360,275")
    g = cloth(shape, (205, 220, 240), 3)
    g = trim(g, edge_of(g, 6), (150, 175, 215))
    for seam in ("372,400 368,460 362,518", "498,395 494,460 505,516"):
        g = lines(g, (150, 165, 195), seam, 2, dash=True)
    return g


def build():
    save_item("briefs", "pink briefs", "underwear", "under", "pink", HIPS,
              briefs(), 50)
    save_item("thong", "black thong", "underwear", "under", "black", HIPS,
              thong(), 30)
    save_item("bra", "black bra", "underwear", "under", "black", ["torso"],
              bra(), 50)
    save_item("bikini_top", "teal bikini top", "underwear", "under", "blue",
              ["torso"], bikini_top(), 40)
    save_item("bikini_bottom", "teal bikini bottom", "underwear", "under",
              "blue", HIPS, bikini_bottom(), 40)
    save_item("tank_top", "white tank top", "underwear", "tops", "white",
              ["torso"], tank_top(), 40)
