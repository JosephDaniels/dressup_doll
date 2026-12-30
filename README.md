# dressup_doll
Kinda like those old dress up doll flash games!

    pip install -r requirements.txt
    python main.py            # add --debug for logging and the overlay
    python -m unittest        # run the tests

Drag clothes from the closet onto the doll; drag them off to remove them.
Controls are listed on screen.

## Where things are
| Path | What it does |
|---|---|
| `model/` | Clothing rules. No pygame. |
| `game/outfit.py` | Dressing rules, save and load |
| `game/assets.py` | Loads art and item files |
| `game/doll_view.py` | Draws the doll, stains and rips |
| `game/closet_panel.py` | The closet list |
| `game/debug.py` | Test keys and overlay |
| `game/config.py` | Sizes, positions, colours |
| `assets/` | Art and item files |
| `art/` | Source mannequin picture and its cut-out mask |
| `tools/make_mannequin.py` | Builds the body and clothing images from `art/` |

## Adding your own clothing
1. Make a **500x720 transparent PNG**. Draw the garment over
   `assets/body/body.png` on a separate layer, then export only the garment.
2. Put it in `assets/clothing/`, with a JSON file next to it:

```json
{
  "name": "black boots",
  "layer": "outer",
  "colour": "black",
  "durability": 100,
  "modes": [{"name": "default", "slots": ["feet", "ankles"],
             "image": "black_boots.png"}]
}
```
3. Press F5 in the game.

Layers, inner to outer: underwear, base, mid, outer, accessory.
Slot names are in `model/body.py`. Optional `draw_order` sorts items that share
a layer (higher is on top). "left" means the left side of the screen.

## The mannequin
`python tools/make_mannequin.py` rebuilds `body.png`, `body.json` and the
clothing images (needs `pip install opencv-python-headless numpy`). It
**overwrites** those files, so give your own clothing new file names.

## Using a different body
Replace `assets/body/body.png`, then edit the hit areas in `body.json`
(`[x, y, width, height]`). F1 shows them. If the size changes, all clothing
images need to match it.
