"""Settings you may want to tweak."""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT, "assets")
SAVE_PATH = os.path.join(ROOT, "outfit.json")

SCREEN_W, SCREEN_H = 1100, 760
DOLL_POS = (60, 20)                     # top-left of the body image
CLOSET_RECT = (790, 20, 290, 720)       # x, y, width, height
ITEM_H = 44
CATEGORY_ORDER = ["under", "tops", "bottoms", "legs", "arms", "shoes",
                  "hair", "hats"]

BG = (247, 242, 233)
PANEL_BG = (233, 227, 216)
PANEL_BORDER = (150, 138, 122)
CARD = (243, 238, 228)
CARD_WORN = (208, 234, 208)
TEXT = (45, 40, 35)
HIGHLIGHT = (255, 224, 140)
STAIN_RGB = {"blood": (130, 20, 20), "dirt": (110, 80, 45),
             "slime": (80, 170, 70), "mud": (100, 70, 40),
             "oil": (30, 30, 30), "sweat": (200, 190, 90)}
