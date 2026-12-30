"""Game logic only. Nothing in this package imports pygame."""

from .body import BODY_PARTS, LAYERS, SLOT_ALIASES, expand_slots
from .clothing import Clothing, WearMode
from .pockets import Pocket
from .records import Damage, Smell, Stain
from .wardrobe import Wardrobe
