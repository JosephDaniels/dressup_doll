"""The scrolling list of clothes on the right."""

import pygame

from . import config


class ClosetPanel:
    def __init__(self, font):
        self.font = font
        self.rect = pygame.Rect(config.CLOSET_RECT)
        self.list_rect = pygame.Rect(self.rect.x, self.rect.y + 36,
                                     self.rect.w, self.rect.h - 44)
        self.scroll_y = 0
        self._icons = {}

    def scroll(self, steps, count):
        limit = max(0, count * config.ITEM_H - self.list_rect.h)
        self.scroll_y = max(0, min(limit, self.scroll_y - steps * config.ITEM_H))

    def row(self, index):
        return pygame.Rect(self.rect.x + 10,
                           self.list_rect.y + index * config.ITEM_H - self.scroll_y,
                           self.rect.w - 20, config.ITEM_H - 6)

    def item_at(self, items, pos):
        if not self.list_rect.collidepoint(pos):
            return None
        return next((item for n, item in enumerate(items)
                     if self.row(n).collidepoint(pos)), None)

    def icon(self, image, box=34):
        """A thumbnail cropped to the visible part of the art."""
        if image not in self._icons:
            area = image.get_bounding_rect()
            if not area.w or not area.h:
                area = image.get_rect()
            scale = box / max(area.w, area.h)
            self._icons[image] = pygame.transform.smoothscale(
                image.subsurface(area),
                (max(1, int(area.w * scale)), max(1, int(area.h * scale))))
        return self._icons[image]

    def draw(self, surface, outfit, mouse):
        pygame.draw.rect(surface, config.PANEL_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, config.PANEL_BORDER, self.rect, 2,
                         border_radius=10)
        surface.blit(self.font.render("Closet", True, config.TEXT),
                     (self.rect.x + 14, self.rect.y + 10))
        surface.set_clip(self.list_rect)
        hovered = self.item_at(outfit.items, mouse)
        for n, item in enumerate(outfit.items):
            r = self.row(n)
            colour = (config.CARD_WORN if outfit.is_worn(item)
                      else config.HIGHLIGHT if item is hovered else config.CARD)
            pygame.draw.rect(surface, colour, r, border_radius=6)
            pygame.draw.rect(surface, config.PANEL_BORDER, r, 1, border_radius=6)
            icon = self.icon(item.image)
            surface.blit(icon, icon.get_rect(center=(r.x + 24, r.centery)))
            text = "%s  [%s]" % (item.clothing.name, item.clothing.layer)
            surface.blit(self.font.render(text, True, config.TEXT),
                         (r.x + 48, r.y + 11))
        surface.set_clip(None)
