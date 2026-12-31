"""The closet: category tabs and a scrolling list."""

import pygame

from . import config

TAB_H = 24
TABS_PER_ROW = 4


class ClosetPanel:
    def __init__(self, font):
        self.font = font
        self.rect = pygame.Rect(config.CLOSET_RECT)
        self.tab = "all"
        self.categories = ["all"]
        self.scroll_y = 0
        self._icons = {}
        self._layout()

    def _layout(self):
        rows = (len(self.categories) + TABS_PER_ROW - 1) // TABS_PER_ROW
        top = self.rect.y + 34 + rows * TAB_H + 4
        self.list_rect = pygame.Rect(self.rect.x, top, self.rect.w,
                                     self.rect.bottom - top - 8)

    def set_items(self, items):
        order = config.CATEGORY_ORDER
        found = sorted({i.category for i in items},
                       key=lambda c: (order.index(c) if c in order
                                      else len(order), c))
        self.categories = ["all"] + found
        if self.tab not in self.categories:
            self.tab = "all"
        self.scroll_y = 0
        self._icons = {}
        self._layout()

    def tab_rect(self, index):
        width = (self.rect.w - 16) // TABS_PER_ROW
        return pygame.Rect(
            self.rect.x + 8 + (index % TABS_PER_ROW) * width,
            self.rect.y + 34 + (index // TABS_PER_ROW) * TAB_H,
            width - 3, TAB_H - 3)

    def click_tab(self, pos):
        for n, name in enumerate(self.categories):
            if self.tab_rect(n).collidepoint(pos):
                self.tab, self.scroll_y = name, 0
                return True
        return False

    def visible(self, items):
        return [i for i in items if self.tab in ("all", i.category)]

    def scroll(self, steps, items):
        limit = max(0, len(self.visible(items)) * config.ITEM_H
                    - self.list_rect.h)
        self.scroll_y = max(0, min(limit, self.scroll_y - steps * config.ITEM_H))

    def row(self, index):
        return pygame.Rect(self.rect.x + 10,
                           self.list_rect.y + index * config.ITEM_H - self.scroll_y,
                           self.rect.w - 20, config.ITEM_H - 6)

    def item_at(self, items, pos):
        if not self.list_rect.collidepoint(pos):
            return None
        return next((item for n, item in enumerate(self.visible(items))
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

    def _card(self, surface, rect, colour):
        pygame.draw.rect(surface, colour, rect, border_radius=6)
        pygame.draw.rect(surface, config.PANEL_BORDER, rect, 1, border_radius=6)

    def draw(self, surface, outfit, mouse):
        pygame.draw.rect(surface, config.PANEL_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, config.PANEL_BORDER, self.rect, 2,
                         border_radius=10)
        surface.blit(self.font.render("Closet", True, config.TEXT),
                     (self.rect.x + 14, self.rect.y + 10))
        for n, name in enumerate(self.categories):
            r = self.tab_rect(n)
            self._card(surface, r, config.HIGHLIGHT if name == self.tab
                       else config.CARD)
            text = self.font.render(name, True, config.TEXT)
            surface.blit(text, text.get_rect(center=r.center))
        surface.set_clip(self.list_rect)
        hovered = self.item_at(outfit.items, mouse)
        for n, item in enumerate(self.visible(outfit.items)):
            r = self.row(n)
            self._card(surface, r, config.CARD_WORN if outfit.is_worn(item)
                       else config.HIGHLIGHT if item is hovered else config.CARD)
            icon = self.icon(item.image)
            surface.blit(icon, icon.get_rect(center=(r.x + 24, r.centery)))
            text = "%s  [%s]" % (item.clothing.name, item.clothing.layer)
            surface.blit(self.font.render(text, True, config.TEXT),
                         (r.x + 48, r.y + 11))
        surface.set_clip(None)
