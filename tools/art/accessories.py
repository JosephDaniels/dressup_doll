"""Cap and arm sleeves."""

from .canvas import (ARMS, ARM_L, ARM_R, HANDS, TRUNK, YY, band, blob, dots,
                     edge_of, lines, over, paint, part, save, save_item, trim,
                     wrap)


def cap():
    crown = part(TRUNK & band(0, 124), 8) & band(0, 130)
    g = paint(crown, (196, 52, 56), grain=0.08)
    seam = (120, 26, 32)
    for panel in ("408,64 385,85 368,124", "408,64 412,95 405,128",
                  "408,64 440,85 456,122"):
        g = lines(g, seam, panel, 2)
    g = dots(g, (170, 40, 46), "409,66", 6)
    brim = paint(blob("350,108 392,112 428,120 418,134 385,143 345,144 "
                      "310,138 324,122"), (160, 36, 44))
    brim = lines(brim, (240, 200, 200), "322,135 355,137 385,136 415,128", 2,
                 dash=True)
    return over(g, brim)


def sleeve(side):
    """An arm warmer from above the elbow to the wrist."""
    arm = ARM_L if side == "left" else ARM_R
    mask = part(ARMS & arm & band(385, 592), 3) & ~(HANDS & band(596, 800))
    g = paint(mask, (58, 44, 80), grain=0.08)
    around = wrap(mask)
    stripes = mask & (((around * 14 + 0 * YY) % 6.0) < 1.2)
    g[stripes, :3] *= 1.5
    g = trim(g, band(378, 402) | band(574, 600), (170, 120, 210))
    return g.clip(0, 255)


def build():
    save(cap(), "clothing", "red_cap.png")
    for side in ("left", "right"):
        save_item("sleeve_" + side, side + " arm sleeve", "underwear", "arms",
                  "purple",
                  ["%s_%s" % (side, s) for s in ("arm", "forearm", "wrist")],
                  sleeve(side), 40)
