#!/usr/bin/env python3
"""Render screenshots of the main screens headlessly (SDL dummy driver).

    python3 tools/screenshots.py [OUTPUT_DIR]      (default: ./screenshots)
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
os.environ["TUXBONE_DATA_DIR"] = tempfile.mkdtemp(prefix="tuxbone-shots-")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from tuxbone import app as A  # noqa: E402
from tuxbone.i18n import set_lang  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "screenshots")
OUT.mkdir(parents=True, exist_ok=True)
app = A.App(headless=True)


def run(seconds, events=()):
    events = list(events)
    for i in range(max(1, int(seconds * 60))):
        app.step(1 / 60, events if i == 0 else ())


def shot(name):
    pygame.image.save(app.screen, str(OUT / f"{name}.png"))
    print("saved", name)


def motion(pos):
    return [pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0))]


def lang(code):
    app.store.settings["lang"] = code
    set_lang(code)


def play_until(play, foundation=None, moves=None, stop_when_stock_empty=False):
    """Advance the game with the built-in hint logic (no animations) until a condition is met."""
    g = play.game
    for _ in range(5000):
        if foundation is not None and g.foundation_count >= foundation:
            break
        if moves is not None and g.moves >= moves:
            break
        h = g.best_hint()
        if h.kind == "move":
            g.move(h.move.src, h.move.dst)
        elif h.kind in ("draw", "redeal"):
            g.draw()
        else:
            break


# ---------------------------------------------------------------- Hungarian
lang("hu")
app.store.record("easy", True, 612.0, 318, 2, 104)
app.store.record("easy", True, 540.0, 301, 0, 104)
app.store.record("hard", False, 400.0, 250, 1, 61)
app.store.record("hard", True, 905.0, 344, 2, 104)
app.goto(A.MenuScene(app))
run(2.6)
menu = app.scene
run(0.3, motion(menu.diff_btns["easy"].rect.center))
shot("01_menu_hu")

app.new_game("easy", seed=7)
run(1.0, motion((W := A.W, 0)))
shot("02_start_easy_hu")

play = app.scene
play_until(play, foundation=17)
play.game.hints = 3                     # two hints used so far: the Joker-Tux is refilling
play.game.hints_used = 2
play.fill_shown = 0.0
run(1.6)
shot("03_jokertux_filling_hu")

play.use_hint()
run(0.6)
shot("04_midgame_hint_hu")

# drag in progress
g = play.game
src = next((s for s in g.sources() if s[0] in ("waste", "rib")), None)
if src:
    a = play.top_rect(src).center
    b = (a[0] + 60, a[1] + 90)
    run(0.05, [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=a, button=1)])
    run(0.05, [pygame.event.Event(pygame.MOUSEMOTION, pos=b, rel=(0, 0), buttons=(1, 0, 0))])
    shot("05_drag_hu")
    run(0.3, [pygame.event.Event(pygame.MOUSEBUTTONUP, pos=a, button=1)])
    run(0.5)

play.ask_new()
run(0.6)
shot("06_new_game_confirm_hu")
play.cancel_confirm()

# the joker-tux just filled up: +1 hint
g.hints = 2
play_until(play, foundation=(g.foundation_count // 10 + 1) * 10 - 1)
h = g.best_hint()
for _ in range(200):
    fm = g.auto_moves()
    if fm:
        play.do_move(fm[0].src, fm[0].dst)
        break
    h = g.best_hint()
    if h.kind == "move":
        g.move(h.move.src, h.move.dst)
    else:
        g.draw()
run(0.35)
shot("07_hint_gained_hu")

# win: finish the game, show the bouncing cascade and the result card
play_until(play)
run(0.4)
for _ in range(600):
    if play.finished:
        break
    run(0.1)
run(2.4)
shot("08_win_cascade_hu")
run(0.1, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ")])
run(1.2)
shot("09_win_result_hu")

app.goto(A.HelpScene(app, A.MenuScene(app)))
run(0.5)
shot("10_help_hu")

# stuck
app.new_game("hard", seed=4)
play = app.scene
play_until(play)
play._stuck_key = None
play.check_end()
run(0.8)
if isinstance(play.overlay, A.StuckOverlay):
    shot("11_stuck_hu")

# ------------------------------------------------------------------ English
lang("en")
app.goto(A.MenuScene(app))
run(1.0)
shot("12_menu_en")
app.new_game("hard", seed=21)
play = app.scene
play_until(play, foundation=14)
play.game.hints = 1
play.game.hints_used = 1
play.fill_shown = 0.0
run(1.4)
play.use_hint()
run(0.5)
shot("13_midgame_hint_hard_en")
play.pause()
run(0.5)
shot("14_pause_en")
play.overlay = None
app.goto(A.StatsScene(app, A.MenuScene(app)))
run(0.5)
shot("15_stats_en")
app.goto(A.SettingsScene(app, A.MenuScene(app)))
run(0.5)
shot("16_settings_en")
app.goto(A.HelpScene(app, A.MenuScene(app)))
run(0.5)
shot("17_help_en")
