"""Draws the doll and works out what is under the mouse."""

import zlib

import pygame

from . import config


class DollView:
    def __init__(self, body):
        self.body = body
        self.rect = body.image.get_rect(topleft=config.DOLL_POS)

    def to_body(self, screen_pos):
        return (screen_pos[0] - self.rect.x, screen_pos[1] - self.rect.y)

    def slots_at(self, screen_pos):
        p = self.to_body(screen_pos)
        return [n for n, r in self.body.slots.items() if r.collidepoint(p)]

    def item_at(self, outfit, screen_pos):
        """Topmost worn item with a visible pixel under the mouse."""
        if not self.rect.collidepoint(screen_pos):
            return None
        x, y = self.to_body(screen_pos)
        # look a few pixels around, so nets and thin straps can be grabbed
        near = [(x + dx, y + dy) for dx in (0, -4, 4) for dy in (0, -4, 4)]
        bounds = self.body.image.get_rect()
        for item in reversed(outfit.worn_items()):
            if any(bounds.collidepoint(p) and item.image.get_at(p).a > 40
                   for p in near):
                return item
        return None

    def draw(self, surface, outfit, skip=None):
        for item in outfit.worn_items():
            if item is not skip and item.back_image:
                surface.blit(item.back_image, self.rect)
        surface.blit(self.body.image, self.rect)
        for item in outfit.worn_items():
            if item is not skip:
                surface.blit(self.dressed_image(item), self.rect)

    def dressed_image(self, item):
        """The item's art with its stains and damage painted on."""
        c = item.clothing
        if not (c.stains or c.damages):
            return item.image
        marks = pygame.Surface(item.image.get_size(), pygame.SRCALPHA)
        covered = [self.body.slots[s] for s in c.is_worn_on_your
                   if s in self.body.slots]
        if not covered:
            return item.image
        for stain in c.stains:
            colour = config.STAIN_RGB.get(stain.kind, (150, 130, 110))
            alpha = 60 + stain.severity * 180 // 100
            for x, y in self._spots(covered, stain.location, stain.kind, 4):
                pygame.draw.circle(marks, (*colour, alpha), (x, y),
                                   5 + stain.severity // 10)
        for damage in c.damages:
            size = 4 + damage.size // 6
            key = damage.kind + str(damage.size)
            for x, y in self._spots(covered, damage.location, key, 2):
                pygame.draw.line(marks, (40, 25, 20, 255),
                                 (x - size, y - size // 2),
                                 (x + size, y + size // 2), 3)
        # only keep marks where the garment actually has pixels
        mask = pygame.mask.from_surface(item.image)
        marks.blit(mask.to_surface(setcolor=(255, 255, 255, 255),
                                   unsetcolor=(0, 0, 0, 0)),
                   (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        result = item.image.copy()
        result.blit(marks, (0, 0))
        return result

    def _spots(self, covered, location, seed, count):
        """Points that stay put between frames. If `location` names a covered
        body part the marks go there, otherwise they are spread around."""
        rects = ([self.body.slots[location]]
                 if location in self.body.slots else covered)
        for n in range(count):
            h = zlib.crc32(("%s%s%d" % (seed, location, n)).encode())
            r = rects[h % len(rects)]
            yield (r.x + (h >> 8) % r.w, r.y + (h >> 16) % r.h)
