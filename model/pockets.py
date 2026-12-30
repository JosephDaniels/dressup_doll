"""Pockets, and saving/loading whatever is inside them."""

import logging

log = logging.getLogger(__name__)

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
    from .clothing import Clothing  # imported here to avoid a cycle
    if isinstance(item, Clothing):
        return {"_type": "Clothing", "data": item.to_dict()}
    if isinstance(item, Pocket):
        return {"_type": "Pocket", "data": item.to_dict()}
    return {"_type": "Unknown", "name": getattr(item, "name", str(item))}


def _item_from_dict(data):
    from .clothing import Clothing
    kind = data.get("_type")
    if kind == "Clothing":
        return Clothing.from_dict(data["data"])
    if kind == "Pocket":
        return Pocket.from_dict(data["data"])
    log.warning("dropping unsaved item %r", data.get("name"))
    return None
