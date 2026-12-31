"""Debug tools: keys that change a garment's state, and an on-screen overlay."""

import logging
import textwrap

import pygame

from . import config

log = logging.getLogger(__name__)

HELP = [
    "F1 overlay   F5 reload art   M / right-click change mode",
    "Over a garment: B blood  D dirt  W sweat  R rip",
    "                X wear out  C clean  F repair",
    "S save   L load   U undress   G background   Esc quit",
]


def apply_key(key, clothing, slot=""):
    """Run a test action on a garment. Returns a message, or None."""
    actions = {
        pygame.K_b: ("blood", lambda: clothing.set_bloody(slot, severity=60)),
        pygame.K_d: ("dirt", lambda: clothing.set_dirty(slot, severity=60)),
        pygame.K_w: ("sweat", lambda: clothing.set_sweaty(severity=60)),
        pygame.K_r: ("rip", lambda: clothing.rip(slot, 25)),
        pygame.K_x: ("wear and tear", lambda: clothing.damage(20)),
        pygame.K_c: ("cleaned", clothing.clean),
        pygame.K_f: ("repaired", clothing.repair),
    }
    if key not in actions:
        return None
    label, action = actions[key]
    action()
    log.debug("%s on %s: %s", label, clothing.item_id, clothing.describe())
    return "%s: %s" % (clothing.name, label)


def draw_lines(surface, font, lines, x, y):
    for line in lines:
        text = font.render(line, True, config.TEXT)
        pygame.draw.rect(surface, (255, 251, 236),
                         (x, y, text.get_width() + 10, text.get_height() + 4))
        surface.blit(text, (x + 5, y + 2))
        y += text.get_height() + 5


def draw_overlay(surface, font, view, outfit, mouse, hovered, fps):
    under = view.slots_at(mouse)
    for name, rect in view.body.slots.items():
        colour = (220, 40, 40) if name in under else (60, 120, 220)
        pygame.draw.rect(surface, colour, rect.move(view.rect.topleft), 1)
    lines = [
        "fps %.0f  mouse %s  on body %s" % (fps, mouse, view.to_body(mouse)),
        "slots: " + (", ".join(under) or "-"),
        outfit.wardrobe.describe(),
    ]
    for slot in under:
        stack = outfit.wardrobe.covering(slot)
        if stack:
            lines.append("%s: %s" % (slot, " < ".join(g.name for g in stack)))
    if hovered:
        c = hovered.clothing
        lines += [
            "%s  id=%s  layer=%s" % (c.name, c.item_id, c.layer),
            "mode=%s  durability=%d/%d  wearable=%s" % (
                c.current_mode.name, c.current_durability, c.max_durability,
                c.wearable),
            "covers: " + ", ".join(c.is_worn_on_your),
        ]
    wrapped = [part for line in lines for part in textwrap.wrap(line, 56)]
    draw_lines(surface, font, wrapped, 420, 720 - 19 * len(wrapped))
