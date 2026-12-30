"""Records describing what has happened to a garment: damage, stains, smells."""

DAMAGE_KINDS = {"rip", "hole", "tear", "burn"}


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


def severity_word(table, value):
    for threshold, word in reversed(table):
        if value >= threshold:
            return word
    return table[0][1]


# ---- damage records ----

class Damage(object):
    def __init__(self, kind="rip", location="", size=10):
        self.kind = kind
        self.location = location
        self.size = max(0, min(100, size))

    def describe(self):
        size_word = severity_word(SIZE_WORDS, self.size)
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
        word = severity_word(STAIN_WORDS, self.severity)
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
        word = severity_word(SMELL_WORDS, self.severity)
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
