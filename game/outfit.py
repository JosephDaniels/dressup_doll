"""The rules of dressing the doll: dropping, taking off, modes, save/load.

No drawing or input here, so it can be tested on its own.
"""

import json
import logging

from model import LAYERS, Clothing, Wardrobe

log = logging.getLogger(__name__)


class Outfit:
    def __init__(self, items, slot_rects):
        self.items = list(items)
        self.slot_rects = slot_rects
        self.wardrobe = Wardrobe()

    def item_for(self, garment):
        return next(i for i in self.items if i.clothing is garment)

    def is_worn(self, item):
        return item.clothing in self.wardrobe.worn

    def worn_items(self):
        """Worn items in drawing order, innermost first."""
        items = [self.item_for(g) for g in self.wardrobe.worn]
        return sorted(items, key=lambda i: (
            LAYERS.index(i.clothing.layer), i.draw_order))

    def mode_for_drop(self, item, body_pos):
        """For socks and similar: pick the side nearest to where it dropped.
        Modes that overlap each other (hood up/down) keep the current mode."""
        c = item.clothing
        sets = [set(m.slots) for m in c.wear_modes]
        if len(sets) < 2 or any(a & b for n, a in enumerate(sets)
                                for b in sets[n + 1:]):
            return c.current_mode.name

        def distance(mode):
            rects = [self.slot_rects[s] for s in mode.slots
                     if s in self.slot_rects]
            return min(((r.centerx - body_pos[0]) ** 2 +
                        (r.centery - body_pos[1]) ** 2 for r in rects),
                       default=float("inf"))

        return min(c.wear_modes, key=distance).name

    def put_on(self, item, mode=None):
        """Returns (worked, message)."""
        c = item.clothing
        mode = mode or c.current_mode.name
        if not c.wearable:
            return False, "%s is too damaged to wear." % c.name
        conflicts = self.wardrobe.conflicts_for(c, mode)
        if conflicts:
            slot, layer, existing = conflicts[0]
            return False, "Can't wear %s: %s is already on %s (%s layer)." % (
                c.name, existing.name, slot, layer)
        self.wardrobe.wear(c, mode=mode)
        log.debug("wear %s as %s -> %s", c.item_id, mode,
                  self.wardrobe.describe())
        return True, "Put on %s." % c.name

    def take_off(self, item):
        if self.wardrobe.take_off(item.clothing):
            log.debug("take off %s", item.clothing.item_id)
            return True, "Took off %s." % item.clothing.name
        return False, "%s isn't being worn." % item.clothing.name

    def cycle_mode(self, item):
        c = item.clothing
        if len(c.wear_modes) < 2:
            return False, "%s only has one way to wear it." % c.name
        names = [m.name for m in c.wear_modes]
        name = names[(names.index(c.current_mode.name) + 1) % len(names)]
        if not self.is_worn(item):
            c.set_wear_mode(name)
        elif not self.wardrobe.change_mode(c, name):
            return False, "Something is in the way of %s." % name
        return True, "%s: %s" % (c.name, name)

    def save(self, path):
        data = {"items": [i.clothing.to_dict() for i in self.items],
                "worn": [g.item_id for g in self.wardrobe.worn]}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self, path):
        """Restore garment state and what was worn. All or nothing: a bad file
        raises and leaves the current outfit alone."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        saved = {d["item_id"]: Clothing.from_dict(d) for d in data["items"]}
        worn_ids = list(data["worn"])
        by_id = {}
        for item in self.items:
            c = saved.get(item.clothing.item_id)
            if c is not None:
                # keep the art usable if wear modes changed since saving
                if (c.current_mode is None
                        or c.current_mode.name not in item.images
                        or {m.name for m in c.wear_modes} - set(item.images)):
                    log.warning("%s changed since saving; reset", c.item_id)
                else:
                    item.clothing = c
            by_id[item.clothing.item_id] = item
        self.wardrobe = Wardrobe()
        for item_id in worn_ids:
            if item_id in by_id:
                self.wardrobe.worn.append(by_id[item_id].clothing)
