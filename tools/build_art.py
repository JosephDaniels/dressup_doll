"""Rebuilds the body, clothing, hair and background images.

    python tools/build_art.py                 # everything
    python tools/build_art.py hair legwear    # only some groups

Needs: pip install opencv-python-headless numpy   (only for this tool)
It OVERWRITES the generated PNGs, so give your own art new file names.
Item .json files are only created if missing, so your edits to them are safe.
"""

import importlib
import sys

GROUPS = ["body", "underwear", "tops", "bottoms", "legwear", "accessories",
          "hair", "backgrounds"]

if __name__ == "__main__":
    wanted = sys.argv[1:] or GROUPS
    unknown = set(wanted) - set(GROUPS)
    if unknown:
        raise SystemExit("unknown group(s) %s. Choose from %s"
                         % (sorted(unknown), GROUPS))
    for group in wanted:
        importlib.import_module("art." + group).build()
        print("built", group)
