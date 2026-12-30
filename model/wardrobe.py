"""What is being worn. Two garments conflict if they share a slot AND a layer."""

import json

from .body import LAYERS
from .clothing import Clothing


class Wardrobe(object):
    def __init__(self):
        self.worn = []

    def garments_at(self, slot, layer=None):
        result = []
        for g in self.worn:
            if slot not in g.is_worn_on_your:
                continue
            if layer is not None and g.layer != layer:
                continue
            result.append(g)
        return result

    def covering(self, slot):
        layer_order = {name: i for i, name in enumerate(LAYERS)}
        return sorted(self.garments_at(slot),
                      key=lambda g: layer_order.get(g.layer, 99))

    def conflicts_for(self, garment, mode=None):
        if mode is None:
            mode = garment.current_mode
        elif isinstance(mode, str):  # accept a mode name too
            found = next((m for m in garment.wear_modes if m.name == mode), None)
            if found is None:
                raise ValueError("no wear mode named %r" % mode)
            mode = found
        if mode is None:
            return []
        conflicts = []
        for slot in mode.slots:
            for existing in self.garments_at(slot, layer=garment.layer):
                if existing is garment:
                    continue
                conflicts.append((slot, garment.layer, existing))
        return conflicts

    def can_wear(self, garment, mode=None):
        return not self.conflicts_for(garment, mode)

    def wear(self, garment, mode=None):
        if self.conflicts_for(garment, mode):
            return False
        if mode is not None:
            garment.set_wear_mode(mode)
        if garment not in self.worn:
            self.worn.append(garment)
        return True

    def take_off(self, garment):
        if garment in self.worn:
            self.worn.remove(garment)
            return True
        return False

    def change_mode(self, garment, mode):
        if garment not in self.worn:
            return False
        return self.wear(garment, mode=mode)

    def describe(self):
        layer_order = {name: i for i, name in enumerate(LAYERS)}
        ordered = sorted(self.worn,
                         key=lambda g: layer_order.get(g.layer, 99))
        if not ordered:
            return "wearing nothing"
        return "wearing: " + "; ".join(
            "%s (%s)" % (g.name or "garment", g.layer) for g in ordered)

    def to_dict(self):
        return {"worn": [g.to_dict() for g in self.worn]}

    @classmethod
    def from_dict(cls, data):
        w = cls()
        w.worn = [Clothing.from_dict(g) for g in data.get("worn", [])]
        return w

    def save(self, path):
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path):
        with open(path) as f:
            return cls.from_dict(json.load(f))
