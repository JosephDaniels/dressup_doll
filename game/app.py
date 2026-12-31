"""The window: input, drag and drop, and the main loop."""

import logging
import os

import pygame

from . import assets, config, debug
from .closet_panel import ClosetPanel
from .doll_view import DollView
from .outfit import Outfit

log = logging.getLogger(__name__)


class DollApp:
    def __init__(self, show_overlay=False):
        pygame.init()
        self.screen = pygame.display.set_mode((config.SCREEN_W, config.SCREEN_H))
        pygame.display.set_caption("Dress-up Doll")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 14)
        self.closet = ClosetPanel(self.font)
        self.overlay = show_overlay
        self.dragging = None
        self.from_doll = False
        self.message, self.message_until = "", 0
        self.outfit = None
        self.backgrounds, self.scene = [], 0
        self.reload()

    def say(self, text, seconds=3):
        self.message = text
        self.message_until = pygame.time.get_ticks() + seconds * 1000
        log.info(text)

    def reload(self):
        """(Re)read all art, keeping what is currently worn."""
        try:
            body = assets.load_body(config.ASSET_DIR)
        except (OSError, ValueError, KeyError, TypeError, pygame.error) as e:
            if self.outfit is None:
                raise SystemExit("Could not load the body: %s" % e)
            self.say("Body not reloaded: %s" % e, 6)
            return
        items, errors = assets.load_closet(config.ASSET_DIR,
                                           body.image.get_size())
        worn = [g.item_id for g in self.outfit.wardrobe.worn] if self.outfit else []
        self.backgrounds = assets.load_backgrounds(
            config.ASSET_DIR, (config.SCREEN_W, config.SCREEN_H))
        self.closet.set_items(items)
        self.view = DollView(body)
        self.outfit = Outfit(items, body.slots)
        self.dragging = None
        by_id = {i.clothing.item_id: i for i in items}
        for item_id in worn:
            if item_id in by_id:
                self.outfit.put_on(by_id[item_id])
        if errors:
            self.say("%d item(s) skipped. %s" % (len(errors), errors[0]), 8)
        else:
            self.say("Loaded %d items. F1 for debug." % len(items))

    def hovered(self, pos):
        return (self.view.item_at(self.outfit, pos)
                or self.closet.item_at(self.outfit.items, pos))

    def start_drag(self, pos):
        if self.closet.click_tab(pos):
            return
        worn = self.view.item_at(self.outfit, pos)
        self.dragging = worn or self.closet.item_at(self.outfit.items, pos)
        self.from_doll = worn is not None

    def finish_drag(self, pos):
        item, self.dragging = self.dragging, None
        over_doll = self.view.rect.collidepoint(pos)
        if self.from_doll:
            if not over_doll:
                self.say(self.outfit.take_off(item)[1])
        elif over_doll:
            mode = self.outfit.mode_for_drop(item, self.view.to_body(pos))
            self.say(self.outfit.put_on(item, mode)[1])

    def key_down(self, key, pos):
        item = self.hovered(pos)
        if key == pygame.K_F1:
            self.overlay = not self.overlay
        elif key == pygame.K_g:
            self.next_background()
        elif key == pygame.K_F5:
            self.reload()
        elif key == pygame.K_u:
            self.outfit.wardrobe.worn.clear()
            self.say("Undressed.")
        elif key == pygame.K_s:
            self.save()
        elif key == pygame.K_l:
            self.load()
        elif item and key == pygame.K_m:
            self.say(self.outfit.cycle_mode(item)[1])
        elif item:
            under = [s for s in self.view.slots_at(pos)
                     if s in item.clothing.is_worn_on_your]
            message = debug.apply_key(key, item.clothing,
                                      under[0] if under else "")
            if message:
                self.say(message)

    def next_background(self):
        if not self.backgrounds:
            self.say("No pictures in assets/backgrounds.")
            return
        self.scene = (self.scene + 1) % len(self.backgrounds)
        self.say("Background: %s" % self.backgrounds[self.scene][0])

    def scene_button(self):
        return pygame.Rect(420, 112, 210, 26)

    def save(self):
        try:
            self.outfit.save(config.SAVE_PATH)
            self.say("Saved to %s" % os.path.basename(config.SAVE_PATH))
        except OSError as e:
            self.say("Could not save: %s" % e, 6)

    def load(self):
        try:
            self.outfit.load(config.SAVE_PATH)
            self.dragging = None
            self.say("Loaded outfit.")
        except (OSError, ValueError, KeyError, TypeError) as e:
            self.say("Could not load: %s" % e, 6)

    def handle_event(self, event):
        """Returns False when the game should close."""
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            self.key_down(event.key, pygame.mouse.get_pos())
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.scene_button().collidepoint(event.pos):
                self.next_background()
            elif event.button == 1:
                self.start_drag(event.pos)
            elif event.button == 3:
                item = self.hovered(event.pos)
                if item:
                    self.say(self.outfit.cycle_mode(item)[1])
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.dragging:
                self.finish_drag(event.pos)
        elif event.type == pygame.MOUSEWHEEL:
            self.closet.scroll(event.y, self.outfit.items)
        return True

    def draw(self, mouse):
        self.screen.fill(config.BG)
        if self.backgrounds:
            name, image = self.backgrounds[self.scene % len(self.backgrounds)]
            self.screen.blit(image, (0, 0))
        lifted = self.dragging if self.from_doll else None
        self.view.draw(self.screen, self.outfit, skip=lifted)
        self.closet.draw(self.screen, self.outfit, mouse)
        debug.draw_lines(self.screen, self.font, debug.HELP, 420, 20)
        if self.backgrounds:
            button = self.scene_button()
            pygame.draw.rect(self.screen, config.HIGHLIGHT, button,
                             border_radius=6)
            label = self.font.render("Background: %s  >" % name, True,
                                     config.TEXT)
            self.screen.blit(label, label.get_rect(center=button.center))
        hovered = None if self.dragging else self.hovered(mouse)
        if self.overlay:
            debug.draw_overlay(self.screen, self.font, self.view, self.outfit,
                               mouse, hovered, self.clock.get_fps())
        if hovered:
            text = hovered.clothing.describe()
            lines = [text[n:n + 48] for n in range(0, len(text), 48)]
            debug.draw_lines(self.screen, self.font, lines, 420, 150)
        if self.dragging:
            image = self.view.dressed_image(self.dragging)
            area = image.get_bounding_rect()
            if area.w and area.h:
                self.screen.blit(image, area.move(mouse[0] - area.centerx,
                                                  mouse[1] - area.centery), area)
        if pygame.time.get_ticks() < self.message_until:
            debug.draw_lines(self.screen, self.font, [self.message], 20, 730)

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
                    break
            self.draw(pygame.mouse.get_pos())
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()
