"""Headless tests of the pygame front end (menu, table interaction, hints, results)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from tuxbone import app as A  # noqa: E402
from tuxbone import cards  # noqa: E402
from tuxbone.backbone import Game  # noqa: E402
from tuxbone.i18n import S, rank_label, set_lang  # noqa: E402


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("TUXBONE_DATA_DIR", str(tmp_path))
    a = A.App(headless=True, audio=False)
    yield a
    set_lang("hu")       # (pygame is not quit: cached fonts must stay valid between tests)


def run(app, seconds, events=()):
    events = list(events)
    for k in range(max(1, int(seconds * 60))):
        app.step(1 / 60, events if k == 0 else ())


def click(pos, button=1):
    return [pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=button)]


def drag(a, b):
    mid = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)
    return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=a, button=1),
            pygame.event.Event(pygame.MOUSEMOTION, pos=mid, rel=(0, 0), buttons=(1, 0, 0)),
            pygame.event.Event(pygame.MOUSEMOTION, pos=b, rel=(0, 0), buttons=(1, 0, 0)),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=b, button=1)]


def key(k, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode="")


def card_id(r, s, deck=0):
    return deck * 52 + s * 13 + (r - 1)


def table(app, diff="easy", seed=5):
    app.new_game(diff, seed)
    run(app, 0.1)
    return app.scene


def test_all_strings_have_both_languages():
    for k, pair in S.items():
        assert len(pair) == 2 and all(pair), k


def test_rules_texts_mention_passes_and_hints():
    assert "3-szor" in S["h_stock_t"][0] and "2-szer" in S["h_stock_t"][0]
    assert "3 times" in S["h_stock_t"][1] and "2 times" in S["h_stock_t"][1]
    assert "max. 5" in S["h_hints_t"][0] and "max. 2" in S["h_hints_t"][0]
    assert "10." in S["h_hints_t"][0] and "10th" in S["h_hints_t"][1]


def test_rank_letters_follow_language():
    set_lang("hu")
    assert [rank_label(r) for r in (1, 11, 12, 13)] == ["A", "B", "D", "K"]
    set_lang("en")
    assert [rank_label(r) for r in (1, 11, 12, 13)] == ["A", "J", "Q", "K"]
    set_lang("hu")


def test_card_images(app):
    for c in range(104):
        assert cards.face(c).get_size() == (80, 112)
    assert cards.back().get_size() == (80, 112)
    assert cards.joker(74, 104, gray=True).get_size() == (74, 104)


def test_every_scene_draws(app):
    menu = A.MenuScene(app)
    for lang in ("hu", "en"):
        set_lang(lang)
        for scene in (A.MenuScene(app), A.HelpScene(app, menu), A.SettingsScene(app, menu), A.StatsScene(app, menu)):
            app.goto(scene)
            run(app, 0.2)
        play = table(app, "hard", 3)
        play.overlay = A.PauseOverlay(app, play)
        run(app, 0.2)
        play.overlay = A.StuckOverlay(app, play)
        run(app, 0.2)
        play.overlay = A.ResultOverlay(app, play)
        run(app, 0.2)


def test_menu_starts_easy_game_by_click(app):
    menu = app.scene
    b = menu.diff_btns["easy"]
    run(app, 0.1, click(b.rect.center))
    assert isinstance(app.scene, A.PlayScene)
    g = app.scene.game
    assert g.difficulty == "easy" and g.max_passes == 3 and g.hints == 5
    assert app.store.current() is not None


def test_stock_click_space_and_redeal(app):
    play = table(app, "hard", 7)
    g = play.game
    run(app, 0.3, click(play.stock_rect().center))
    assert len(g.waste) == 1 and g.moves == 1
    run(app, 0.3, [key(pygame.K_SPACE)])
    assert len(g.waste) == 2
    while g.stock:
        g.draw()
    run(app, 0.1, click(play.stock_rect().center))
    assert g.passes == 2 and g.waste == []
    while g.stock:
        g.draw()
    run(app, 0.1, click(play.stock_rect().center))          # hard: no third pass
    assert g.passes == 2 and g.stock == []


def test_drag_and_drop_legal_and_illegal(app):
    play = table(app, "easy", 5)
    g = play.game
    g.ribs[0] = [card_id(9, 0)]
    g.ribs[1] = [card_id(8, 0)]
    g.ribs[2] = [card_id(3, 2)]
    a = play.top_rect(("rib", 1)).center
    b = play.top_rect(("rib", 0)).center
    run(app, 0.4, drag(a, b))
    assert g.ribs[0] == [card_id(9, 0), card_id(8, 0)] and g.ribs[1] == []
    # 3♣ cannot go on 8♥: it flies back home
    a = play.top_rect(("rib", 2)).center
    b = play.top_rect(("rib", 0)).center
    run(app, 0.4, drag(a, b))
    assert g.ribs[2] == [card_id(3, 2)] and len(g.ribs[0]) == 2
    assert not play.hidden and not play.flights


def test_double_and_right_click_send_to_foundation(app):
    play = table(app, "easy", 5)
    g = play.game
    g.ribs[3] = [card_id(1, 1)]
    g.ribs[4] = [card_id(2, 1)]
    pos = play.top_rect(("rib", 3)).center
    run(app, 0.05, click(pos))
    run(app, 0.4, click(pos))                                  # second click in time: double click
    assert g.ribs[3] == [] and g.foundation_count == 1
    run(app, 0.4, click(play.top_rect(("rib", 4)).center, button=3))
    assert g.ribs[4] == [] and g.foundation_count == 2


def test_tailbone_first_message(app):
    play = table(app, "easy", 5)
    g = play.game
    assert g.tail is not None
    pos = play.spine_rects(0)[0].center
    run(app, 0.1, click(pos))
    assert play.msg and play.msg_t > 0


def test_hint_key_marks_move_and_spends_a_hint(app):
    play = table(app, "hard", 8)
    g = play.game
    run(app, 0.1, [key(pygame.K_h)])
    assert play.hint_mark is not None and g.hints == 1
    run(app, 0.1, [key(pygame.K_h)])
    run(app, 0.1, [key(pygame.K_h)])
    assert g.hints == 0 and g.hints_used == 2


def test_joker_indicator_fill(app):
    play = table(app, "easy", 5)
    g = play.game
    g.hints = 3
    g.found = [[card_id(r, 0) for r in range(1, 7)]] + [[] for _ in range(7)]
    g.stock = [c for c in g.stock if c not in g.found[0]]
    run(app, 1.5)
    assert g.hint_progress == 6 and abs(play.fill_shown - 0.6) < 0.02
    g.hints = g.hint_max
    run(app, 1.5)
    assert play.fill_shown > 0.98                              # full and idle at the maximum


def test_undo_key_and_button(app):
    play = table(app, "easy", 5)
    g = play.game
    run(app, 0.3, [key(pygame.K_SPACE)])
    assert len(g.waste) == 1
    run(app, 0.1, [key(pygame.K_z, pygame.KMOD_CTRL)])
    assert len(g.waste) == 0 and g.undos == 1
    run(app, 0.3, [key(pygame.K_SPACE)])
    run(app, 0.1, click(play.undo_btn.rect.center))
    assert len(g.waste) == 0 and g.undos == 2


def test_new_game_confirmation_counts_a_loss(app):
    play = table(app, "hard", 5)
    run(app, 0.3, [key(pygame.K_SPACE)])
    run(app, 0.1, [key(pygame.K_n)])
    assert play.confirm is not None
    run(app, 0.1, [key(pygame.K_ESCAPE)])                     # cancel keeps the game
    assert play.confirm is None and app.scene is play
    run(app, 0.1, [key(pygame.K_n)])
    run(app, 0.1, click(play.confirm.yes_btn.rect.center))
    assert app.scene is not play and isinstance(app.scene, A.PlayScene)
    st = app.store.stats("hard")
    assert st["played"] == 1 and st["lost"] == 1


def test_menu_continue_restores_saved_game(app):
    play = table(app, "easy", 12)
    run(app, 0.3, [key(pygame.K_SPACE)])
    run(app, 0.3, [key(pygame.K_SPACE)])
    waste = list(play.game.waste)
    run(app, 0.1, [key(pygame.K_ESCAPE)])
    assert isinstance(play.overlay, A.PauseOverlay)
    play.overlay.to_menu()
    menu = A.MenuScene(app)
    app.goto(menu)
    run(app, 0.1)
    cont = menu.buttons[0]
    run(app, 0.2, click(cont.rect.center))
    assert isinstance(app.scene, A.PlayScene) and app.scene is not play
    assert app.scene.game.waste == waste and app.scene.game.undo()


def test_stuck_overlay_and_undo(app):
    play = table(app, "hard", 5)
    g = play.game
    g.stock, g.waste, g.tail, g.spine = [], [], None, [[], []]
    g.passes = g.max_passes
    g.found = [[] for _ in range(8)]
    g.ribs = [[] for _ in range(8)]
    g.ribs[0] = [card_id(5, 0), card_id(3, 0)]
    g.ribs[1] = [card_id(9, 1), card_id(1, 0)]
    g.history = []
    run(app, 0.1, click(play.top_rect(("rib", 1)).center, button=3))   # A♥ home, then nothing is possible
    run(app, 0.5)
    assert isinstance(play.overlay, A.StuckOverlay)
    play.overlay.undo()
    assert play.overlay is None and g.foundation_count == 0


def test_full_game_win_flow(app):
    play = table(app, "easy", 3)
    g = play.game
    for _ in range(6000):
        if play.finished:
            break
        if not play.flights and not play.collecting and play.overlay is None:
            h = g.best_hint()
            if h.kind == "move":
                play.do_move(h.move.src, h.move.dst)
            elif h.kind in ("draw", "redeal"):
                play.draw_stock()
        app.step(1 / 60)
    assert g.won and play.finished and play.win is not None
    run(app, 0.5)
    run(app, 0.1, [key(pygame.K_SPACE)])                        # skip the cascade
    assert isinstance(play.overlay, A.ResultOverlay)
    st = app.store.stats("easy")
    assert st["won"] == 1 and st["best_moves"] == g.moves and app.store.current() is None


def test_language_switch_in_settings(app):
    menu = A.MenuScene(app)
    s = A.SettingsScene(app, menu)
    app.goto(s)
    run(app, 0.1, click(s.lang_btn.rect.center))
    assert app.store.settings["lang"] == "en"
    run(app, 0.1, click(s.lang_btn.rect.center))
    assert app.store.settings["lang"] == "hu"


def test_quit_saves_running_game(app):
    play = table(app, "easy", 4)
    run(app, 0.3, [key(pygame.K_SPACE)])
    app.save_running_game()
    cur = app.store.current()
    assert cur and cur["moves"] == 1 and Game.from_dict(cur).waste == play.game.waste
