class Wardrobe(object):
    """Tracks worn garments and enforces one item per slot, per layer.

    Conflict rule: two garments conflict if they share a slot AND a layer.
    Same slot in different layers is allowed (shirt under jacket).
    Different slots in the same layer is allowed (left sock, right sock).
    """

    def __init__(self):
        self.worn = []   # list of Clothing

    # ----- queries -----

    def garments_at(self, slot, layer=None):
        """Worn garments whose active mode covers `slot`,
        optionally filtered by layer."""
        result = []
        for g in self.worn:
            if slot not in g.is_worn_on_your:
                continue
            if layer is not None and g.layer != layer:
                continue
            result.append(g)
        return result

    def covering(self, slot):
        """All garments covering `slot`, innermost layer first."""
        layer_order = {name: i for i, name in enumerate(LAYERS)}
        return sorted(self.garments_at(slot),
                      key=lambda g: layer_order.get(g.layer, 99))

    def conflicts_for(self, garment, mode=None):
        """Return the list of (slot, layer, existing_garment) conflicts
        that would prevent wearing `garment` in `mode` (default: its
        current mode)."""
        if mode is None:
            mode = garment.current_mode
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

    # ----- mutation -----

    def wear(self, garment, mode=None):
        """Put `garment` on. Returns True on success, False on conflict."""
        if garment in self.worn:
            # already wearing it — just switch mode, checking conflicts
            pass
        target_mode = mode
        if target_mode is not None:
            # validate the mode name before mutating
            if not any(m.name == target_mode for m in garment.wear_modes):
                raise ValueError("no wear mode named %r" % target_mode)
        conflicts = self.conflicts_for(garment, target_mode)
        if conflicts:
            return False
        if target_mode is not None:
            garment.set_wear_mode(target_mode)
        if garment not in self.worn:
            self.worn.append(garment)
        return True

    def take_off(self, garment):
        if garment in self.worn:
            self.worn.remove(garment)
            return True
        return False

    def change_mode(self, garment, mode):
        """Switch a worn garment's mode, refusing if the new mode conflicts."""
        if garment not in self.worn:
            return False
        return self.wear(garment, mode=mode)

    def describe(self):
        """Human-readable list of what's being worn, innermost first."""
        layer_order = {name: i for i, name in enumerate(LAYERS)}
        ordered = sorted(self.worn,
                         key=lambda g: layer_order.get(g.layer, 99))
        if not ordered:
            return "wearing nothing"
        return "wearing: " + "; ".join(
            "%s (%s)" % (g.name or "garment", g.layer) for g in ordered)