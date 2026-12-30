### dressup_doll/doll.py
### A drag-and-drop dress-up doll using the Clothing/Wardrobe model.

import sys
import math
import pygame
import pygame.gfxdraw

from clothing import Clothing, Wardrobe, LAYERS

# ---- layout ----

SCREEN_W, SCREEN_H = 1100, 760
CLOSET_RECT = pygame.Rect(790, 20, 290, 720)
DOLL_CENTER = (330, 360)
BODY_SCALE = 1.0

# ---- colors ----

BG = (247, 242, 233)
PANEL_BG = (233, 227, 216)
PANEL_BORDER = (150, 138, 122)
TEXT = (45, 40, 35)
TEXT_DIM = (130, 120, 108)
HIGHLIGHT = (255, 224, 140)
SKIN = (240, 208, 180)
SKIN_SHADE = (216, 182, 152)
SKIN_DEEP = (196, 162, 132)
SKIN_LINE = (176, 140, 112)
OUTLINE = (86, 68, 54)
HAIR = (92, 58, 38)
HAIR_DARK = (64, 40, 26)
LIP = (208, 104, 116)
BLUSH = (244, 180, 180)
EYE_WHITE = (252, 252, 252)
IRIS = (72, 104, 68)
PUPIL = (36, 28, 24)

FALLBACK_COLOURS = {
    "red": (196, 72, 72),
    "blue": (72, 104, 196),
    "green": (84, 156, 96),
    "white": (242, 240, 236),
    "black": (52, 50, 50),
    "grey": (156, 152, 146),
    "yellow": (226, 204, 92),
    "brown": (142, 104, 68),
    "pink": (226, 152, 180),
    "purple": (142, 88, 176),
    "dark red": (150, 28, 28),
    "stained": (150, 130, 110),
}


def colour_rgb(name):
    if not name:
        return (176, 166, 152)
    lname = name.lower()
    for key in sorted(FALLBACK_COLOURS, key=len, reverse=True):
        if key in lname:
            return FALLBACK_COLOURS[key]
    return (176, 166, 152)


def shade(rgb, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in rgb)


# ---- anti-aliased drawing helpers ----

def aa_polygon(surface, color, points):
    pts = [(int(x), int(y)) for x, y in points]
    pygame.gfxdraw.filled_polygon(surface, pts, color)
    pygame.gfxdraw.aapolygon(surface, pts, color)


def aa_circle(surface, color, center, radius):
    cx, cy = int(center[0]), int(center[1])
    r = max(1, int(radius))
    pygame.gfxdraw.filled_circle(surface, cx, cy, r, color)
    pygame.gfxdraw.aacircle(surface, cx, cy, r, color)


def aa_ellipse(surface, color, rect):
    r = pygame.Rect(int(rect.x), int(rect.y),
                    int(rect.w), int(rect.h))
    pygame.gfxdraw.filled_ellipse(surface, r.centerx, r.centery,
                                  r.w // 2, r.h // 2, color)
    pygame.gfxdraw.aaellipse(surface, r.centerx, r.centery,
                             r.w // 2, r.h // 2, color)


def aa_ellipse_outline(surface, color, rect, thickness=2):
    r = pygame.Rect(int(rect.x), int(rect.y),
                    int(rect.w), int(rect.h))
    for i in range(thickness):
        pygame.gfxdraw.aaellipse(surface, r.centerx, r.centery,
                                 max(1, r.w // 2 - i),
                                 max(1, r.h // 2 - i), color)


# ---- body geometry ----

def body_points(cx, cy, s=1.0):
    def p(x, y):
        return (cx + x * s, cy + y * s)
    return {
        "head_top":    p(0, -236),
        "head_center": p(0, -194),
        "head_bot":    p(0, -150),
        "head_w":      68 * s,
        "head_h":      86 * s,
        "ear_l":       p(-38, -192),
        "ear_r":       p(38, -192),
        "eye_l":       p(-15, -200),
        "eye_r":       p(15, -200),
        "nose":        p(0, -184),
        "mouth":       p(0, -166),
        "neck_top":    p(0, -152),
        "neck_bot":    p(0, -124),
        "sh_l":        p(-56, -118),
        "sh_r":        p(56, -118),
        "chest_l":     p(-54, -118),
        "chest_r":     p(54, -118),
        "waist_l":     p(-44, -10),
        "waist_r":     p(44, -10),
        "hip_l":       p(-52, 28),
        "hip_r":       p(52, 28),
        "crotch":      p(0, 46),
        "elbow_l":     p(-86, -28),
        "elbow_r":     p(86, -28),
        "wrist_l":     p(-94, 56),
        "wrist_r":     p(94, 56),
        "hand_l":      p(-98, 84),
        "hand_r":      p(98, 84),
        "knee_l":      p(-32, 168),
        "knee_r":      p(32, 168),
        "ankle_l":     p(-30, 288),
        "ankle_r":     p(30, 288),
        "foot_l":      p(-34, 308),
        "foot_r":      p(34, 308),
    }


def body_rects(cx, cy, s=1.0):
    def r(x, y, w, h):
        return pygame.Rect(cx + x * s, cy + y * s, w * s, h * s)
    return {
        "top_of_head":    r(-34, -236, 68, 44),
        "face":           r(-30, -200, 60, 54),
        "ears":           r(-42, -200, 84, 18),
        "neck":           r(-14, -154, 28, 32),
        "torso":          r(-56, -118, 112, 108),
        "belly":          r(-46, -18, 92, 54),
        "back":           r(-50, -118, 100, 150),
        "left_shoulder":  r(-74, -124, 26, 26),
        "right_shoulder": r(48, -124, 26, 26),
        "left_arm":       r(-90, -116, 22, 84),
        "right_arm":      r(68, -116, 22, 84),
        "left_forearm":   r(-96, -32, 22, 86),
        "right_forearm":  r(74, -32, 22, 86),
        "left_wrist":     r(-96, 46, 22, 18),
        "right_wrist":    r(74, 46, 22, 18),
        "left_hand":      r(-102, 64, 30, 34),
        "right_hand":     r(72, 64, 30, 34),
        "hips":           r(-52, 2, 104, 44),
        "groin":          r(-22, 26, 44, 36),
        "left_thigh":     r(-54, 28, 48, 76),
        "right_thigh":    r(6, 28, 48, 76),
        "left_knee":      r(-50, 104, 40, 28),
        "right_knee":     r(10, 104, 40, 28),
        "left_leg":       r(-50, 104, 42, 98),
        "right_leg":      r(8, 104, 42, 98),
        "left_ankle":     r(-46, 202, 34, 20),
        "right_ankle":    r(12, 202, 34, 20),
        "left_foot":      r(-54, 222, 48, 32),
        "right_foot":     r(6, 222, 48, 32),
    }


SLEEVE_SLOTS = {"left_shoulder", "right_shoulder",
                "left_arm", "right_arm",
                "left_forearm", "right_forearm",
                "left_wrist", "right_wrist"}
LEG_SLOTS = {"left_thigh", "right_thigh",
             "left_knee", "right_knee",
             "left_leg", "right_leg",
             "left_ankle", "right_ankle",
             "left_foot", "right_foot"}
TORSO_SLOTS = {"torso", "belly", "back"}
HEAD_SLOTS = {"top_of_head", "face", "ears"}


# ---- the doll as a continuous silhouette ----
# We build the body as a list of polygons + ellipses (filled, no outline),
# then draw them all in the same skin colour. Overlaps vanish; only the
# outer boundary is visible. A subtle outline is drawn by shrinking the
# silhouette mask — actually, simpler: we draw a slightly larger outline
# silhouette first, then the skin silhouette on top.

def _body_pieces(cx, cy, s=1.0):
    """Return a list of (kind, data) pieces that together form the body.
    kind is "poly" (list of points) or "ellipse" (Rect)."""
    p = body_points(cx, cy, s)
    pieces = []

    # head
    head = pygame.Rect(0, 0, int(p["head_w"]), int(p["head_h"]))
    head.center = p["head_center"]
    pieces.append(("ellipse", head))

    # ears (small ellipses at side of head)
    for key in ("ear_l", "ear_r"):
        ex, ey = p[key]
        ear = pygame.Rect(0, 0, 12 * s, 22 * s)
        ear.center = (ex, ey)
        pieces.append(("ellipse", ear))

    # neck
    neck = pygame.Rect(0, 0, 26 * s, 34 * s)
    neck.center = ((p["neck_top"][0] + p["neck_bot"][0]) / 2,
                   (p["neck_top"][1] + p["neck_bot"][1]) / 2)
    pieces.append(("ellipse", neck))

    # torso + hips as one polygon (shoulders → waist → hips → crotch → up)
    torso = [
        p["sh_l"], p["sh_r"],
        p["waist_r"], p["hip_r"],
        p["crotch"],
        p["hip_l"], p["waist_l"],
    ]
    pieces.append(("poly", torso))

    # upper arms + forearms as tapered quads
    def limb(a, b, c, wtop, wmid, wbot):
        # upper
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        upper = [
            (a[0] + nx * wtop / 2, a[1] + ny * wtop / 2),
            (b[0] + nx * wmid / 2, b[1] + ny * wmid / 2),
            (b[0] - nx * wmid / 2, b[1] - ny * wmid / 2),
            (a[0] - nx * wtop / 2, a[1] - ny * wtop / 2),
        ]
        # lower
        dx2, dy2 = c[0] - b[0], c[1] - b[1]
        L2 = math.hypot(dx2, dy2) or 1
        nx2, ny2 = -dy2 / L2, dx2 / L2
        lower = [
            (b[0] + nx2 * wmid / 2, b[1] + ny2 * wmid / 2),
            (c[0] + nx2 * wbot / 2, c[1] + ny2 * wbot / 2),
            (c[0] - nx2 * wbot / 2, c[1] - ny2 * wbot / 2),
            (b[0] - nx2 * wmid / 2, b[1] - ny2 * wmid / 2),
        ]
        return [("poly", upper), ("poly", lower)]

    # arms
    pieces += limb(p["sh_l"], p["elbow_l"], p["wrist_l"], 24, 20, 15)
    pieces += limb(p["sh_r"], p["elbow_r"], p["wrist_r"], 24, 20, 15)

    # hands (small ellipses)
    for key in ("hand_l", "hand_r"):
        hx, hy = p[key]
        hand = pygame.Rect(0, 0, 24 * s, 28 * s)
        hand.center = (hx, hy)
        pieces.append(("ellipse", hand))

    # legs
    pieces += limb(p["hip_l"], p["knee_l"], p["ankle_l"], 46, 32, 24)
    pieces += limb(p["hip_r"], p["knee_r"], p["ankle_r"], 46, 32, 24)

    # feet
    for key in ("foot_l", "foot_r"):
        fx, fy = p[key]
        foot = pygame.Rect(0, 0, 42 * s, 20 * s)
        foot.center = (fx, fy)
        pieces.append(("ellipse", foot))

    return pieces


def _draw_silhouette(surface, pieces, color, outline_color=None,
                     outline_width=0):
    """Draw all pieces in one flat color, optionally with an outline.
    The outline is drawn by drawing the silhouette in outline_color offset
    outward on all sides first (a cheap dilation), then the fill on top."""
    if outline_color is not None and outline_width > 0:
        for kind, data in pieces:
            if kind == "poly":
                # draw a thicker poly by drawing slightly expanded points
                cx = sum(x for x, _ in data) / len(data)
                cy = sum(y for _, y in data) / len(data)
                expanded = []
                for x, y in data:
                    dx, dy = x - cx, y - cy
                    d = math.hypot(dx, dy) or 1
                    expanded.append((x + dx / d * outline_width,
                                     y + dy / d * outline_width))
                aa_polygon(surface, outline_color, expanded)
            elif kind == "ellipse":
                r = pygame.Rect(int(data.x - outline_width),
                                int(data.y - outline_width),
                                int(data.w + 2 * outline_width),
                                int(data.h + 2 * outline_width))
                aa_ellipse(surface, outline_color, r)
    for kind, data in pieces:
        if kind == "poly":
            aa_polygon(surface, color, data)
        elif kind == "ellipse":
            aa_ellipse(surface, color, data)


# ---- sample closet ----

def make_sample_closet():
    closet = []

    u = Clothing()
    u.name = "briefs"; u.set_colour("pink"); u.set_layer("underwear")
    u.max_durability = 50; u.current_durability = 50
    u.add_wear_mode("default", ["hips", "groin"])
    closet.append(u)

    s = Clothing()
    s.name = "white shirt"; s.set_colour("white"); s.set_layer("base")
    s.max_durability = 80; s.current_durability = 80
    s.add_wear_mode("default", ["torso", "shoulders", "arms"])
    closet.append(s)

    s2 = Clothing()
    s2.name = "red shirt"; s2.set_colour("red"); s2.set_layer("base")
    s2.max_durability = 80; s2.current_durability = 80
    s2.add_wear_mode("default", ["torso", "shoulders", "arms"])
    closet.append(s2)

    sw = Clothing()
    sw.name = "blue sweater"; sw.set_colour("blue"); sw.set_layer("mid")
    sw.max_durability = 90; sw.current_durability = 90
    sw.add_wear_mode("default", ["torso", "shoulders", "arms"])
    closet.append(sw)

    h = Clothing()
    h.name = "grey hoodie"; h.set_colour("grey"); h.set_layer("outer")
    h.max_durability = 100; h.current_durability = 100
    h.add_wear_mode("hood_down", ["torso", "shoulders", "arms"])
    h.add_wear_mode("hood_up",
                    ["torso", "shoulders", "arms", "top_of_head"])
    h.set_bloody(location="left_arm", source="Bob", severity=40)
    closet.append(h)

    sock_l = Clothing()
    sock_l.name = "left sock"; sock_l.set_colour("white")
    sock_l.set_layer("base")
    sock_l.max_durability = 40; sock_l.current_durability = 40
    sock_l.add_wear_mode("left", ["left_foot"])
    sock_l.add_wear_mode("right", ["right_foot"])
    closet.append(sock_l)

    p = Clothing()
    p.name = "blue pants"; p.set_colour("blue"); p.set_layer("base")
    p.max_durability = 90; p.current_durability = 90
    p.add_wear_mode("default",
                    ["hips", "left_thigh", "right_thigh",
                     "left_leg", "right_leg", "left_ankle", "right_ankle"])
    closet.append(p)

    hat = Clothing()
    hat.name = "red hat"; hat.set_colour("red"); hat.set_layer("accessory")
    hat.max_durability = 40; hat.current_durability = 40
    hat.add_wear_mode("default", ["top_of_head"])
    closet.append(hat)

    return closet


# ---- drag state ----

class DragState:
    def __init__(self):
        self.garment = None
        self.from_closet = True
        self.offset = (0, 0)


# ---- app ----

class DollApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Dress-up Doll")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 16)
        self.small_font = pygame.font.SysFont("arial", 13)

        self.wardrobe = Wardrobe()
        self.closet = make_sample_closet()
        self.drag = DragState()
        self.message = ""
        self.message_timer = 0

        self.closet_scroll = 0
        self.item_h = 36

        # cached body silhouette surface — rebuilt only when scale changes
        self._body_surface = None
        self._body_surface_key = None

    # ---- helpers ----

    def set_message(self, text, seconds=2.5):
        self.message = text
        self.message_timer = int(seconds * 60)

    def _rects(self):
        return body_rects(*DOLL_CENTER, BODY_SCALE)

    def _points(self):
        return body_points(*DOLL_CENTER, BODY_SCALE)

    def layer_index(self, garment):
        return LAYERS.index(garment.layer) if garment.layer in LAYERS else 0

    def garment_slot_rects(self, garment):
        rects = self._rects()
        return [rects[s] for s in garment.is_worn_on_your if s in rects]

    def garment_hit(self, garment, pos):
        return any(r.collidepoint(pos)
                   for r in self.garment_slot_rects(garment))

    def closet_item_rect(self, index):
        x = CLOSET_RECT.x + 10
        y = CLOSET_RECT.y + 42 + index * self.item_h - self.closet_scroll
        return pygame.Rect(x, y, CLOSET_RECT.w - 20, self.item_h - 6)

    # ---- input ----

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for g in sorted(self.wardrobe.worn,
                            key=self.layer_index, reverse=True):
                if self.garment_hit(g, (mx, my)):
                    self.drag.garment = g
                    self.drag.from_closet = False
                    self.drag.offset = (mx, my)
                    return True
            for i, g in enumerate(self.closet):
                if self.closet_item_rect(i).collidepoint(mx, my):
                    self.drag.garment = g
                    self.drag.from_closet = True
                    self.drag.offset = (mx, my)
                    return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.drag.garment is not None:
                self.finish_drag(event.pos)
                self.drag.garment = None
                return True

        if event.type == pygame.MOUSEWHEEL:
            self.closet_scroll = max(
                0, self.closet_scroll - event.y * self.item_h)
            return True

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return False

        return True

    def finish_drag(self, pos):
        g = self.drag.garment
        over_doll = self.doll_hitbox().collidepoint(pos)

        if self.drag.from_closet:
            if over_doll:
                if self.wardrobe.wear(g):
                    self.set_message("Put on %s." % (g.name or "garment"))
                else:
                    conflicts = self.wardrobe.conflicts_for(g)
                    if conflicts:
                        slot, layer, existing = conflicts[0]
                        self.set_message(
                            "Can't wear %s: %s is already on %s (%s)."
                            % (g.name or "that",
                               existing.name or "something",
                               slot, layer), 3.0)
                    else:
                        self.set_message("Can't wear that.", 3.0)
        else:
            if not over_doll:
                self.wardrobe.take_off(g)
                self.set_message("Took off %s." % (g.name or "garment"))

    def doll_hitbox(self):
        r = self._rects()
        xs = [r[k].left for k in r]
        ys = [r[k].top for k in r]
        xe = [r[k].right for k in r]
        ye = [r[k].bottom for k in r]
        return pygame.Rect(min(xs) - 30, min(ys) - 30,
                           max(xe) - min(xs) + 60,
                           max(ye) - min(ys) + 60)

    # ---- rendering ----

    def draw(self):
        self.screen.fill(BG)
        pygame.draw.ellipse(self.screen, (226, 216, 200),
                            pygame.Rect(DOLL_CENTER[0] - 140,
                                        DOLL_CENTER[1] + 330,
                                        280, 34))
        self.draw_hair_back()
        self.draw_body()
        self.draw_hair_front()
        self.draw_face()
        self.draw_worn_garments()
        self.draw_closet()
        self.draw_dragged()
        self.draw_message()
        self.draw_hover_info()

    # -- body --

    def draw_hair_back(self):
        """Hair that sits behind the head/shoulders."""
        p = self._points()
        head_center = p["head_center"]
        w = int(p["head_w"] * 1.35)
        h = int(p["head_h"] * 1.35)
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (head_center[0], head_center[1] + 16)
        # back hair: a wide soft shape behind the head
        aa_ellipse(self.screen, HAIR_DARK, rect)
        # slightly narrower top layer, so it reads as a bob
        rect2 = rect.inflate(-14, -10)
        rect2.centery -= 2
        aa_ellipse(self.screen, HAIR, rect2)

    def draw_body(self):
        pieces = _body_pieces(*DOLL_CENTER, BODY_SCALE)
        # 1) outline pass: same silhouette, expanded by ~2 px, in OUTLINE
        _draw_silhouette(self.screen, pieces, SKIN,
                         outline_color=OUTLINE, outline_width=2.0)
        # 2) subtle inner shading — a soft ellipse on the belly
        p = self._points()
        belly = pygame.Rect(0, 0, 46 * BODY_SCALE, 34 * BODY_SCALE)
        belly.center = ((p["waist_l"][0] + p["waist_r"][0]) / 2,
                        p["waist_l"][1] - 12 * BODY_SCALE)
        aa_ellipse(self.screen, shade(SKIN, 1.03), belly)

    def draw_hair_front(self):
        """The hair cap over the forehead."""
        p = self._points()
        head_center = p["head_center"]
        head_w = p["head_w"]
        head_h = p["head_h"]
        # cap: an ellipse a bit narrower than the head, sitting high
        cap = pygame.Rect(0, 0, int(head_w * 1.06), int(head_h * 0.62))
        cap.center = (head_center[0],
                      head_center[1] - head_h * 0.30)
        aa_ellipse(self.screen, HAIR, cap)
        # a small highlight streak
        streak = pygame.Rect(0, 0, int(head_w * 0.32),
                             int(head_h * 0.12))
        streak.center = (head_center[0] - head_w * 0.14,
                         head_center[1] - head_h * 0.36)
        aa_ellipse(self.screen, shade(HAIR, 1.25), streak)
        # bangs — a few diagonal strokes
        for i in range(-2, 3):
            x = head_center[0] + i * head_w * 0.15
            y0 = head_center[1] - head_h * 0.16
            y1 = head_center[1] + head_h * 0.06
            pygame.draw.line(self.screen, HAIR_DARK,
                             (int(x), int(y0)),
                             (int(x + 2), int(y1)), 2)

    def draw_face(self):
        p = self._points()
        s = BODY_SCALE

        # ears (small detail over the skin)
        for ex, ey in (p["ear_l"], p["ear_r"]):
            ear = pygame.Rect(0, 0, 10 * s, 18 * s)
            ear.center = (ex, ey)
            aa_ellipse(self.screen, SKIN, ear)
            aa_ellipse_outline(self.screen, SKIN_LINE, ear, 1)

        # eyes
        for eye_key in ("eye_l", "eye_r"):
            ex, ey = p[eye_key]
            # eye socket: small almond
            ew = 18 * s
            eh = 12 * s
            eye_rect = pygame.Rect(0, 0, ew, eh)
            eye_rect.center = (ex, ey)
            aa_ellipse(self.screen, EYE_WHITE, eye_rect)
            # iris
            iris_r = 6 * s
            aa_circle(self.screen, IRIS, (ex, ey), iris_r)
            # pupil
            aa_circle(self.screen, PUPIL, (ex, ey), iris_r * 0.5)
            # highlight
            aa_circle(self.screen, (255, 255, 255),
                      (ex - 2 * s, ey - 2 * s), iris_r * 0.3)
            # upper lash line
            pygame.draw.arc(
                self.screen, OUTLINE,
                pygame.Rect(eye_rect.x - 2, eye_rect.y - 2,
                            eye_rect.w + 4, eye_rect.h + 6),
                3.5, 6.0, 2)

        # eyebrows (two soft arcs)
        for eye_key in ("eye_l", "eye_r"):
            ex, ey = p[eye_key]
            brow_rect = pygame.Rect(0, 0, 20 * s, 8 * s)
            brow_rect.center = (ex, ey - 15 * s)
            pygame.draw.arc(self.screen, HAIR_DARK, brow_rect,
                            3.6, 5.7, 2)

        # nose (small curve)
        nx, ny = p["nose"]
        pygame.draw.arc(self.screen, SKIN_LINE,
                        pygame.Rect(nx - 4 * s, ny - 2 * s,
                                    8 * s, 6 * s),
                        3.6, 5.8, 1)

        # mouth (smile)
        mx, my = p["mouth"]
        pygame.draw.arc(self.screen, LIP,
                        pygame.Rect(mx - 12 * s, my - 6 * s,
                                    24 * s, 12 * s),
                        3.5, 5.9, 3)

        # blush
        for ex, ey in (p["eye_l"], p["eye_r"]):
            bx = ex + (4 * s if ex < p["nose"][0] else -4 * s)
            by = ey + 16 * s
            blush = pygame.Rect(0, 0, 16 * s, 9 * s)
            blush.center = (bx, by)
            aa_ellipse(self.screen, BLUSH, blush)

    # -- worn garments --

    def draw_worn_garments(self):
        for g in sorted(self.wardrobe.worn, key=self.layer_index):
            self.draw_garment(g)

    def draw_garment(self, garment):
        """Draw a garment as fitted shapes clipped to the body silhouette.

        Instead of a raw bounding rect, each slot contributes a shape that
        follows the body. We layer the garment shapes over the body, then
        redraw the exposed skin on top of the garment where the garment
        doesn't cover.
        """
        rects = self._rects()
        base = colour_rgb(garment.display_colour())
        li = self.layer_index(garment)
        outset = li * 3
        slots = set(garment.is_worn_on_your)

        # Build a list of (kind, data) shapes for the garment.
        shapes = []

        # torso
        if slots & TORSO_SLOTS:
            t = rects["torso"].inflate(outset * 2, outset * 2)
            shapes.append(("rect", t))
        # belly (if only belly covered, not torso)
        if "belly" in slots and "torso" not in slots:
            t = rects["belly"].inflate(outset * 2, outset * 2)
            shapes.append(("rect", t))

        # shoulders
        for side in ("left", "right"):
            key = side + "_shoulder"
            if key in slots:
                r = rects[key].inflate(outset * 2, outset * 2)
                shapes.append(("ellipse", r))

        # sleeves, per side — union of arm slots into one tapered shape
        for side in ("left", "right"):
            keys = [s for s in slots
                    if s in SLEEVE_SLOTS and s.startswith(side)]
            if keys:
                r = rects[keys[0]]
                for k in keys[1:]:
                    r = r.union(rects[k])
                r = r.inflate(outset * 2, outset * 2)
                shapes.append(("rect", r))

        # hips / groin
        lower = [s for s in ("hips", "groin") if s in slots]
        if lower:
            r = rects[lower[0]]
            for k in lower[1:]:
                r = r.union(rects[k])
            r = r.inflate(outset * 2, outset * 2)
            shapes.append(("rect", r))

        # legs, per side
        for side in ("left", "right"):
            keys = [s for s in slots
                    if s in LEG_SLOTS and s.startswith(side)
                    and s != side + "_foot"]
            if keys:
                r = rects[keys[0]]
                for k in keys[1:]:
                    r = r.union(rects[k])
                r = r.inflate(outset * 2, outset * 2)
                shapes.append(("rect", r))

        # feet
        for side in ("left", "right"):
            key = side + "_foot"
            if key in slots:
                r = rects[key].inflate(outset * 2, outset * 2)
                shapes.append(("ellipse", r))

        # head
        if "top_of_head" in slots:
            r = rects["top_of_head"].inflate(outset * 2, outset * 2)
            shapes.append(("ellipse", r))
        if "face" in slots:
            r = rects["face"].inflate(outset * 2, outset * 2)
            shapes.append(("ellipse", r))
        if "ears" in slots:
            r = rects["ears"].inflate(outset * 2, outset * 2)
            shapes.append(("ellipse", r))

        # Draw the garment onto a temporary surface, then blit it.
        # Each shape is drawn filled in `base` with a soft outline.
        for kind, data in shapes:
            if kind == "rect":
                self._draw_piece(data, base, radius=14)
            elif kind == "ellipse":
                # rounder garments (hats, socks, shoulders)
                self._draw_piece_ellipse(data, base)

        # name tag on the torso / biggest shape
        tag_rect = None
        if "torso" in slots:
            tag_rect = rects["torso"]
        elif "hips" in slots:
            tag_rect = rects["hips"]
        elif "top_of_head" in slots:
            tag_rect = rects["top_of_head"]
        elif slots:
            first = next(iter(slots))
            if first in rects:
                tag_rect = rects[first]
        if tag_rect:
            label = self.small_font.render(garment.name or "?",
                                           True, (28, 24, 20))
            self.screen.blit(label, (tag_rect.x + 6, tag_rect.y + 2))

    def _draw_piece(self, rect, base, radius=14):
        shadow = rect.move(2, 3)
        pygame.draw.rect(self.screen, shade(base, 0.74), shadow,
                         border_radius=radius)
        pygame.draw.rect(self.screen, base, rect, border_radius=radius)
        if rect.w > 12 and rect.h > 12:
            inner = rect.inflate(-6, -6)
            pygame.draw.rect(self.screen, shade(base, 1.13), inner,
                             1, border_radius=max(2, radius - 3))
        pygame.draw.rect(self.screen, shade(base, 0.55), rect, 2,
                         border_radius=radius)

    def _draw_piece_ellipse(self, rect, base):
        shadow = rect.move(2, 3)
        aa_ellipse(self.screen, shade(base, 0.74), shadow)
        aa_ellipse(self.screen, base, rect)
        aa_ellipse_outline(self.screen, shade(base, 0.55), rect, 2)

    # -- closet --

    def draw_closet(self):
        pygame.draw.rect(self.screen, PANEL_BG, CLOSET_RECT,
                         border_radius=10)
        pygame.draw.rect(self.screen, PANEL_BORDER, CLOSET_RECT, 2,
                         border_radius=10)
        title = self.font.render("Closet", True, TEXT)
        self.screen.blit(title, (CLOSET_RECT.x + 14, CLOSET_RECT.y + 10))

        old_clip = self.screen.get_clip()
        list_rect = pygame.Rect(
            CLOSET_RECT.x, CLOSET_RECT.y + 36,
            CLOSET_RECT.w, CLOSET_RECT.h - 44)
        self.screen.set_clip(list_rect)

        mx, my = pygame.mouse.get_pos()
        for i, g in enumerate(self.closet):
            r = self.closet_item_rect(i)
            if r.bottom < CLOSET_RECT.y or r.top > CLOSET_RECT.bottom:
                continue
            wearing = g in self.wardrobe.worn
            hovered = r.collidepoint(mx, my) and self.drag.garment is None
            bg = HIGHLIGHT if hovered else (243, 238, 228)
            if wearing:
                bg = (208, 234, 208)
            pygame.draw.rect(self.screen, bg, r, border_radius=6)
            pygame.draw.rect(self.screen, PANEL_BORDER, r, 1,
                             border_radius=6)
            icon_rect = pygame.Rect(r.x + 6, r.y + 5, 24, 24)
            self._draw_closet_icon(g, icon_rect)
            label = self.small_font.render(g.name or "?", True, TEXT)
            self.screen.blit(label, (r.x + 36, r.y + 10))

        self.screen.set_clip(old_clip)

    def _draw_closet_icon(self, garment, rect):
        col = colour_rgb(garment.primary_colour)
        slots = set()
        for m in garment.wear_modes:
            slots.update(m.slots)

        if "top_of_head" in slots and len(slots) <= 3:
            # hat
            cap = pygame.Rect(rect.x + 3, rect.y + 6,
                              rect.w - 6, rect.h - 12)
            aa_ellipse(self.screen, col, cap)
            aa_ellipse_outline(self.screen, shade(col, 0.55), cap, 1)
        elif LEG_SLOTS & slots and "torso" not in slots:
            # pants
            body = pygame.Rect(rect.x + 4, rect.y + 4,
                               rect.w - 8, rect.h - 8)
            pygame.draw.rect(self.screen, col, body, border_radius=4)
            pygame.draw.line(self.screen, BG,
                             (rect.centerx, rect.y + 10),
                             (rect.centerx, rect.bottom - 5), 2)
        elif "left_foot" in slots or "right_foot" in slots:
            # sock
            body = pygame.Rect(rect.x + 7, rect.y + 4,
                               rect.w - 14, rect.h - 8)
            pygame.draw.rect(self.screen, col, body, border_radius=5)
        elif "hips" in slots and "torso" not in slots:
            # underwear
            body = pygame.Rect(rect.x + 4, rect.y + 8,
                               rect.w - 8, rect.h - 14)
            pygame.draw.rect(self.screen, col, body, border_radius=5)
        else:
            # shirt
            body = pygame.Rect(rect.x + 7, rect.y + 4,
                               rect.w - 14, rect.h - 8)
            pygame.draw.rect(self.screen, col, body, border_radius=4)
            pygame.draw.rect(self.screen, col,
                             pygame.Rect(rect.x + 1, rect.y + 7, 6, 8))
            pygame.draw.rect(self.screen, col,
                             pygame.Rect(rect.right - 7, rect.y + 7, 6, 8))
        pygame.draw.rect(self.screen, shade(col, 0.55), rect, 1,
                         border_radius=5)

    # -- dragged item --

    def draw_dragged(self):
        if self.drag.garment is None:
            return
        g = self.drag.garment
        mx, my = pygame.mouse.get_pos()
        r = pygame.Rect(mx - 30, my - 15, 60, 30)
        col = colour_rgb(g.primary_colour)
        self._draw_piece(r, col, radius=8)
        label = self.small_font.render(g.name or "?", True, (20, 20, 20))
        self.screen.blit(label, (r.x + 6, r.y + 7))

    # -- messages / hover --

    def draw_message(self):
        if self.message_timer <= 0:
            return
        self.message_timer -= 1
        surf = self.font.render(self.message, True, TEXT)
        pad = 8
        bg = pygame.Rect(20, SCREEN_H - 54,
                         surf.get_width() + 2 * pad,
                         surf.get_height() + 2 * pad)
        pygame.draw.rect(self.screen, HIGHLIGHT, bg, border_radius=6)
        pygame.draw.rect(self.screen, PANEL_BORDER, bg, 1, border_radius=6)
        self.screen.blit(surf, (bg.x + pad, bg.y + pad))

    def draw_hover_info(self):
        if self.drag.garment is not None:
            return
        mx, my = pygame.mouse.get_pos()
        target = None
        for g in self.wardrobe.worn:
            if self.garment_hit(g, (mx, my)):
                target = g
                break
        if target is None:
            for i, g in enumerate(self.closet):
                if self.closet_item_rect(i).collidepoint(mx, my):
                    target = g
                    break
        if target is None:
            return
        text = target.describe()
        lines = []
        while len(text) > 56:
            cut = text.rfind(";", 0, 56)
            if cut == -1:
                cut = 56
            lines.append(text[:cut + 1].strip())
            text = text[cut + 1:].strip()
        if text:
            lines.append(text)
        y = 20
        for line in lines:
            surf = self.small_font.render(line, True, TEXT)
            bg = pygame.Rect(20, y,
                             surf.get_width() + 10,
                             surf.get_height() + 6)
            pygame.draw.rect(self.screen, (255, 251, 236), bg,
                             border_radius=4)
            pygame.draw.rect(self.screen, PANEL_BORDER, bg, 1,
                             border_radius=4)
            self.screen.blit(surf, (bg.x + 5, bg.y + 3))
            y += surf.get_height() + 8

    # ---- main loop ----

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
                    break
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    DollApp().run()