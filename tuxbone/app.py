"""TuxBone pygame application: menu, card table, results, statistics, help, settings."""
from __future__ import annotations

import argparse
import math
import os
import random
import sys
from dataclasses import dataclass

import pygame

from . import __version__, cards, theme
from .audio import Audio
from .backbone import DIFFICULTIES, HINT_EVERY, N_CARDS, N_RIBS, Game, Hint
from .i18n import set_lang, tr
from .resources import font, icon_path, image
from .storage import Store
from .ui import (Button, IconButton, Particles, Slider, Snow, card, draw_background, fmt_time, mix,
                 rainbow_title, text, wrap)

W, H = theme.WIDTH, theme.HEIGHT
CW, CH = theme.CARD_W, theme.CARD_H

# ------------------------------------------------------------------ table layout
TOP_Y = 64
STOCK_X, WASTE_X, WASTE_FAN = 20, 114, 16
HINT_PANEL = pygame.Rect(262, 60, 274, 124)
FOUND_X0, FOUND_GAP = 553, 89                 # 8 foundations: 553 .. 1256
RIB_Y0, RIB_DY = 196, 128
SPINE_X = (640 - 4 - CW, 640 + 4)            # the two backbone columns
SPINE_Y0, SPINE_DY = 196, 36
TAIL_CENTER = (640, 652)                     # the tailbone lies across the foot of both columns
LEFT_ANCHOR = SPINE_X[0] - 22 - CW           # first card of a left rib; the rib fans out to the left
RIGHT_ANCHOR = SPINE_X[1] + CW + 22          # first card of a right rib; fans out to the right
RIB_DX = 30
TABLE_MARGIN = 14
DOUBLE_CLICK = 0.4


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def diff_name(d: str) -> str:
    return tr(d)


# ===================================================================== scenes
class Scene:
    music: str | None = "menu"      # background track for this scene (None = keep current)

    def __init__(self, app: "App"):
        self.app = app
        self.buttons: list[Button] = []
        self.t = 0.0

    def handle(self, event):
        for b in self.buttons:
            if b.handle(event):
                return True
        return False

    def update(self, dt):
        self.t += dt
        for b in self.buttons:
            b.update(dt)
        self.refresh_audio_buttons()

    def draw(self, surf):
        for b in self.buttons:
            b.draw(surf)

    def audio_buttons(self, positions, size=52):
        """Round music / effects / settings (/ help) buttons."""
        app = self.app
        out = [IconButton(positions[0], "icons/music.png", theme.BTN_MINT, app.toggle_music, size, tr("tip_music")),
               IconButton(positions[1], "icons/speaker.png", theme.BTN_BLUE, app.toggle_sfx, size, tr("tip_sfx"))]
        if len(positions) > 2:
            out.append(IconButton(positions[2], "icons/gear.png", theme.BTN_PURPLE,
                                  lambda: app.goto(SettingsScene(app, self)), size, tr("tip_settings")))
        if len(positions) > 3:
            out.append(IconButton(positions[3], "icons/question.png", theme.BTN_ORANGE,
                                  lambda: app.goto(HelpScene(app, self)), size, tr("tip_help")))
        self.sound_btns = out
        self.buttons += out
        return out

    def refresh_audio_buttons(self):
        btns = getattr(self, "sound_btns", None)
        if not btns:
            return
        a = self.app.audio
        btns[0].icon = "icons/music_off.png" if a.music_muted else "icons/music.png"
        btns[0].colors = theme.BTN_GREY if a.music_muted else theme.BTN_MINT
        btns[1].icon = "icons/speaker_off.png" if a.sfx_muted else "icons/speaker.png"
        btns[1].colors = theme.BTN_GREY if a.sfx_muted else theme.BTN_BLUE

    def on_language(self):
        """Called after a language switch; scenes rebuild their labels."""


class MenuNav:
    """Keyboard focus for a column/row of buttons: arrows / Tab move, Enter / Space press the focused one."""

    PREV = (pygame.K_UP, pygame.K_LEFT)
    NEXT = (pygame.K_DOWN, pygame.K_RIGHT)

    def __init__(self, buttons, default: int = 0):
        self.buttons = buttons
        self.default = default
        self.focus: int | None = None

    def _show(self):
        for i, b in enumerate(self.buttons):
            b.hover = i == self.focus

    def move(self, d: int):
        n = len(self.buttons)
        start = self.default if self.focus is None else self.focus
        self.focus = start if self.focus is None and d else (start + d) % n
        if Button.on_hover:
            Button.on_hover()
        self._show()

    def draw(self, surf, t: float = 0.0):
        if self.focus is None:
            return
        b = self.buttons[self.focus]
        r = b.rect.move(0, -int(b._lift)).inflate(14, 14)
        r.h += 6
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        pygame.draw.rect(surf, mix(theme.TEXT, theme.WHITE, 0.15 * pulse), r, width=4, border_radius=b.radius + 7)

    def handle(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.focus = None
            return False
        if event.type != pygame.KEYDOWN:
            return False
        if event.key in self.PREV or (event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT):
            self.move(-1)
            return True
        if event.key in self.NEXT or event.key == pygame.K_TAB:
            self.move(1)
            return True
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            b = self.buttons[self.default if self.focus is None else self.focus]
            if b.action:
                if Button.on_click:
                    Button.on_click()
                b.action()
            return True
        return False


class ConfirmDialog:
    """Modal yes / cancel card drawn on top of a scene. "Cancel" has the keyboard focus by default."""

    def __init__(self, title: str, lines: list[str], on_yes, on_cancel, note: str | None = None):
        self.title, self.lines, self.note = title, lines, note
        self.on_yes, self.on_cancel = on_yes, on_cancel
        self.t = 0.0
        y = 430
        self.yes_btn = Button((W // 2 - 230, y, 210, 58), tr("yes"), theme.BTN_ORANGE, icon="icons/cards.png",
                              action=on_yes)
        self.cancel_btn = Button((W // 2 + 20, y, 210, 58), tr("cancel"), theme.BTN_MINT, action=on_cancel)
        self.buttons = [self.yes_btn, self.cancel_btn]
        self.nav = MenuNav(self.buttons, default=1)
        self.nav.focus = 1
        self.nav._show()

    def handle(self, event) -> bool:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.on_cancel()
            return True
        if self.nav.handle(event):
            return True
        for b in self.buttons:
            if b.handle(event):
                return True
        return True

    def update(self, dt):
        self.t += dt
        for b in self.buttons:
            b.update(dt)

    def draw(self, surf):
        v = pygame.Surface((W, H), pygame.SRCALPHA)
        v.fill((70, 50, 110, 150))
        surf.blit(v, (0, 0))
        box = pygame.Rect(W // 2 - 340, 170, 680, 360)
        card(surf, box, radius=30)
        rainbow_title(surf, self.title, 50, (W // 2, 218), self.t, wave=3)
        y = 280
        f = font(24, "bold")
        for line in self.lines:
            for part in wrap(line, f, box.w - 80):
                text(surf, part, 24, theme.TEXT, "bold", center=(W // 2, y))
                y += 32
        if self.note:
            text(surf, self.note, 20, theme.TEXT_SOFT, "bold", center=(W // 2, y + 8))
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)


# ===================================================================== menu
class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.confirm: ConfirmDialog | None = None
        self.build()

    def build(self):
        app = self.app
        cur = app.store.current()
        x, w = W // 2 - 190, 380
        y = 262
        self.buttons = []
        self.diff_btns = {}
        if cur:
            n = sum(len(f) for f in cur.get("found", []))
            self.buttons.append(Button((x, y, w, 56), tr("continue_game", d=diff_name(cur.get("difficulty", "easy")),
                                                              n=n), theme.BTN_MINT, size=24,
                                       action=app.continue_game))
            y += 66
        for d, col in (("easy", theme.BTN_BLUE), ("hard", theme.BTN_PINK)):
            b = Button((x, y, w, 56), tr(f"new_{d}"), col, icon="icons/cards.png", size=26,
                       action=lambda d=d: self.ask_new(d))
            self.diff_btns[d] = b
            self.buttons.append(b)
            y += 66
        self.buttons += [
            Button((x, y, w, 52), tr("howto"), theme.BTN_ORANGE, icon="icons/question.png", size=24,
                   action=lambda: app.goto(HelpScene(app, self))),
            Button((x, y + 62, w, 52), tr("stats"), theme.BTN_YELLOW, icon="icons/trophy.png", size=24,
                   action=lambda: app.goto(StatsScene(app, self))),
            Button((x, y + 124, w, 52), tr("quit"), theme.BTN_PURPLE, size=24, action=app.quit),
        ]
        nav_buttons = list(self.buttons)
        self.audio_buttons([(46, H - 46), (108, H - 46), (170, H - 46)], 50)
        self.nav = MenuNav(nav_buttons)

    def ask_new(self, diff: str):
        cur = self.app.store.current()
        if cur and cur.get("moves", 0) > 0:
            n = sum(len(f) for f in cur.get("found", []))
            self.confirm = ConfirmDialog(tr("confirm_title"),
                                         [tr("confirm_new", d=diff_name(diff).lower()), tr("confirm_abandon")],
                                         lambda: self.do_new(diff), self.cancel,
                                         note=tr("confirm_now", n=n, t=fmt_time(cur.get("elapsed", 0))))
        else:
            self.do_new(diff)

    def cancel(self):
        self.confirm = None

    def do_new(self, diff: str):
        self.confirm = None
        self.app.abandon_saved()
        self.app.new_game(diff)

    def on_language(self):
        self.build()

    def update(self, dt):
        super().update(dt)
        if self.confirm:
            self.confirm.update(dt)

    def draw(self, surf):
        rainbow_title(surf, "TuxBone", 112, (W // 2, 118), self.t)
        text(surf, tr("subtitle"), 26, theme.TEXT_SOFT, "bold", center=(W // 2, 206))
        # a little fan of cards on the left, the Joker-Tux penguin on the right
        cx, cy = 210, 470
        faces = [cards.face(0), cards.face(13 + 12), cards.face(26 + 11), cards.face(39 + 10), cards.joker()]
        for i, img in enumerate(faces):
            ang = (i - 2) * 13 + math.sin(self.t * 1.3 + i) * 1.5
            big = pygame.transform.rotozoom(img, -ang, 1.45)
            rad = math.radians(ang)
            surf.blit(big, big.get_rect(center=(cx + math.sin(rad) * 150, cy - math.cos(rad) * 150 + 150)))
        bob = math.sin(self.t * 2.2) * 8
        img = image("penguins/penguin_jester.png", 230)
        surf.blit(img, img.get_rect(midbottom=(W - 200, 610 + bob)))
        super().draw(surf)
        self.nav.draw(surf, self.t)
        for d, b in self.diff_btns.items():
            if b.hover:
                text(surf, tr(f"diff_info_{d}"), 22, theme.TEXT, "bold", center=(W // 2, H - 26))
        text(surf, f"v{__version__}", 18, theme.TEXT_SOFT, "medium", midright=(W - 16, H - 20))
        if self.confirm:
            self.confirm.draw(surf)

    def handle(self, event):
        if self.confirm:
            return self.confirm.handle(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()
            return True
        if self.nav.handle(event):
            return True
        return super().handle(event)


# ===================================================================== play
@dataclass
class Flight:
    card: int
    x0: float
    y0: float
    x1: float
    y1: float
    a0: float = 0.0          # rotation (degrees) at start / end
    a1: float = 0.0
    dur: float = 0.2
    t: float = 0.0
    face_up: bool = True
    sound: str | None = None

    @property
    def pos(self):
        k = ease_out(self.t / self.dur)
        return self.x0 + (self.x1 - self.x0) * k, self.y0 + (self.y1 - self.y0) * k, self.a0 + (self.a1 - self.a0) * k


@dataclass
class Bouncer:
    card: int
    x: float
    y: float
    vx: float
    vy: float


class WinCascade:
    """The classic bouncing-cards victory: cards jump off the foundations and leave colourful trails."""

    def __init__(self, play: "PlayScene"):
        self.play = play
        self.t = 0.0
        self.trail: pygame.Surface | None = None
        self.queue = []
        piles = [list(f) for f in play.game.found]
        while any(piles):
            for i, p in enumerate(piles):
                if p:
                    self.queue.append((p.pop(), i))
        self.active: list[Bouncer] = []
        self.launch_t = 0.0
        self.particles = Particles()
        for k in range(3):
            self.particles.confetti(W // 2 + (k - 1) * 300, 260, 60)

    def update(self, dt):
        self.t += dt
        self.launch_t -= dt
        while self.launch_t <= 0 and self.queue:
            c, i = self.queue.pop(0)
            r = self.play.found_rect(i)
            self.play.launched.add(c)
            self.active.append(Bouncer(c, r.x, r.y, random.choice((-1, 1)) * random.uniform(140, 300),
                                       -random.uniform(50, 380)))
            self.launch_t += 0.085
        for b in self.active:
            b.vy += 1500 * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            if b.y > H - CH:
                b.y = H - CH
                b.vy = -abs(b.vy) * 0.72
        self.active = [b for b in self.active if -CW - 10 < b.x < W + 10]
        self.particles.update(dt)
        if random.random() < dt * 25:
            self.particles.rain(random.uniform(0, W))

    @property
    def done(self) -> bool:
        return not self.queue and not self.active

    def draw(self, surf):
        if self.trail is None:
            self.trail = surf.copy()
        for b in self.active:
            self.trail.blit(cards.face(b.card), (int(b.x), int(b.y)))
        surf.blit(self.trail, (0, 0))
        self.particles.draw(surf)
        text(surf, tr("click_skip"), 22, theme.TEXT, "bold", center=(W // 2, H - 22), outline=theme.WHITE)


class PlayScene(Scene):
    music = "game"

    def __init__(self, app, game: Game, elapsed: float = 0.0):
        super().__init__(app)
        self.game = game
        self.elapsed = float(elapsed)
        self.overlay = None
        self.confirm: ConfirmDialog | None = None
        self.flights: list[Flight] = []
        self.hidden: set[int] = set()
        self.launched: set[int] = set()       # cards already flying in the win cascade
        self.press = None
        self.last_click = (None, -10.0)
        self.hint_mark: Hint | None = None
        self.hint_t = 0.0
        self.msg = None
        self.msg_t = 0.0
        self.particles = Particles()
        self.collecting = False
        self.collect_t = 0.0
        self.collected = 0
        self.win: WinCascade | None = None
        self.result: dict = {}
        self.finished = game.won
        self.stuck = False
        self._stuck_key = None
        self.fill_shown = 1.0 if game.hints_full else game.hint_progress / HINT_EVERY
        self.joker_flash = 0.0
        self.dirty = False
        self.autosave_t = 0.0
        self.build_buttons()
        app.audio.play("shuffle" if game.moves == 0 else "click")

    # ------------------------------------------------------------ widgets
    def build_buttons(self):
        self.pause_btn = IconButton((34, 30), "icons/pause.png", theme.BTN_PURPLE, self.pause, 44, tr("tip_pause"))
        self.undo_btn = Button((700, 8, 150, 44), tr("undo"), theme.BTN_BLUE, icon="icons/undo.png", size=22,
                               action=self.undo, radius=16)
        self.auto_btn = Button((860, 8, 150, 44), tr("auto"), theme.BTN_YELLOW, icon="icons/wand.png", size=22,
                               action=self.start_collect, radius=16)
        self.new_btn = Button((1020, 8, 112, 44), tr("new"), theme.BTN_ORANGE, icon="icons/cards.png", size=22,
                              action=self.ask_new, radius=16)
        hp = HINT_PANEL
        self.hint_btn = Button((hp.x + 100, hp.y + 12, 162, 50), tr("hint_btn"), theme.BTN_YELLOW,
                               icon="icons/bulb.png", size=26, action=self.use_hint, radius=16)
        self.buttons = [self.pause_btn, self.undo_btn, self.auto_btn, self.new_btn, self.hint_btn]
        self.audio_buttons([(1174, 30), (1232, 30)], 44)
        self.tips = {self.undo_btn: "tip_undo", self.auto_btn: "tip_auto", self.new_btn: "tip_new",
                     self.hint_btn: "tip_hint"}

    def on_language(self):
        self.build_buttons()

    # ------------------------------------------------------------ geometry
    def found_rect(self, i: int) -> pygame.Rect:
        return pygame.Rect(FOUND_X0 + i * FOUND_GAP, TOP_Y, CW, CH)

    def stock_rect(self) -> pygame.Rect:
        return pygame.Rect(STOCK_X, TOP_Y, CW, CH)

    def waste_rects(self) -> list[pygame.Rect]:
        n = min(3, len(self.game.waste))
        return [pygame.Rect(WASTE_X + i * WASTE_FAN, TOP_Y, CW, CH) for i in range(n)]

    def tail_rect(self) -> pygame.Rect:
        r = pygame.Rect(0, 0, CH, CW)
        r.center = TAIL_CENTER
        return r

    def rib_rects(self, i: int, n: int | None = None) -> list[pygame.Rect]:
        """Rects of the cards of rib ``i`` (``n`` cards, default: its current length; at least the slot)."""
        n = len(self.game.ribs[i]) if n is None else n
        left = i < 4
        y = RIB_Y0 + (i % 4) * RIB_DY
        anchor = LEFT_ANCHOR if left else RIGHT_ANCHOR
        room = (anchor - TABLE_MARGIN) if left else (W - TABLE_MARGIN - CW - anchor)
        dx = RIB_DX if n <= 1 else min(RIB_DX, room / (n - 1))
        sign = -1 if left else 1
        return [pygame.Rect(int(anchor + sign * j * dx), y, CW, CH) for j in range(max(1, n))]

    def spine_rects(self, k: int, n: int | None = None) -> list[pygame.Rect]:
        n = len(self.game.spine[k]) if n is None else n
        return [pygame.Rect(SPINE_X[k], SPINE_Y0 + j * SPINE_DY, CW, CH) for j in range(max(1, n))]

    def top_rect(self, ref, after_add: bool = False) -> pygame.Rect:
        """Where the top card of ``ref`` is drawn (``after_add``: where a card added now would land)."""
        kind, i = ref
        if kind == "found":
            return self.found_rect(i)
        if kind == "stock":
            return self.stock_rect()
        if kind == "waste":
            rs = self.waste_rects()
            return rs[-1] if rs else pygame.Rect(WASTE_X, TOP_Y, CW, CH)
        if kind == "tail":
            return self.tail_rect()
        if kind == "spine":
            return self.spine_rects(i)[-1]
        if kind == "rib":
            n = len(self.game.ribs[i]) + (1 if after_add else 0)
            return self.rib_rects(i, n)[-1]
        raise ValueError(ref)

    def drop_zone(self, ref) -> pygame.Rect:
        kind, i = ref
        if kind == "found":
            return self.found_rect(i).inflate(10, 10)
        rs = self.rib_rects(i)
        z = rs[0].unionall(rs[1:]) if len(rs) > 1 else rs[0].copy()
        return z.inflate(10, 10)

    def source_at(self, pos):
        """The movable pile whose top card is under ``pos``."""
        for ref in self.game.sources():
            if self.top_rect(ref).collidepoint(pos):
                return ref
        return None

    def blocked_spine_at(self, pos) -> bool:
        if self.game.tail is None:
            return False
        return any(r.collidepoint(pos) for k in (0, 1) for r in self.spine_rects(k) if self.game.spine[k])

    # ------------------------------------------------------------ actions
    def say(self, key, color=theme.TEXT, dur=2.4, **kw):
        self.msg = (tr(key, **kw), color)
        self.msg_t = dur

    def busy(self) -> bool:
        return bool(self.overlay or self.confirm or self.win or self.collecting or self.finished)

    def fly(self, c: int, start, end, a0=0.0, a1=0.0, dur=0.2, face_up=True, sound=None):
        if not self.app.store.settings.get("animations", True):
            if sound:
                self.app.audio.play(sound)
            return
        self.hidden.add(c)
        self.flights.append(Flight(c, start[0], start[1], end[0], end[1], a0, a1, dur, 0.0, face_up, sound))

    def do_move(self, src, dst, from_pos=None) -> bool:
        g = self.game
        if not g.can_move(src, dst):
            return False
        start_rect = self.top_rect(src)
        a0 = 90.0 if src[0] == "tail" else 0.0
        before_m, before_h = g.milestones, g.hints
        ev = g.move(src, dst)
        c = ev["card"]
        end = self.top_rect(dst)
        start = from_pos if from_pos is not None else start_rect.topleft
        if src[0] == "tail":
            if from_pos is None:
                start = (start_rect.centerx - CW // 2, start_rect.centery - CH // 2)
            self.say("spine_open", theme.GOOD)
        self.fly(c, start, end.topleft, a0 if from_pos is None else 0.0, 0.0, 0.18, True,
                 "found" if ev["to_foundation"] else "place")
        if ev["to_foundation"]:
            self.particles.sparkle(end.centerx, end.centery, 10, theme.SUIT_COLORS[(c % 52) // 13])
        if ev["hint_gained"]:
            self.app.audio.play("hint_gain")
            self.joker_flash = 1.6
            self.particles.sparkle(HINT_PANEL.x + 49, HINT_PANEL.y + 62, 24)
            self.say("hint_gained", theme.GOOD)
        elif g.milestones > before_m and g.hints == before_h:
            self.joker_flash = 0.8
            self.say("hint_gained_full", theme.TEXT_SOFT)
        self.after_action()
        return True

    def draw_stock(self):
        if self.busy():
            return
        g = self.game
        res = g.draw()
        if res == "draw":
            self.fly(g.waste[-1], self.stock_rect().topleft, self.waste_rects()[-1].topleft, 0, 0, 0.16, True,
                     "flip")
        elif res == "redeal":
            self.app.audio.play("redeal")
            self.say("last_pass" if g.passes == g.max_passes else "redealt", theme.TEXT)
        else:
            self.app.audio.play("denied")
            return
        self.after_action()

    def auto_move(self, src) -> bool:
        g = self.game
        c = g.top(src)
        if c is None:
            return False
        f = g.foundation_for(c)
        if f is not None and g.can_move(src, ("found", f)):
            return self.do_move(src, ("found", f))
        for i in range(N_RIBS):
            if ("rib", i) != src and g.ribs[i] and g.can_move(src, ("rib", i)):
                return self.do_move(src, ("rib", i))
        if src[0] != "rib":
            for i in range(N_RIBS):
                if not g.ribs[i]:
                    return self.do_move(src, ("rib", i))
        self.app.audio.play("denied")
        return False

    def undo(self):
        if self.confirm or self.win or (self.finished and not self.stuck):
            return
        if self.overlay is not None and not isinstance(self.overlay, StuckOverlay):
            return
        self.collecting = False
        self.flights.clear()
        self.hidden.clear()
        if self.game.undo():
            self.app.audio.play("undo")
            self.hint_mark = None
            self.stuck = False
            self.overlay = None
            self.dirty = True
        else:
            self.app.audio.play("denied")
            self.say("nothing_to_undo", theme.TEXT_SOFT, 1.5)

    def use_hint(self):
        if self.busy():
            return
        g = self.game
        if g.hints <= 0:
            self.app.audio.play("denied")
            self.say("no_hints", theme.WARN)
            return
        h = g.use_hint()
        if h is None or h.kind == "none":
            self.app.audio.play("denied")
            self.say("hint_none", theme.WARN)
            return
        self.app.audio.play("hint")
        self.hint_mark = h
        self.hint_t = 6.0
        self.dirty = True
        self.say({"move": "hint_move", "draw": "hint_draw", "redeal": "hint_redeal"}[h.kind], theme.TEXT, 4.0)

    def start_collect(self):
        if self.busy():
            return
        if not self.game.auto_moves():
            self.app.audio.play("denied")
            self.say("nothing_collect", theme.TEXT_SOFT, 1.6)
            return
        self.collecting = True
        self.collect_t = 0.0
        self.collected = 0

    def end_collect(self):
        self.collecting = False
        if self.collected:
            self.say("collected", theme.GOOD, 1.8, n=self.collected)
        self.check_end()

    def should_auto_collect(self) -> bool:
        g = self.game
        return (self.app.store.settings.get("auto_collect", True) and not g.stock and not g.waste
                and g.tail is None and not any(g.spine) and bool(g.auto_moves()))

    def after_action(self):
        self.hint_mark = None
        self.dirty = True
        if not self.collecting and self.should_auto_collect():
            self.collecting = True
            self.collect_t = 0.25
            self.collected = 0
            return
        if not self.collecting:
            self.check_end()

    def check_end(self):
        g = self.game
        if g.won or g.stock or g.can_redeal():
            return                               # a win starts once every card has landed
        key = (g.moves, g.foundation_count, len(g.history))
        if key == self._stuck_key:
            return
        self._stuck_key = key
        if g.is_stuck():
            self.stuck = True
            self.app.audio.play("defeat")
            self.overlay = StuckOverlay(self.app, self)

    def start_win(self):
        self.finished = True
        g = self.game
        self.result = self.app.store.record(g.difficulty, True, self.elapsed, g.moves, g.hints_used, N_CARDS)
        self.app.audio.duck(3.0)
        self.app.audio.play("victory")
        if self.app.store.settings.get("animations", True):
            self.win = WinCascade(self)
        else:
            self.overlay = ResultOverlay(self.app, self)

    def finish_win_animation(self):
        self.win = None
        self.overlay = ResultOverlay(self.app, self)

    def pause(self):
        if self.win or self.finished:
            return
        self.save()
        self.overlay = PauseOverlay(self.app, self)

    def ask_new(self):
        if self.win:
            return
        g = self.game
        diff = g.difficulty
        if g.moves > 0 and not self.finished:
            self.confirm = ConfirmDialog(tr("confirm_title"),
                                         [tr("confirm_new", d=diff_name(diff).lower()), tr("confirm_abandon")],
                                         lambda: self.new_game(diff, abandon=True), self.cancel_confirm,
                                         note=tr("confirm_now", n=g.foundation_count, t=fmt_time(self.elapsed)))
        else:
            self.new_game(diff, abandon=False)

    def cancel_confirm(self):
        self.confirm = None

    def new_game(self, diff: str, abandon: bool):
        self.confirm = None
        if abandon:
            self.record_loss()
        self.app.new_game(diff)

    def record_loss(self):
        g = self.game
        if not self.finished and g.moves > 0:
            self.finished = True
            self.app.store.record(g.difficulty, False, self.elapsed, g.moves, g.hints_used, g.foundation_count)
        elif not self.finished:
            self.app.store.save_game(None)

    def save(self):
        if self.finished:
            return
        self.app.store.save_game(self.game.to_dict(), self.elapsed)
        self.dirty = False

    def leave_to_menu(self):
        self.save()
        self.app.goto(MenuScene(self.app))

    # ------------------------------------------------------------ events
    def handle(self, event):
        if self.overlay is not None:
            return self.overlay.handle(event)
        if self.confirm:
            return self.confirm.handle(event)
        if self.win:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.finish_win_animation()
            return True
        for b in self.buttons:
            if b.handle(event):
                return True
        if event.type == pygame.KEYDOWN:
            return self.handle_key(event)
        if self.collecting or self.finished:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            src = self.source_at(event.pos)
            if src:
                self.auto_move(src)
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.mouse_down(event.pos)
        if event.type == pygame.MOUSEMOTION and self.press:
            return self.mouse_move(event.pos)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.press:
            return self.mouse_up(event.pos)
        return False

    def handle_key(self, event) -> bool:
        k = event.key
        if k in (pygame.K_ESCAPE, pygame.K_p):
            self.pause()
        elif k in (pygame.K_u, pygame.K_BACKSPACE) or (k == pygame.K_z and event.mod & pygame.KMOD_CTRL):
            self.undo()
        elif k == pygame.K_h:
            self.use_hint()
        elif k in (pygame.K_SPACE, pygame.K_d, pygame.K_RETURN):
            self.draw_stock()
        elif k == pygame.K_a:
            self.start_collect()
        elif k == pygame.K_n:
            self.ask_new()
        else:
            return False
        return True

    def mouse_down(self, pos) -> bool:
        g = self.game
        if self.stock_rect().collidepoint(pos):
            self.draw_stock()
            return True
        src = self.source_at(pos)
        if src is None:
            if self.blocked_spine_at(pos):
                self.app.audio.play("denied")
                self.say("tail_first", theme.WARN)
            return False
        r = self.top_rect(src)
        if src[0] == "tail":                    # the tailbone is dragged upright
            r = pygame.Rect(0, 0, CW, CH)
            r.center = TAIL_CENTER
        self.press = {"src": src, "card": g.top(src), "start": pos, "offset": (pos[0] - r.x, pos[1] - r.y),
                      "dragging": False, "pos": pos}
        return True

    def mouse_move(self, pos) -> bool:
        p = self.press
        p["pos"] = pos
        if not p["dragging"] and (abs(pos[0] - p["start"][0]) + abs(pos[1] - p["start"][1])) > 5:
            p["dragging"] = True
            self.hidden.add(p["card"])
            self.hint_mark = None
        return True

    def drag_rect(self) -> pygame.Rect:
        p = self.press
        return pygame.Rect(p["pos"][0] - p["offset"][0], p["pos"][1] - p["offset"][1], CW, CH)

    def mouse_up(self, pos) -> bool:
        p = self.press
        p["pos"] = pos
        rect = self.drag_rect()
        self.press = None
        src, c = p["src"], p["card"]
        if not p["dragging"]:
            last_src, last_t = self.last_click
            if last_src == src and self.t - last_t < DOUBLE_CLICK:
                self.last_click = (None, -10.0)
                self.auto_move(src)
            else:
                self.last_click = (src, self.t)
            return True
        self.hidden.discard(c)
        best, best_area = None, 0
        hit_any = False
        for ref in [("found", i) for i in range(8)] + [("rib", i) for i in range(N_RIBS)]:
            if ref == src:
                continue
            clip = rect.clip(self.drop_zone(ref))
            area = clip.w * clip.h
            if area <= 0:
                continue
            hit_any = True
            if self.game.can_move(src, ref) and area > best_area:
                best, best_area = ref, area
        if best is not None:
            self.do_move(src, best, from_pos=rect.topleft)
        else:
            back = self.top_rect(src)
            if src[0] == "tail":
                to, a1 = (back.centerx - CW // 2, back.centery - CH // 2), 90.0
            else:
                to, a1 = back.topleft, 0.0
            self.fly(c, rect.topleft, to, 0.0, a1, 0.2)
            if hit_any:
                self.app.audio.play("denied")
                self.say("illegal", theme.WARN, 1.5)
        return True

    # ------------------------------------------------------------ update
    def update(self, dt):
        super().update(dt)
        for b, key in self.tips.items():
            b.tooltip = tr(key)
        g = self.game
        self.undo_btn.enabled = bool(g.history) and not self.finished
        self.hint_btn.enabled = g.hints > 0 and not self.finished
        self.auto_btn.enabled = not self.finished
        if self.overlay is not None:
            self.overlay.update(dt)
        if self.confirm:
            self.confirm.update(dt)
        if not (self.overlay or self.confirm or self.finished):
            self.elapsed += dt
        for f in self.flights:
            f.t += dt
            if f.t >= f.dur:
                self.hidden.discard(f.card)
                if f.sound:
                    self.app.audio.play(f.sound)
        self.flights = [f for f in self.flights if f.t < f.dur]
        self.particles.update(dt)
        if self.msg_t > 0:
            self.msg_t -= dt
        if self.hint_t > 0:
            self.hint_t -= dt
            if self.hint_t <= 0:
                self.hint_mark = None
        if self.joker_flash > 0:
            self.joker_flash -= dt
        target = 1.0 if g.hints_full else g.hint_progress / HINT_EVERY
        self.fill_shown += (target - self.fill_shown) * min(1.0, dt * 6)
        if self.collecting and not self.overlay:
            self.collect_t -= dt
            if self.collect_t <= 0:
                moves = g.auto_moves()
                if moves:
                    self.do_move(moves[0].src, moves[0].dst)
                    self.collected += 1
                    self.collect_t = 0.11
                else:
                    self.end_collect()
        if g.won and not self.finished and not self.flights:
            self.collecting = False
            self.start_win()
        if self.win:
            self.win.update(dt)
            if self.win.done or self.win.t > 12:
                self.finish_win_animation()
        self.autosave_t += dt
        if self.dirty and self.autosave_t > 8 and not self.finished:
            self.autosave_t = 0
            self.save()

    # ------------------------------------------------------------ drawing
    def draw(self, surf):
        if self.win and self.win.trail is not None:
            self.win.draw(surf)
            return
        self.draw_table(surf)
        self.draw_hud(surf)
        self.draw_hint_panel(surf)
        for b in self.buttons:
            b.draw(surf)
        self.draw_hint_mark(surf)
        self.draw_cards_in_motion(surf)
        self.particles.draw(surf)
        self.draw_message(surf)
        if self.win:
            self.win.draw(surf)
            return
        if self.confirm:
            self.confirm.draw(surf)
        if self.overlay is not None:
            self.overlay.draw(surf)

    def slot(self, surf, rect, label: str | None = None, icon: str | None = None, alpha=150):
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (*theme.SLOT, alpha), s.get_rect(), border_radius=10)
        pygame.draw.rect(s, (*theme.SLOT_EDGE, 255), s.get_rect(), 3, border_radius=10)
        surf.blit(s, rect)
        if icon:
            img = image(icon, 40)
            surf.blit(img, img.get_rect(center=(rect.centerx, rect.centery - (10 if label else 0))))
        if label:
            text(surf, label, 26 if len(label) < 3 else 16, theme.SLOT_EDGE, "black",
                 center=(rect.centerx, rect.centery + (24 if icon else 0)))

    def blit_card(self, surf, c: int, rect, angle: float = 0.0, face_up=True, shadow=True):
        img = cards.face(c) if face_up else cards.back()
        if angle:
            img = cards.rotated(img, angle)
        r = img.get_rect(center=pygame.Rect(rect).center) if angle else pygame.Rect(rect)
        if shadow:
            surf.blit(cards.shadow(r.w, r.h), r.move(0, 3))
        surf.blit(img, r)

    def draw_table(self, surf):
        g = self.game
        # a soft "bone" behind the backbone
        bone = pygame.Surface((212, 524), pygame.SRCALPHA)
        pygame.draw.rect(bone, (255, 255, 255, 90), bone.get_rect(), border_radius=40)
        surf.blit(bone, (640 - 106, 186))
        if g.tail is None and not any(g.spine):
            text(surf, tr("spine_label"), 22, theme.SLOT_EDGE, "black", center=(640, 420))
        # foundations
        for i in range(8):
            r = self.found_rect(i)
            pile = [c for c in g.found[i] if c not in self.hidden and c not in self.launched]
            if pile:
                if len(pile) > 1:
                    self.blit_card(surf, pile[-2], r, shadow=False)
                self.blit_card(surf, pile[-1], r)
            else:
                self.slot(surf, r, "A")
        # stock
        sr = self.stock_rect()
        if g.stock:
            layers = min(4, (len(g.stock) + 9) // 10)
            for k in range(layers):
                surf.blit(cards.back(), sr.move(-k * 2, -k * 2))
            top = sr.move(-(layers - 1) * 2, -(layers - 1) * 2)
            pill = pygame.Rect(0, 0, 38, 22)
            pill.bottomright = (top.right - 4, top.bottom - 4)
            pygame.draw.rect(surf, theme.WHITE, pill, border_radius=11)
            text(surf, str(len(g.stock)), 16, theme.TEXT, "black", center=(pill.centerx, pill.centery + 1))
        elif g.can_redeal():
            self.slot(surf, sr, f"{tr('redeal_label')} ({g.passes_left})", "icons/stock.png", alpha=210)
        else:
            self.slot(surf, sr, tr("stock_empty"), None, alpha=90)
        # waste (last three, fanned)
        for c, r in zip(g.waste[-3:], self.waste_rects()):
            if c not in self.hidden:
                self.blit_card(surf, c, r)
        # backbone columns, then the tailbone across their foot
        for k in (0, 1):
            col = g.spine[k]
            for c, r in zip(col, self.spine_rects(k)):
                if c not in self.hidden:
                    self.blit_card(surf, c, r)
            if col and g.tail is None and col[-1] not in self.hidden:
                r = self.spine_rects(k)[-1]
                glow = 0.5 + 0.5 * math.sin(self.t * 3)
                pygame.draw.rect(surf, mix(theme.SPINE_GLOW, theme.WHITE, glow * 0.4), r.inflate(6, 6), 3,
                                 border_radius=11)
        if g.tail is not None and g.tail not in self.hidden:
            self.blit_card(surf, g.tail, self.tail_rect(), angle=90.0)
        # ribs
        for i in range(N_RIBS):
            pile = g.ribs[i]
            rects = self.rib_rects(i)
            if not pile:
                self.slot(surf, rects[0], None, "icons/snowflake.png", alpha=110)
                continue
            for c, r in zip(pile, rects):
                if c not in self.hidden:
                    self.blit_card(surf, c, r)

    def draw_cards_in_motion(self, surf):
        for f in self.flights:
            x, y, a = f.pos
            self.blit_card(surf, f.card, (int(x), int(y), CW, CH), angle=a, face_up=f.face_up)
        if self.press and self.press["dragging"]:
            r = self.drag_rect()
            surf.blit(cards.shadow(CW, CH, 90), r.move(6, 10))
            surf.blit(cards.face(self.press["card"]), r)

    def draw_hud(self, surf):
        g = self.game
        col = theme.BTN_MINT if g.difficulty == "easy" else theme.BTN_PINK
        name = diff_name(g.difficulty)
        pw = font(22, "black").size(name)[0] + 28
        pill = pygame.Rect(66, 12, pw, 36)
        pygame.draw.rect(surf, col[1], pill.move(0, 3), border_radius=18)
        pygame.draw.rect(surf, col[0], pill, border_radius=18)
        text(surf, name, 22, theme.WHITE, "black", center=(pill.centerx, pill.centery + 2), outline=col[1])
        parts = [tr("hud_time", t=fmt_time(self.elapsed)), tr("hud_moves", n=g.moves),
                 tr("hud_pass", a=g.passes, b=g.max_passes), tr("hud_home", n=g.foundation_count)]
        x = pill.right + 16
        for i, p in enumerate(parts):
            c = theme.WARN if (i == 2 and g.passes == g.max_passes) else theme.TEXT
            r = text(surf, p, 20, c, "bold", midleft=(x, 32))
            x = r.right + 16

    def draw_hint_panel(self, surf):
        g = self.game
        hp = HINT_PANEL
        card(surf, hp, radius=18, shadow=4)
        # the Joker-Tux card fills with colour from the bottom as the next hint approaches
        jr = pygame.Rect(hp.x + 12, hp.y + 10, 74, 104)
        frac = max(0.0, min(1.0, self.fill_shown))
        surf.blit(cards.joker(jr.w, jr.h, gray=True), jr)
        fill_h = int(round(jr.h * frac))
        if fill_h > 0:
            area = pygame.Rect(0, jr.h - fill_h, jr.w, fill_h)
            surf.blit(cards.joker(jr.w, jr.h), (jr.x, jr.y + jr.h - fill_h), area)
            if frac < 0.995:
                y = jr.y + jr.h - fill_h
                wave = [(jr.x + 3 + x, y + math.sin(self.t * 5 + x / 7) * 2) for x in range(0, jr.w - 5, 3)]
                pygame.draw.lines(surf, (255, 200, 40), False, wave, 3)
        if g.hints_full:
            pulse = 0.5 + 0.5 * math.sin(self.t * 2.5)
            pygame.draw.rect(surf, mix((255, 214, 10), theme.WHITE, 0.5 * pulse), jr.inflate(6, 6), 3,
                             border_radius=10)
        if self.joker_flash > 0:
            k = min(1.0, self.joker_flash)
            gr = jr.inflate(24, 24)
            glow = pygame.Surface(gr.size, pygame.SRCALPHA)
            pygame.draw.rect(glow, (255, 230, 90, int(150 * k)), glow.get_rect(), border_radius=16)
            surf.blit(glow, gr)
        # hints left as little bulbs
        x0 = hp.x + 102
        for i in range(g.hint_max):
            img = image("icons/bulb.png", 24)
            if i >= g.hints:
                img = img.copy()
                img.fill((255, 255, 255, 70), special_flags=pygame.BLEND_RGBA_MULT)
            surf.blit(img, (x0 + i * 26, hp.y + 70))
        text(surf, tr("hint_left", n=g.hints, m=g.hint_max), 16, theme.TEXT_SOFT, "bold",
             midleft=(x0 + g.hint_max * 26 + 4, hp.y + 83))
        msg = tr("hint_full") if g.hints_full else tr("hint_next", p=g.hint_progress)
        text(surf, msg, 17, theme.TEXT, "bold", midleft=(x0, hp.y + 109))
        if pygame.mouse.get_focused() and jr.collidepoint(pygame.mouse.get_pos()):
            tip = tr("tip_joker", m=g.hint_max)
            f = font(17, "bold")
            r = pygame.Rect(0, 0, f.size(tip)[0] + 20, 28)
            r.topleft = (jr.x, hp.bottom + 6)
            r.clamp_ip(surf.get_rect())
            pygame.draw.rect(surf, theme.TEXT, r, border_radius=10)
            text(surf, tip, 17, theme.WHITE, "bold", center=(r.centerx, r.centery + 1))

    def draw_hint_mark(self, surf):
        h = self.hint_mark
        if h is None:
            return
        pulse = 0.5 + 0.5 * math.sin(self.t * 7)
        glow = mix(theme.HINT_GLOW, theme.WHITE, pulse * 0.5)
        if h.kind in ("draw", "redeal"):
            pygame.draw.rect(surf, glow, self.stock_rect().inflate(14, 14), 5, border_radius=14)
            return
        m = h.move
        if self.game.top(m.src) is None:
            return
        a = self.top_rect(m.src)
        b = self.top_rect(m.dst, after_add=True) if m.dst[0] == "rib" else self.top_rect(m.dst)
        pygame.draw.rect(surf, glow, a.inflate(14, 14), 5, border_radius=14)
        pygame.draw.rect(surf, mix(theme.DROP_OK, theme.WHITE, pulse * 0.4), b.inflate(14, 14), 5, border_radius=14)
        # dotted arc from the card to its target
        (x0, y0), (x1, y1) = a.center, b.center
        mx, my = (x0 + x1) / 2, min(y0, y1) - 60
        n = 18
        for i in range(n + 1):
            if (i + int(self.t * 10)) % 3 == 0:
                continue
            t = i / n
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
            pygame.draw.circle(surf, theme.WHITE, (int(x), int(y)), 7)
            pygame.draw.circle(surf, (255, 170, 40), (int(x), int(y)), 5)

    def draw_message(self, surf):
        if self.msg_t <= 0 or not self.msg:
            return
        msg, color = self.msg
        w = font(21, "bold").size(msg)[0] + 36
        r = pygame.Rect(0, 0, w, 34)
        r.center = (W // 2, H - 20)
        a = int(255 * min(1.0, self.msg_t * 3))
        s = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, min(235, a)), s.get_rect(), border_radius=17)
        pygame.draw.rect(s, (*theme.CARD_BORDER, a), s.get_rect(), 3, border_radius=17)
        surf.blit(s, r)
        text(surf, msg, 21, color, "bold", center=(r.centerx, r.centery + 1))


# ===================================================================== overlays
class Overlay:
    def __init__(self, app, play: PlayScene):
        self.app = app
        self.play = play
        self.buttons: list[Button] = []
        self.t = 0.0

    def handle(self, event):
        for b in self.buttons:
            if b.handle(event):
                return True
        return True

    def update(self, dt):
        self.t += dt
        for b in self.buttons:
            b.update(dt)

    def veil(self, surf, alpha=150):
        v = pygame.Surface((W, H), pygame.SRCALPHA)
        v.fill((70, 50, 110, alpha))
        surf.blit(v, (0, 0))


class PauseOverlay(Overlay):
    def __init__(self, app, play):
        super().__init__(app, play)
        x = W // 2 - 160
        self.buttons = [
            Button((x, 236, 320, 58), tr("continue"), theme.BTN_MINT, action=self.close),
            Button((x, 304, 320, 58), tr("new_game"), theme.BTN_ORANGE, icon="icons/cards.png", action=self.new),
            Button((x, 372, 320, 58), tr("settings"), theme.BTN_PURPLE, icon="icons/gear.png",
                   action=lambda: app.goto(SettingsScene(app, play))),
            Button((x, 440, 320, 58), tr("howto"), theme.BTN_BLUE, icon="icons/question.png",
                   action=lambda: app.goto(HelpScene(app, play))),
            Button((x, 508, 320, 58), tr("menu"), theme.BTN_PINK, icon="icons/home.png", action=self.to_menu),
        ]
        self.nav = MenuNav(self.buttons)

    def close(self):
        self.play.overlay = None

    def new(self):
        self.play.overlay = None
        self.play.ask_new()

    def to_menu(self):
        self.play.overlay = None
        self.play.leave_to_menu()

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self.close()
            return True
        if self.nav.handle(event):
            return True
        return super().handle(event)

    def draw(self, surf):
        self.veil(surf)
        card(surf, (W // 2 - 220, 140, 440, 450), radius=30)
        rainbow_title(surf, tr("paused"), 54, (W // 2, 190), self.t, wave=3)
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)


class ResultOverlay(Overlay):
    """All 104 cards home."""

    def __init__(self, app, play):
        super().__init__(app, play)
        self.particles = Particles()
        for i in range(3):
            self.particles.confetti(W // 2 + (i - 1) * 260, 230, 60)
        g = play.game
        x = W // 2
        self.buttons = [
            Button((x - 300, 556, 280, 62), tr("menu"), theme.BTN_PURPLE, icon="icons/home.png",
                   action=lambda: app.goto(MenuScene(app))),
            Button((x + 20, 556, 280, 62), tr("new_game"), theme.BTN_PINK, icon="icons/cards.png",
                   action=lambda: app.new_game(g.difficulty)),
        ]
        self.nav = MenuNav(self.buttons, default=1)

    def update(self, dt):
        super().update(dt)
        self.particles.update(dt)
        if random.random() < dt * 8:
            self.particles.rain(random.uniform(0, W))

    def handle(self, event):
        if self.nav.handle(event):
            return True
        return super().handle(event)

    def draw(self, surf):
        g = self.play.game
        self.veil(surf, 120)
        box = pygame.Rect(W // 2 - 380, 100, 760, 550)
        card(surf, box, radius=32)
        rainbow_title(surf, tr("won_title"), 70, (W // 2, 162), self.t, wave=4)
        text(surf, tr("won_text"), 24, theme.TEXT, "bold", center=(W // 2, 232))
        img = image("penguins/penguin_crown.png", 160)
        surf.blit(img, img.get_rect(center=(box.x + 110, 400 + math.sin(self.t * 3) * 6)))
        jk = pygame.transform.rotate(cards.joker(84, 118), -10)
        surf.blit(jk, jk.get_rect(center=(box.right - 110, 400 + math.sin(self.t * 3 + 1) * 6)))
        rows = [tr("res_time", t=fmt_time(self.play.elapsed)), tr("res_moves", n=g.moves, u=g.undos),
                tr("res_hints", n=g.hints_used)]
        for i, r in enumerate(rows):
            text(surf, r, 26, theme.TEXT, "bold", center=(W // 2, 296 + i * 44))
        y = 440
        for key in ("best_time", "best_moves"):
            if self.play.result.get(key):
                text(surf, tr(key), 24, (255, 140, 60), "black", center=(W // 2, y))
                y += 34
        text(surf, diff_name(g.difficulty), 20, theme.TEXT_SOFT, "bold", center=(W // 2, 522))
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)
        self.particles.draw(surf)


class StuckOverlay(Overlay):
    def __init__(self, app, play):
        super().__init__(app, play)
        x = W // 2
        self.buttons = [
            Button((x - 330, 500, 200, 60), tr("undo"), theme.BTN_BLUE, icon="icons/undo.png", action=self.undo),
            Button((x - 110, 500, 220, 60), tr("new_game"), theme.BTN_ORANGE, icon="icons/cards.png",
                   action=self.new),
            Button((x + 130, 500, 200, 60), tr("menu"), theme.BTN_PURPLE, icon="icons/home.png", action=self.menu),
        ]
        self.nav = MenuNav(self.buttons, default=1)

    def undo(self):
        self.play.undo()

    def new(self):
        self.play.record_loss()
        self.app.new_game(self.play.game.difficulty)

    def menu(self):
        self.play.record_loss()
        self.app.goto(MenuScene(self.app))

    def handle(self, event):
        if event.type == pygame.KEYDOWN and (event.key in (pygame.K_u, pygame.K_BACKSPACE) or
                                             (event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL)):
            self.undo()
            return True
        if self.nav.handle(event):
            return True
        return super().handle(event)

    def draw(self, surf):
        self.veil(surf)
        box = pygame.Rect(W // 2 - 380, 150, 760, 440)
        card(surf, box, radius=30)
        rainbow_title(surf, tr("stuck_title"), 60, (W // 2, 205), self.t, wave=3)
        f = font(24, "bold")
        y = 276
        for line in wrap(tr("stuck_text"), f, box.w - 280):
            text(surf, line, 24, theme.TEXT, "bold", center=(W // 2 + 80, y))
            y += 32
        text(surf, tr("stuck_home", n=self.play.game.foundation_count), 24, (255, 140, 60), "black",
             center=(W // 2 + 80, y + 20))
        img = image("penguins/penguin_sad.png", 150)
        surf.blit(img, img.get_rect(center=(box.x + 120, 350)))
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)


# ===================================================================== other scenes
class StatsScene(Scene):
    def __init__(self, app, back=None):
        super().__init__(app)
        self.back = back
        self.buttons = [Button((W // 2 - 130, H - 86, 260, 62), tr("back"), theme.BTN_PINK, action=self.leave)]

    def leave(self):
        self.app.goto(self.back if isinstance(self.back, Scene) else MenuScene(self.app))

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.leave()
            return True
        return super().handle(event)

    def draw(self, surf):
        rainbow_title(surf, tr("stats_title"), 60, (W // 2, 54), self.t, wave=3)
        store = self.app.store
        for k, d in enumerate(("easy", "hard")):
            st = store.stats(d)
            x = 50 + k * 400
            card(surf, (x, 104, 380, 500), radius=28)
            col = theme.BTN_MINT[1] if d == "easy" else theme.BTN_PINK[1]
            text(surf, diff_name(d), 32, col, "black", center=(x + 190, 140))
            rate = f"{round(100 * st['won'] / st['played'])} %" if st["played"] else "–"
            rows = [("st_played", st["played"]), ("st_won", st["won"]), ("st_rate", rate),
                    ("st_streak", st["best_streak"]),
                    ("st_best_time", fmt_time(st["best_time"]) if st["best_time"] is not None else "–"),
                    ("st_best_moves", st["best_moves"] if st["best_moves"] is not None else "–"),
                    ("st_hints", st["hints_used"]), ("st_cards", st["cards_home"])]
            for i, (key, v) in enumerate(rows):
                y = 190 + i * 50
                if i < len(rows) - 1:
                    pygame.draw.line(surf, theme.CARD_BORDER, (x + 20, y + 25), (x + 360, y + 25), 2)
                text(surf, tr(key), 21, theme.TEXT, "bold", midleft=(x + 24, y))
                text(surf, str(v), 25, theme.TEXT, "black", midright=(x + 356, y))
        x = 850
        card(surf, (x, 104, 380, 500), radius=28)
        text(surf, tr("recent"), 28, theme.TEXT, "black", center=(x + 190, 140))
        rec = store.data.get("recent", [])
        if not rec:
            text(surf, tr("no_wins"), 21, theme.TEXT_SOFT, "medium", center=(x + 190, 300))
            img = image("penguins/penguin_happy.png", 130)
            surf.blit(img, img.get_rect(center=(x + 190, 440)))
        for i, e in enumerate(rec[:10]):
            y = 186 + i * 40
            text(surf, f"{i + 1}.", 19, theme.TEXT_SOFT, "black", midright=(x + 40, y))
            text(surf, tr("recent_line", d=diff_name(e.get("diff", "easy")), t=fmt_time(e.get("seconds", 0)),
                          m=e.get("moves", 0), h=e.get("hints", 0)), 18, theme.TEXT, "bold", midleft=(x + 50, y))
        super().draw(surf)


class HelpScene(Scene):
    music = None
    LEFT = [("h_goal", "h_goal_t"), ("h_spine", "h_spine_t"), ("h_ribs", "h_ribs_t"), ("h_stock", "h_stock_t")]
    RIGHT = [("h_hints", "h_hints_t"), ("h_mouse", "h_mouse_t"), ("h_keys", "h_keys_t")]

    def __init__(self, app, back: Scene | None = None):
        super().__init__(app)
        self.back = back
        self.buttons = [Button((W // 2 - 120, H - 66, 240, 54), tr("ok"), theme.BTN_MINT, action=self.leave)]

    def leave(self):
        self.app.goto(self.back or MenuScene(self.app))

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.leave()
            return True
        return super().handle(event)

    def _column(self, surf, items, x, w, y, start_color=0):
        f = font(18, "medium")
        colors = theme.TITLE_COLORS
        for i, (head, body) in enumerate(items):
            col = colors[(i + start_color) % len(colors)]
            pygame.draw.circle(surf, col, (x + 10, y + 12), 10)
            text(surf, tr(head), 22, col, "black", midleft=(x + 30, y + 12))
            lines = wrap(tr(body), f, w - 30)
            for j, line in enumerate(lines[:6]):
                text(surf, line, 18, theme.TEXT, "medium", midleft=(x + 30, y + 35 + j * 20))
            y += 44 + 20 * min(6, len(lines))
        return y

    def draw(self, surf):
        rainbow_title(surf, tr("help_title"), 56, (W // 2, 44), self.t, wave=3)
        card(surf, (30, 82, W - 60, 566), radius=28)
        self._column(surf, self.LEFT, 54, 580, 98)
        self._column(surf, self.RIGHT, 670, 450, 98, 4)
        jk = cards.joker(70, 98)
        surf.blit(pygame.transform.rotate(jk, -8), (W - 140, 100))
        text(surf, tr("h_credit"), 15, theme.TEXT_SOFT, "bold", center=(W // 2, 632))
        super().draw(surf)


class SettingsScene(Scene):
    """Music / effects volume + mute, language, fullscreen, animations, auto-collect."""
    music = None

    def __init__(self, app, back: Scene | None = None):
        super().__init__(app)
        self.back = back
        self.build()

    def build(self):
        app = self.app
        a = app.audio
        x0 = 460
        self.music_slider = Slider((x0, 180, 400, 18), a.music_volume, theme.BTN_MINT, self._music_vol)
        self.sfx_slider = Slider((x0, 258, 400, 18), a.sfx_volume, theme.BTN_BLUE, self._sfx_vol)
        self.sliders = [self.music_slider, self.sfx_slider]
        self.music_btn = IconButton((930, 189), "icons/music.png", theme.BTN_MINT, app.toggle_music, 54, "M")
        self.sfx_btn = IconButton((930, 267), "icons/speaker.png", theme.BTN_BLUE, app.toggle_sfx, 54, "S")
        bx, bw = W // 2 - 270, 540
        self.lang_btn = Button((bx, 316, bw, 50), "", theme.BTN_ORANGE, icon="icons/globe.png", size=24,
                               action=self._lang)
        self.fs_btn = Button((bx, 376, bw, 50), "", theme.BTN_PURPLE, size=24, action=app.toggle_fullscreen)
        self.an_btn = Button((bx, 436, bw, 50), "", theme.BTN_YELLOW, size=24, action=lambda: self._flip("animations"))
        self.ac_btn = Button((bx, 496, bw, 50), "", theme.BTN_MINT, icon="icons/wand.png", size=22,
                             action=lambda: self._flip("auto_collect"))
        self.buttons = [self.music_btn, self.sfx_btn, self.lang_btn, self.fs_btn, self.an_btn, self.ac_btn,
                        Button((W // 2 - 110, H - 86, 220, 52), tr("done"), theme.BTN_PINK, action=self.leave)]
        self.sound_btns = []

    def _music_vol(self, v):
        self.app.audio.set_music_volume(v)
        self.app.store.save()

    def _sfx_vol(self, v):
        self.app.audio.set_sfx_volume(v)
        self.app.audio.play("found")
        self.app.store.save()

    def _flip(self, key):
        s = self.app.store.settings
        s[key] = not s.get(key, True)
        self.app.store.save()

    def _lang(self):
        s = self.app.store.settings
        s["lang"] = "en" if s.get("lang", "hu") == "hu" else "hu"
        set_lang(s["lang"])
        self.app.store.save()
        self.build()
        if self.back:
            self.back.on_language()
            if isinstance(self.back, PlayScene) and isinstance(self.back.overlay, PauseOverlay):
                self.back.overlay = PauseOverlay(self.app, self.back)

    def leave(self):
        self.app.store.save()
        self.app.goto(self.back or MenuScene(self.app))

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.leave()
            return True
        for sl in self.sliders:
            if sl.handle(event):
                return True
        return super().handle(event)

    def update(self, dt):
        super().update(dt)
        a, st = self.app.audio, self.app.store.settings
        self.music_slider.value = a.music_volume
        self.sfx_slider.value = a.sfx_volume
        self.music_btn.icon = "icons/music_off.png" if a.music_muted else "icons/music.png"
        self.music_btn.colors = theme.BTN_GREY if a.music_muted else theme.BTN_MINT
        self.sfx_btn.icon = "icons/speaker_off.png" if a.sfx_muted else "icons/speaker.png"
        self.sfx_btn.colors = theme.BTN_GREY if a.sfx_muted else theme.BTN_BLUE
        self.lang_btn.label = tr("language")

        def onoff(k, default):
            return tr("on") if st.get(k, default) else tr("off")
        self.fs_btn.label = tr("fullscreen", v=onoff("fullscreen", False))
        self.fs_btn.colors = theme.BTN_PURPLE if st.get("fullscreen") else theme.BTN_GREY
        self.an_btn.label = tr("animations", v=onoff("animations", True))
        self.an_btn.colors = theme.BTN_YELLOW if st.get("animations", True) else theme.BTN_GREY
        self.ac_btn.label = tr("auto_collect", v=onoff("auto_collect", True))
        self.ac_btn.colors = theme.BTN_MINT if st.get("auto_collect", True) else theme.BTN_GREY

    def draw(self, surf):
        rainbow_title(surf, tr("settings"), 60, (W // 2, 56), self.t, wave=3)
        card(surf, (200, 112, W - 400, 512), radius=30)
        a = self.app.audio
        for label, sl, muted, y in ((tr("music"), self.music_slider, a.music_muted, 189),
                                    (tr("sfx"), self.sfx_slider, a.sfx_muted, 267)):
            text(surf, label, 30, theme.TEXT, "black", midleft=(250, y))
            sl.draw(surf, dim=muted)
            pct = tr("muted") if muted else f"{int(round(sl.value * 100))} %"
            text(surf, pct, 19, theme.TEXT_SOFT, "medium", center=(sl.rect.centerx, y + 28))
        if not a.available:
            text(surf, tr("no_audio"), 20, theme.WRONG, "bold", center=(W // 2, 140))
        super().draw(surf)
        text(surf, tr("keys_settings"), 18, theme.TEXT_SOFT, "medium", center=(W // 2, H - 11))


# ======================================================================= app
class App:
    def __init__(self, headless: bool = False, fullscreen: bool | None = None, audio: bool = True):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("TuxBone")
        try:
            pygame.display.set_icon(pygame.image.load(str(icon_path())))
        except pygame.error:
            pass
        self.store = Store()
        set_lang(self.store.settings.get("lang", "hu"))
        self.audio = Audio(self.store.settings, enable=audio)
        Button.on_hover = lambda: self.audio.play("hover")
        Button.on_click = lambda: self.audio.play("click")
        fs = self.store.settings.get("fullscreen", False) if fullscreen is None else fullscreen
        self.screen = self._set_mode(fs)
        self.clock = pygame.time.Clock()
        self.snow = Snow(18)
        self.scene: Scene = MenuScene(self)
        self.audio.play_music(self.scene.music)
        self.running = True

    def _set_mode(self, fullscreen: bool):
        flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE)
        try:
            return pygame.display.set_mode((W, H), flags)
        except pygame.error:
            return pygame.display.set_mode((W, H))

    # ------------------------------------------------------------ flow
    def goto(self, scene: Scene):
        self.scene = scene
        if scene.music:
            self.audio.play_music(scene.music)

    def new_game(self, diff: str, seed: int | None = None):
        if diff not in DIFFICULTIES:
            diff = "easy"
        self.store.settings["difficulty"] = diff
        game = Game(diff, seed)
        self.store.save_game(game.to_dict(), 0.0)
        self.goto(PlayScene(self, game))

    def continue_game(self):
        cur = self.store.current()
        if not cur:
            return
        try:
            game = Game.from_dict(cur)
        except (KeyError, TypeError, ValueError):
            self.store.save_game(None)
            self.goto(MenuScene(self))
            return
        play = PlayScene(self, game, cur.get("elapsed", 0.0))
        self.goto(play)
        play.check_end()

    def abandon_saved(self):
        """A saved game with moves is given up (counted as a loss) before a new one starts."""
        cur = self.store.current()
        if not cur:
            return
        if cur.get("moves", 0) > 0:
            n = sum(len(f) for f in cur.get("found", []))
            self.store.record(cur.get("difficulty", "easy"), False, float(cur.get("elapsed", 0.0)),
                              int(cur.get("moves", 0)), int(cur.get("hints_used", 0)), n)
        else:
            self.store.save_game(None)

    def toggle_music(self):
        self.audio.toggle_music()
        self.store.save()

    def toggle_sfx(self):
        self.audio.toggle_sfx()
        self.store.save()

    def toggle_fullscreen(self):
        s = self.store.settings
        s["fullscreen"] = not s.get("fullscreen", False)
        self.store.save()
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            self.screen = self._set_mode(s["fullscreen"])

    def quit(self):
        self.running = False

    def save_running_game(self):
        scene = self.scene
        if isinstance(scene, (SettingsScene, HelpScene)) and isinstance(scene.back, PlayScene):
            scene = scene.back
        if isinstance(scene, PlayScene):
            scene.save()

    # ------------------------------------------------------------ loop
    def step(self, dt: float, events=()):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                self.toggle_music()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_s and not event.mod & pygame.KMOD_CTRL:
                self.toggle_sfx()
            else:
                self.scene.handle(event)
        self.audio.update(dt)
        self.snow.update(dt)
        self.scene.update(dt)
        draw_background(self.screen, self.snow)
        self.scene.draw(self.screen)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(theme.FPS) / 1000.0, 0.1)
            self.step(dt, pygame.event.get())
            pygame.display.flip()
        self.save_running_game()
        self.store.save()
        self.audio.shutdown()
        pygame.quit()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tuxbone", description="TuxBone – pingvines gerinc-pasziánsz (Backbone)")
    parser.add_argument("--fullscreen", action="store_true", help="teljes képernyő / fullscreen")
    parser.add_argument("--mute", action="store_true", help="hang nélkül (nem nyitja meg a hangeszközt) / no audio")
    parser.add_argument("--lang", choices=("hu", "en"), help="nyelv / language")
    parser.add_argument("--version", action="version", version=f"TuxBone {__version__}")
    args = parser.parse_args(argv)
    app = App(fullscreen=True if args.fullscreen else None, audio=not args.mute)
    if args.lang:
        app.store.settings["lang"] = args.lang
        set_lang(args.lang)
        app.scene = MenuScene(app)
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
