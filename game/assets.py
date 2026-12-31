"""Loads the body and clothing art. A broken item is skipped, not fatal."""

import json
import logging
import os

import pygame

from model import BODY_PARTS, Clothing

log = logging.getLogger(__name__)


class Body:
    def __init__(self, image, slots):
        self.image = image
        self.slots = slots          # {slot name: pygame.Rect}


class Item:
    """A Clothing object plus the pictures used to draw it."""

    def __init__(self, clothing, images, draw_order, back_images=None,
                 category="other"):
        self.back_images = back_images or {}  # drawn behind the body
        self.category = category              # closet tab
        self.clothing = clothing
        self.images = images        # {wear mode name: Surface}
        self.draw_order = draw_order

    @property
    def image(self):
        return self.images[self.clothing.current_mode.name]

    @property
    def back_image(self):
        return self.back_images.get(self.clothing.current_mode.name)


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _read_image(path, size=None):
    image = pygame.image.load(path).convert_alpha()
    if size and image.get_size() != size:
        raise ValueError("%s is %dx%d but the body is %dx%d" % (
            os.path.basename(path), *image.get_size(), *size))
    return image


def load_body(asset_dir):
    folder = os.path.join(asset_dir, "body")
    data = _read_json(os.path.join(folder, "body.json"))
    unknown = set(data["slots"]) - set(BODY_PARTS)
    if unknown:
        raise ValueError("unknown body parts in body.json: %s" % sorted(unknown))
    slots = {name: pygame.Rect(r) for name, r in data["slots"].items()}
    return Body(_read_image(os.path.join(folder, "body.png")), slots)


def load_item(path, item_id, size):
    data = _read_json(path)
    c = Clothing()
    c.item_id = item_id
    c.name = data.get("name", item_id)
    c.description = data.get("description", "")
    c.material = data.get("material", "")
    c.set_colour(data.get("colour", ""))
    c.set_layer(data.get("layer", "base"))
    c.max_durability = c.current_durability = data.get("durability", 100)
    if not data.get("modes"):
        raise ValueError("needs at least one entry in 'modes'")
    images, backs = {}, {}
    for mode in data["modes"]:
        c.add_wear_mode(mode["name"], mode["slots"])
        images[mode["name"]] = _read_image(
            os.path.join(os.path.dirname(path), mode["image"]), size)
        if mode.get("back_image"):
            backs[mode["name"]] = _read_image(
                os.path.join(os.path.dirname(path), mode["back_image"]), size)
    return Item(c, images, data.get("draw_order", 0), backs,
                data.get("category", "other"))


def load_backgrounds(asset_dir, size):
    """[(name, surface)] for every picture in assets/backgrounds."""
    folder = os.path.join(asset_dir, "backgrounds")
    found = []
    if not os.path.isdir(folder):
        return found
    for filename in sorted(os.listdir(folder)):
        if not filename.lower().endswith((".png", ".jpg", ".jpeg")):
            continue
        try:
            image = pygame.image.load(os.path.join(folder, filename)).convert()
        except (OSError, pygame.error) as e:
            log.error("skipped background %s: %s", filename, e)
            continue
        name = os.path.splitext(filename)[0].lstrip("0123456789_ ")
        found.append((name.replace("_", " "),
                      pygame.transform.smoothscale(image, size)))
    return found


def load_closet(asset_dir, size):
    """Return (items, errors)."""
    folder = os.path.join(asset_dir, "clothing")
    items, errors = [], []
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".json"):
            continue
        try:
            items.append(load_item(os.path.join(folder, filename),
                                   filename[:-5], size))
        except (OSError, ValueError, KeyError, TypeError, pygame.error) as e:
            log.error("skipped %s: %s", filename, e)
            errors.append("%s: %s" % (filename, e))
    return items, errors
