"""Body part names, layers and slot shortcuts."""

BODY_PARTS = [
    # head
    "hair", "top_of_head", "face", "ears", "neck",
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

LAYERS = ["underwear", "base", "mid", "hair", "outer", "accessory"]


SLOT_ALIASES = {
    "arms":      ["left_arm", "right_arm",
                  "left_forearm", "right_forearm"],
    "legs":      ["left_leg", "right_leg",
                  "left_thigh", "right_thigh",
                  "left_ankle", "right_ankle",
                  "left_knee", "right_knee"],
    "hands":     ["left_hand", "right_hand"],
    "feet":      ["left_foot", "right_foot"],
    "ankles":    ["left_ankle", "right_ankle"],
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


def expand_slots(slots):
    expanded = []
    for slot in slots:
        if slot in SLOT_ALIASES:
            expanded.extend(SLOT_ALIASES[slot])
        elif slot in BODY_PARTS:
            expanded.append(slot)
        else:
            raise ValueError("unknown body part %r" % slot)
    return list(dict.fromkeys(expanded))  # no duplicates, order kept
