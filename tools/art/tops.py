"""T-shirts, sweater and hoodie."""

from .canvas import (ARMS, HANDS, TRUNK, band, blob, dots, edge_of, ellipse,
                     lines, over, paint, part, poly, save, trim)

NECKLINE = blob("240,255 330,245 388,236 398,258 412,272 428,277 444,270 "
                "458,250 465,234 520,240 585,250 610,500 600,720 420,725 "
                "240,720 235,500")


def top(hem, sleeve_end, px):
    trunk = part(TRUNK & NECKLINE & band(0, hem), px)
    arms = part(ARMS & NECKLINE & band(0, sleeve_end), px)
    return (trunk | arms) & ~HANDS


def collar(g, rgb, width=8):
    return lines(g, rgb, "386,238 398,258 412,272 428,277 444,270 458,250 "
                 "464,236", width)


def side_seams(g, rgb):
    for seam in ("355,330 372,420 362,480 350,535", "505,360 494,430 500,485 "
                 "520,535", "345,285 332,320 340,350", "505,285 515,330 "
                 "505,350"):
        g = lines(g, rgb, seam, 2, dash=True)
    return g


def tshirt(rgb, accent):
    g = paint(top(540, 390, 5), rgb)
    g = collar(g, accent, 9)
    g = side_seams(g, accent)
    g = trim(g, band(530, 546), accent)
    g = lines(g, accent, "285,378 310,384 342,388", 4)
    g = lines(g, accent, "515,384 540,380 565,372", 4)
    return g


def sweater():
    rgb, rib = (78, 112, 196), (48, 72, 135)
    mask = top(575, 592, 9)
    g = paint(mask, rgb, grain=0.09, wrinkle=0.09, seed=5)
    g = collar(g, rib, 14)
    for x in range(322, 560, 9):  # ribbed hem
        g = lines(g, rib, "%d,552 %d,584" % (x, x), 3)
    for y in (562, 572, 582):     # ribbed cuffs
        g = lines(g, rib, "240,%d 280,%d 310,%d" % (y, y + 3, y), 3)
        g = lines(g, rib, "550,%d 590,%d 610,%d" % (y, y - 3, y), 3)
    for x in (398, 430, 462):     # cable knit
        for shift in (0, 10):
            zig = " ".join("%d,%d" % (x + (shift if i % 2 else 10 - shift), y)
                           for i, y in enumerate(range(315, 540, 22)))
            g = lines(g, rib, zig, 2)
    return side_seams(g, rib)


def hoodie_base():
    rgb, dark = (150, 150, 154), (92, 92, 100)
    g = paint(top(610, 596, 13), rgb, grain=0.07, wrinkle=0.1, seed=9)
    g = lines(g, dark, "428,282 430,420 428,520 430,600", 4)   # zipper
    for seam in ("420,285 422,600", "438,285 437,600"):
        g = lines(g, (200, 200, 205), seam, 2, dash=True)
    g = lines(g, dark, "350,590 362,545 384,500 420,500", 4)   # pockets
    g = lines(g, dark, "440,500 472,498 494,545 508,585", 4)
    g = trim(g, band(585, 624), dark)
    for y in (572, 582):
        g = lines(g, dark, "240,%d 310,%d" % (y, y), 3)
        g = lines(g, dark, "545,%d 615,%d" % (y, y), 3)
    for cord in ("405,285 398,330 392,392", "448,285 450,340 446,398"):
        g = lines(g, (240, 240, 240), cord, 4)
    g = dots(g, (200, 200, 205), "392,396 446,402", 5)
    return side_seams(g, dark)


def hoodie_down():
    fold = paint(blob("348,262 356,222 376,226 395,255 415,268 440,240 "
                      "466,212 494,228 504,264 470,285 438,296 395,290"),
                 (128, 128, 136), wrinkle=0.12, seed=11)
    fold = lines(fold, (80, 80, 90), "362,240 385,268 418,282 450,265 "
                 "486,232", 3)
    return over(hoodie_base(), fold)


def hoodie_up():
    outer = (blob("338,150 344,92 376,58 418,48 462,62 490,100 494,160 "
                  "482,212 500,262 462,284 420,290 368,270 352,215"))
    face = ellipse((397, 150), (44, 72), 8)
    hood = paint(outer & ~face, (150, 150, 154), wrinkle=0.12, seed=13)
    hood = lines(hood, (80, 80, 90), "356,115 376,78 405,68 440,80 455,120 "
                 "454,180 436,228 410,250", 6)
    hood = lines(hood, (110, 110, 118), "418,50 450,90 476,140 470,215", 2,
                 dash=True)
    return over(hoodie_base(), hood)


def build():
    # these items already have .json files; only their pictures are redrawn
    save(tshirt((236, 238, 244), (150, 158, 180)), "clothing",
         "white_tshirt.png")
    save(tshirt((196, 58, 62), (250, 225, 220)), "clothing", "red_tshirt.png")
    save(sweater(), "clothing", "blue_sweater.png")
    save(hoodie_down(), "clothing", "grey_hoodie_hood_down.png")
    save(hoodie_up(), "clothing", "grey_hoodie_hood_up.png")
