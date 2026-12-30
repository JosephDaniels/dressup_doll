### This module is designed to keep track of individual pieces of clothing!
### Hard hats required!! It's a joke get it because this module is under construction

import json

BODY_PARTS = [
    # head
    "top_of_head", "face", "ears", "neck",
    # upper body
    "torso", "belly", "back",
    "left_shoulder", "right_shoulder",
    "right_arm", "right_forearm", "right_wrist", "right_hand",
    "left_arm", "left_forearm", "left_wrist", "left_hand",
    # lower body
    "hips", "groin",
    "right_thigh", "right_knee", "right_leg", "right_ankle", "right_foot",
    "left_thigh", "left_knee", "left_leg", "left_ankle", "left_foot",
]

LAYERS = ["underwear", "base", "mid", "outer", "accessory"]

DAMAGE_KINDS = {"rip", "hole", "tear", "burn"}

SLOT_ALIASES = {
    "arms":      ["left_arm", "right_arm",
                  "left_forearm", "right_forearm"],
    "legs":      ["left_leg", "right_leg",
                  "left_thigh", "right_thigh",
                  "left_ankle", "right_ankle",
                  "left_knee", "right_knee"],
    "hands":     ["left_hand", "right_hand"],
    "feet":      ["left_foot", "right_foot"],
    "wrists":    ["left_wrist", "right_wrist"],
    "shoulders": ["left_shoulder", "right_shoulder"],
    # new:
    "upper_body": ["torso", "belly", "back",
                   "left_shoulder", "right_shoulder"],
    "lower_body": ["hips", "groin",
                   "left_thigh", "right_thigh",
                   "left_knee", "right_knee"],
    "head":      ["top_of_head", "face", "ears"],
}

STAIN_WORDS = [
    (0,   "clean of"),
    (10,  "a little"),
    (30,  "noticeably"),
    (60,  "heavily"),
    (85,  "soaked in"),
    (100, "completely covered in"),
]

SMELL_WORDS = [
    (0,   "no"),
    (10,  "faint"),
    (30,  "noticeable"),
    (60,  "strong"),
    (85,  "overwhelming"),
    (100, "unbearable"),
]

SIZE_WORDS = [
    (0,   "tiny"),
    (10,  "small"),
    (30,  "medium"),
    (60,  "large"),
    (85,  "huge"),
    (100, "gaping"),
]

STAIN_COLOURS = {
    "blood": "dark red",
    "dirt":  "brown",
    "slime": "green",
    "mud":   "brown",
    "oil":   "black",
    "sweat": "yellowish",
}
DEFAULT_STAIN_COLOUR = "stained"


def _word(table, value):
    for threshold, word in reversed(table):
        if value >= threshold:
            return word
    return table[0][1]


def _expand_slots(slots):
    expanded = []
    for slot in slots:
        if slot in SLOT_ALIASES:
            expanded.extend(SLOT_ALIASES[slot])
        elif slot in BODY_PARTS:
            expanded.append(slot)
        else:
            raise ValueError("unknown body part %r" % slot)
    return expanded


# ---- wear modes ----

class WearMode(object):
    def __init__(self, name, slots):
        self.name = name
        self.slots = list(slots)

    def to_dict(self):
        return {"name": self.name, "slots": list(self.slots)}

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["slots"])

    def __repr__(self):
        return "WearMode(%r, %r)" % (self.name, self.slots)


# ---- damage records ----

class Damage(object):
    def __init__(self, kind="rip", location="", size=10):
        self.kind = kind
        self.location = location
        self.size = max(0, min(100, size))

    def describe(self):
        size_word = _word(SIZE_WORDS, self.size)
        where = " at %s" % self.location if self.location else ""
        return "%s%s (%s)" % (self.kind, where, size_word)

    def to_dict(self):
        return {"kind": self.kind, "location": self.location,
                "size": self.size}

    @classmethod
    def from_dict(cls, data):
        return cls(data["kind"], data.get("location", ""),
                   data.get("size", 10))

    def __repr__(self):
        return "Damage(%r, %r, %d)" % (self.kind, self.location, self.size)


# ---- stain records ----

class Stain(object):
    def __init__(self, kind="dirt", location="", source="", severity=50):
        self.kind = kind
        self.location = location
        self.source = source
        self.severity = max(0, min(100, severity))

    def describe(self):
        word = _word(STAIN_WORDS, self.severity)
        where = " on %s" % self.location if self.location else ""
        if self.source:
            return "%s %s%s (from %s)" % (word, self.kind, where, self.source)
        return "%s %s%s" % (word, self.kind, where)

    def to_dict(self):
        return {"kind": self.kind, "location": self.location,
                "source": self.source, "severity": self.severity}

    @classmethod
    def from_dict(cls, data):
        return cls(data["kind"], data.get("location", ""),
                   data.get("source", ""), data.get("severity", 50))

    def __repr__(self):
        return "Stain(%r, %r, %r, %d)" % (
            self.kind, self.location, self.source, self.severity)


# ---- smell records ----

class Smell(object):
    def __init__(self, kind="body_odor", source="", severity=50):
        self.kind = kind
        self.source = source
        self.severity = max(0, min(100, severity))

    def describe(self):
        word = _word(SMELL_WORDS, self.severity)
        if self.source:
            return "smells %s of %s's %s" % (word, self.source, self.kind)
        return "smells %s of %s" % (word, self.kind)

    def to_dict(self):
        return {"kind": self.kind, "source": self.source,
                "severity": self.severity}

    @classmethod
    def from_dict(cls, data):
        return cls(data["kind"], data.get("source", ""),
                   data.get("severity", 50))

    def __repr__(self):
        return "Smell(%r, %r, %d)" % (self.kind, self.source, self.severity)


# ---- pockets ----

class Pocket(object):
    def __init__(self, name="", capacity=1):
        self.name = name
        self.capacity = capacity
        self.items = []

    @property
    def is_full(self):
        return len(self.items) >= self.capacity

    @property
    def free_space(self):
        return max(0, self.capacity - len(self.items))

    def add(self, item):
        if self.is_full:
            return False
        self.items.append(item)
        return True

    def remove(self, item):
        if item in self.items:
            self.items.remove(item)
            return True
        return False

    def contains(self, item):
        return item in self.items

    def describe(self):
        if not self.items:
            return "empty"
        return ", ".join(getattr(i, "name", str(i)) or "item"
                         for i in self.items)

    def to_dict(self):
        return {
            "name": self.name,
            "capacity": self.capacity,
            "items": [_item_to_dict(i) for i in self.items],
        }

    @classmethod
    def from_dict(cls, data):
        p = cls(data.get("name", ""), data.get("capacity", 1))
        p.items = [x for x in
                   (_item_from_dict(i) for i in data.get("items", []))
                   if x is not None]
        return p

    def __repr__(self):
        return "Pocket(%r, capacity=%d, items=%d)" % (
            self.name, self.capacity, len(self.items))


def _item_to_dict(item):
    if isinstance(item, Clothing):
        return {"_type": "Clothing", "data": item.to_dict()}
    if isinstance(item, Pocket):
        return {"_type": "Pocket", "data": item.to_dict()}
    return {"_type": "Unknown", "name": getattr(item, "name", str(item))}


def _item_from_dict(data):
    kind = data.get("_type")
    if kind == "Clothing":
        return Clothing.from_dict(data["data"])
    if kind == "Pocket":
        return Pocket.from_dict(data["data"])
    print("warning: dropping unsaved item %r" % data.get("name"))
    return None


# ---- clothing ----

class Clothing(object):
    def __init__(self):
        # Identification
        self.name = ""
        self.description = ""
        self.material = ""
        self.colours = {}

        # Wear configuration
        self.wear_modes = []
        self.current_mode = None
        self.layer = "base"

        # Clothing State
        self.max_durability = 0
        self.current_durability = 0

        self.damages = []
        self.stains = []
        self.smells = []

        self.is_sweaty = False

        # Clothing stats
        self.insulation = 0
        self.flattering = 0

        # Pockets
        self.pockets = []

    # ----- colour -----

    def set_colour(self, colour, part="primary"):
        self.colours[part] = colour

    @property
    def primary_colour(self):
        return self.colours.get("primary", "")

    def stain_colours(self):
        seen = []
        for s in self.stains:
            c = STAIN_COLOURS.get(s.kind, DEFAULT_STAIN_COLOUR)
            if c not in seen:
                seen.append(c)
        return seen

    def display_colour(self):
        base = self.primary_colour
        stains = self.stain_colours()
        if not stains:
            return base
        if not base:
            return ", ".join(stains)
        worst = max(self.stains, key=lambda s: s.severity)
        word = _word(STAIN_WORDS, worst.severity)
        stain_colour = STAIN_COLOURS.get(worst.kind, DEFAULT_STAIN_COLOUR)
        return "%s (%s %s-stained)" % (base, word, stain_colour)

    # ----- layer -----

    def set_layer(self, layer):
        if layer not in LAYERS:
            raise ValueError("unknown layer %r" % layer)
        self.layer = layer

    # ----- wear modes -----

    def add_wear_mode(self, name, slots):
        expanded = _expand_slots(slots)
        mode = WearMode(name, expanded)
        self.wear_modes.append(mode)
        if self.current_mode is None:
            self.current_mode = mode
        return mode

    def set_wear_mode(self, name):
        for mode in self.wear_modes:
            if mode.name == name:
                self.current_mode = mode
                return
        raise ValueError("no wear mode named %r" % name)

    def can_be_worn_on(self, slot):
        if slot in SLOT_ALIASES:
            return any(self.can_be_worn_on(s) for s in SLOT_ALIASES[slot])
        return any(slot in mode.slots for mode in self.wear_modes)

    @property
    def is_worn_on_your(self):
        if self.current_mode is None:
            return []
        return list(self.current_mode.slots)

    # ----- derived state -----

    @property
    def is_ripped(self):
        return any(d.kind in ("rip", "tear") for d in self.damages)

    @property
    def has_holes(self):
        return any(d.kind == "hole" for d in self.damages)

    @property
    def is_bloody(self):
        return any(s.kind == "blood" for s in self.stains)

    @property
    def is_dirty(self):
        return any(s.kind == "dirt" for s in self.stains)

    @property
    def is_slimy(self):
        return any(s.kind == "slime" for s in self.stains)

    @property
    def is_smelly(self):
        return bool(self.smells)

    @property
    def is_clean(self):
        return not (self.stains or self.smells or self.is_sweaty)

    @property
    def wearable(self):
        return self.current_durability > 0 and not self.is_ripped

    # ----- damage API -----

    def add_damage(self, kind="rip", location="", size=10):
        if kind not in DAMAGE_KINDS:
            raise ValueError("unknown damage kind %r" % kind)
        d = Damage(kind, location, size)
        self.damages.append(d)
        return d

    def rip(self, location="", size=10):
        return self.add_damage("rip", location, size)

    def hole(self, location="", size=10):
        return self.add_damage("hole", location, size)

    def remove_damage(self, damage):
        if damage in self.damages:
            self.damages.remove(damage)
        else:
            print("could not find damage %r" % damage)

    def damages_at(self, location):
        return [d for d in self.damages if d.location == location]

    # ----- stain API -----

    def add_stain(self, kind="dirt", location="", source="", severity=50):
        severity = max(0, min(100, severity))
        if severity == 0:
            return None
        for s in self.stains:
            if (s.kind == kind and s.location == location
                    and s.source == source):
                s.severity = max(s.severity, severity)
                return s
        s = Stain(kind, location, source, severity)
        self.stains.append(s)
        return s

    def remove_stain(self, kind, location=None, source=None):
        before = len(self.stains)
        self.stains = [
            s for s in self.stains
            if not (s.kind == kind
                    and (location is None or s.location == location)
                    and (source is None or s.source == source))
        ]
        if len(self.stains) == before:
            print("could not find stain %s (location=%r, source=%r)"
                  % (kind, location, source))

    def stains_of(self, kind):
        return [s for s in self.stains if s.kind == kind]

    def stains_from(self, source):
        return [s for s in self.stains if s.source == source]

    def stains_at(self, location):
        return [s for s in self.stains if s.location == location]

    def severity_of(self, kind, location=None, source=None):
        matches = [
            s.severity for s in self.stains
            if s.kind == kind
            and (location is None or s.location == location)
            and (source is None or s.source == source)
        ]
        return max(matches) if matches else 0

    def set_bloody(self, location="", source="", severity=100):
        self.add_stain("blood", location, source, severity)

    def set_dirty(self, location="", source="", severity=100):
        self.add_stain("dirt", location, source, severity)

    def set_slimy(self, location="", source="", severity=100):
        self.add_stain("slime", location, source, severity)

    # ----- smell API -----

    def add_smell(self, kind="body_odor", source="", severity=50):
        severity = max(0, min(100, severity))
        if severity == 0:
            return None
        for s in self.smells:
            if s.kind == kind and s.source == source:
                s.severity = max(s.severity, severity)
                return s
        s = Smell(kind, source, severity)
        self.smells.append(s)
        return s

    def remove_smell(self, kind, source=None):
        before = len(self.smells)
        self.smells = [
            s for s in self.smells
            if not (s.kind == kind
                    and (source is None or s.source == source))
        ]
        if len(self.smells) == before:
            print("could not find smell %s (source=%r)" % (kind, source))

    def set_smelly(self, kind="body_odor", source="", severity=100):
        return self.add_smell(kind, source, severity)

    def set_sweaty(self, source="", severity=50):
        self.is_sweaty = True
        self.add_smell("sweat", source, severity)

    def smells_from(self, source):
        return [s for s in self.smells if s.source == source]

    # ----- pockets -----

    def add_pocket(self, name="", capacity=1):
        p = Pocket(name, capacity)
        self.pockets.append(p)
        return p

    def pocket(self, name):
        for p in self.pockets:
            if p.name == name:
                return p
        return None

    def remove_pocket(self, name):
        p = self.pocket(name)
        if p is not None:
            self.pockets.remove(p)
            return True
        return False

    def items_in_pockets(self):
        result = []
        for p in self.pockets:
            result.extend(p.items)
        return result

    def contains(self, item):
        for p in self.pockets:
            for i in p.items:
                if i is item:
                    return True
                if isinstance(i, Clothing) and i.contains(item):
                    return True
        return False

    # ----- repair, cleaning, damage -----

    def clean(self):
        self.stains.clear()
        self.smells.clear()
        self.is_sweaty = False

    def damage(self, amount):
        self.current_durability = max(0, self.current_durability - amount)
        if self.current_durability == 0 and not self.is_ripped:
            self.rip(location="", size=60)

    def repair(self, amount=None, damage=None):
        if damage is not None:
            if damage in self.damages:
                self.damages.remove(damage)
                self.current_durability = min(
                    self.max_durability,
                    self.current_durability + damage.size)
            else:
                print("could not find damage %r" % damage)
            return

        if amount is None:
            self.current_durability = self.max_durability
            self.damages.clear()
            return

        self.current_durability = min(
            self.max_durability, self.current_durability + amount)
        candidates = sorted(
            [d for d in self.damages if d.size <= amount],
            key=lambda d: d.size)
        if candidates:
            self.damages.remove(candidates[0])

    # ----- serialization -----

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "material": self.material,
            "colours": dict(self.colours),
            "wear_modes": [m.to_dict() for m in self.wear_modes],
            "current_mode": (self.current_mode.name
                             if self.current_mode else None),
            "layer": self.layer,
            "max_durability": self.max_durability,
            "current_durability": self.current_durability,
            "damages": [d.to_dict() for d in self.damages],
            "stains": [s.to_dict() for s in self.stains],
            "smells": [s.to_dict() for s in self.smells],
            "is_sweaty": self.is_sweaty,
            "insulation": self.insulation,
            "flattering": self.flattering,
            "pockets": [p.to_dict() for p in self.pockets],
        }

    @classmethod
    def from_dict(cls, data):
        c = cls()
        c.name = data.get("name", "")
        c.description = data.get("description", "")
        c.material = data.get("material", "")
        c.colours = dict(data.get("colours", {}))
        c.wear_modes = [WearMode.from_dict(m)
                        for m in data.get("wear_modes", [])]
        current_name = data.get("current_mode")
        if current_name is not None:
            for m in c.wear_modes:
                if m.name == current_name:
                    c.current_mode = m
                    break
        elif c.wear_modes:
            c.current_mode = c.wear_modes[0]
        layer = data.get("layer", "base")
        if layer not in LAYERS:
            raise ValueError("unknown layer %r" % layer)
        c.layer = layer
        c.max_durability = data.get("max_durability", 0)
        c.current_durability = data.get("current_durability", 0)
        c.damages = [Damage.from_dict(d) for d in data.get("damages", [])]
        c.stains = [Stain.from_dict(s) for s in data.get("stains", [])]
        c.smells = [Smell.from_dict(s) for s in data.get("smells", [])]
        c.is_sweaty = data.get("is_sweaty", False)
        c.insulation = data.get("insulation", 0)
        c.flattering = data.get("flattering", 0)
        c.pockets = [Pocket.from_dict(p)
                     for p in data.get("pockets", [])]
        return c

    # ----- description -----

    def describe(self):
        parts = []
        if self.damages:
            parts.append("; ".join(d.describe() for d in self.damages))
        for s in self.stains:
            parts.append(s.describe())
        if self.is_sweaty:
            parts.append("sweaty")
        for s in self.smells:
            parts.append(s.describe())
        if self.pockets:
            filled = [p for p in self.pockets if p.items]
            if filled:
                parts.append("pockets: " + "; ".join(
                    "%s [%s]" % (p.name or "pocket", p.describe())
                    for p in filled))
        name = self.name or "it"
        if not parts:
            return "%s is clean" % name
        return "%s: %s" % (name, "; ".join(parts))

    def __repr__(self):
        return "Clothing(name=%r, layer=%r)" % (self.name, self.layer)


# ---- wardrobe ----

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
        if mode is not None:
            if not any(m.name == mode for m in garment.wear_modes):
                raise ValueError("no wear mode named %r" % mode)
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