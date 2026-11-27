"""Rules of Backbone solitaire and the TuxBone hint economy."""
import pytest

from tuxbone.backbone import (DIFFICULTIES, HINT_EVERY, N_CARDS, SPINE_LEN, Game, Move, card_name, rank, same_face,
                              suit)


def card(r, s, deck=0):
    """Card id of rank r (1..13) and suit s (0 hearts, 1 diamonds, 2 clubs, 3 spades)."""
    return deck * 52 + s * 13 + (r - 1)


def empty_game(diff="easy"):
    g = Game(diff, seed=1)
    g.stock, g.waste, g.tail = [], [], None
    g.spine = [[], []]
    g.ribs = [[] for _ in range(8)]
    g.found = [[] for _ in range(8)]
    return g


def test_card_helpers():
    assert rank(card(1, 0)) == 1 and rank(card(13, 3, 1)) == 13
    assert suit(card(7, 2)) == 2 and suit(card(7, 2, 1)) == 2
    assert same_face(card(5, 1), card(5, 1, 1)) and not same_face(card(5, 1), card(6, 1))
    assert card_name(card(12, 0)) == "Q♥"


@pytest.mark.parametrize("seed", range(20))
def test_deal_layout(seed):
    g = Game("hard", seed)
    assert g.valid()
    assert [len(c) for c in g.spine] == [SPINE_LEN, SPINE_LEN]
    assert g.tail is not None and rank(g.tail) != 13          # a King never blocks the backbone
    assert all(len(r) == 1 for r in g.ribs)
    assert len(g.stock) == N_CARDS - 2 * SPINE_LEN - 1 - 8 == 73
    assert g.waste == [] and all(f == [] for f in g.found)


def test_same_seed_same_deal_and_easy_is_friendlier():
    assert Game("hard", 5).spine == Game("hard", 5).spine
    for seed in range(40):
        g = Game("easy", seed)
        for col in g.spine:
            assert all(rank(c) not in (1, 2) for c in col[:6]), seed


def test_difficulties():
    assert DIFFICULTIES["easy"]["passes"] == 3 and DIFFICULTIES["hard"]["passes"] == 2
    assert Game("easy", 1).hints == 5 and Game("hard", 1).hints == 2
    assert Game("easy", 1).hint_max == 5 and Game("hard", 1).hint_max == 2
    with pytest.raises(ValueError):
        Game("nightmare", 1)


def test_tailbone_blocks_backbone():
    g = Game("easy", 3)
    assert ("tail", 0) in g.sources()
    assert ("spine", 0) not in g.sources() and ("spine", 1) not in g.sources()
    # put the tailbone onto an empty rib, then both columns open up
    g.ribs[0] = []
    assert g.move(("tail", 0), ("rib", 0))
    assert g.tail is None
    assert ("spine", 0) in g.sources() and ("spine", 1) in g.sources()


def test_foundation_rules():
    g = empty_game()
    g.waste = [card(2, 0)]
    assert not g.can_move(("waste", 0), ("found", 0))       # foundations start with an Ace
    g.waste = [card(1, 0)]
    assert g.move(("waste", 0), ("found", 3))["to_foundation"]
    g.waste = [card(2, 1)]
    assert not g.can_move(("waste", 0), ("found", 3))       # same suit only
    g.waste = [card(2, 0, deck=1)]                          # either pack's 2♥ fits
    assert g.can_move(("waste", 0), ("found", 3))
    assert g.foundation_for(card(2, 0)) == 3
    assert g.foundation_for(card(1, 2)) == 0                # an Ace goes to the first empty foundation
    assert g.foundation_for(card(3, 0)) is None


def test_rib_rules():
    g = empty_game()
    g.ribs[0] = [card(8, 0)]
    g.waste = [card(7, 0)]
    assert g.can_move(("waste", 0), ("rib", 0))             # down in suit
    g.waste = [card(7, 1)]
    assert not g.can_move(("waste", 0), ("rib", 0))         # other suit
    g.waste = [card(9, 0)]
    assert not g.can_move(("waste", 0), ("rib", 0))         # up is not allowed
    g.waste = [card(13, 3)]
    assert g.can_move(("waste", 0), ("rib", 5))             # any card fills an empty rib
    # nothing can be built on the backbone, and foundation cards never move
    assert not g.accepts(card(7, 0), ("spine", 0))
    g.found[0] = [card(1, 0)]
    assert not g.can_pick(("found", 0))


def test_only_top_cards_move_one_at_a_time():
    g = empty_game()
    g.ribs[0] = [card(9, 0), card(8, 0)]
    g.ribs[1] = [card(10, 0)]
    assert not g.can_move(("rib", 0), ("rib", 1))           # 8♥ is the top, it does not fit on 10♥
    g.ribs[2] = [card(9, 0, 1)]
    assert g.move(("rib", 0), ("rib", 2))
    assert g.ribs[0] == [card(9, 0)] and g.ribs[2][-1] == card(8, 0)


def test_stock_passes_easy_three_hard_two():
    for diff, passes in (("easy", 3), ("hard", 2)):
        g = Game(diff, 9)
        n = len(g.stock)
        redeals = 0
        while True:
            r = g.draw()
            if r is None:
                break
            if r == "redeal":
                redeals += 1
                assert len(g.stock) == n and g.waste == []
        assert redeals == passes - 1
        assert g.passes == passes and g.passes_left == 0
        assert not g.can_redeal() and g.stock == []


def test_redeal_keeps_order():
    g = Game("easy", 2)
    order = g.stock[::-1]                                    # the order the cards are turned
    while g.stock:
        g.draw()
    assert g.waste == order
    assert g.draw() == "redeal"
    turned = []
    while g.stock:
        g.draw()
        turned.append(g.waste[-1])
    assert turned == order


def test_undo_restores_everything_but_hints():
    g = Game("easy", 4)
    snap = (g.stock[:], g.waste[:], [r[:] for r in g.ribs], g.tail, g.moves, g.passes)
    g.draw()
    h = g.use_hint()
    assert h is not None and g.hints == 4
    assert g.undo()
    assert (g.stock, g.waste, g.ribs, g.tail, g.moves, g.passes) == snap
    assert g.hints == 4 and g.hints_used == 1               # undo never refunds a used hint
    assert not g.undo()


def test_hint_refill_every_tenth_foundation_card():
    g = empty_game("easy")
    g.hints = 2
    # 26 cards ready on the ribs: A..K of hearts and diamonds as single-card piles via the waste
    seq = [card(r, s) for s in (0, 1) for r in range(1, 14)]
    gained_at = []
    for i, c in enumerate(seq, 1):
        g.waste = [c]
        ev = g.move(("waste", 0), ("found", g.foundation_for(c)))
        assert ev
        if ev["hint_gained"]:
            gained_at.append(i)
        assert g.hint_progress == i % HINT_EVERY
    assert gained_at == [10, 20]
    assert g.hints == 4 and g.milestones == 2


def test_hint_refill_never_exceeds_max():
    g = empty_game("hard")
    assert g.hints == g.hint_max == 2
    for i, c in enumerate([card(r, 0) for r in range(1, 14)], 1):
        g.waste = [c]
        ev = g.move(("waste", 0), ("found", 0))
        assert not ev["hint_gained"]
    assert g.hints == 2 and g.hints_full
    assert g.milestones == 1                                 # the 10th card passed while full


def test_milestone_pays_once_even_with_undo():
    g = empty_game("easy")
    g.hints = 0
    for r in range(1, 10):
        g.waste = [card(r, 0)]
        g.move(("waste", 0), ("found", 0))
    g.waste = [card(10, 0)]
    assert g.move(("waste", 0), ("found", 0))["hint_gained"]
    assert g.hints == 1
    g.stock = [card(4, 3)]                                   # something to suggest ("draw")
    assert g.use_hint().kind == "draw"
    assert g.hints == 0
    g.stock = []
    assert g.undo()                                          # take the 10th card back...
    assert g.hint_progress == 0 and g.hints == 0
    ev = g.move(("waste", 0), ("found", 0))                  # ...and play it again: no second hint
    assert ev and not ev["hint_gained"] and g.hints == 0


def test_use_hint_spends_and_suggests():
    g = Game("hard", 8)
    h = g.use_hint()
    assert h.kind in ("move", "draw")
    assert g.hints == 1 and g.hints_used == 1
    g.use_hint()
    assert g.use_hint() is None and g.hints == 0


def test_hint_prefers_foundation_moves():
    g = empty_game()
    g.ribs[0] = [card(5, 0), card(1, 2)]
    g.ribs[1] = [card(9, 1)]
    g.waste = [card(8, 1)]
    g.stock = [card(4, 3)]
    h = g.best_hint()
    assert h.kind == "move" and h.move == Move(("rib", 0), ("found", 0))


def test_hint_draws_when_nothing_useful_and_none_at_the_end():
    g = empty_game()
    g.ribs[0] = [card(9, 1)]
    g.stock = [card(4, 3)]
    assert g.best_hint().kind == "draw"
    g.draw()
    g.ribs[1] = [card(12, 2)]
    h = g.best_hint()
    assert h.kind in ("redeal", "move")


def test_stuck_detection():
    g = empty_game("hard")
    g.passes = g.max_passes
    g.ribs[0] = [card(5, 0), card(2, 0)]
    g.ribs[1] = [card(9, 1)]
    assert g.is_stuck()                                      # the Ace of hearts is not reachable
    g.ribs[2] = [card(1, 0)]
    assert not g.is_stuck()
    # a rib-to-rib move that uncovers a playable card is found by the search
    g2 = empty_game("hard")
    g2.passes = g2.max_passes
    g2.ribs[0] = [card(1, 3), card(7, 0)]
    g2.ribs[1] = [card(8, 0)]
    assert not g2.is_stuck()
    assert g2.ribs[0] == [card(1, 3), card(7, 0)]            # the search leaves the game untouched


def test_save_round_trip_and_validation():
    g = Game("easy", 21)
    for _ in range(5):
        g.draw()
    d = g.to_dict()
    g2 = Game.from_dict(d)
    assert g2.to_dict() == d
    d["waste"] = d["waste"][:-1]
    with pytest.raises(ValueError):
        Game.from_dict(d)


def test_greedy_hint_player_wins_some_games():
    """Sanity check of the whole rules engine: following best_hint() wins most Easy deals."""
    wins = 0
    for seed in range(12):
        g = Game("easy", seed)
        for _ in range(4000):
            h = g.best_hint()
            if h.kind == "move":
                assert g.move(h.move.src, h.move.dst)
            elif h.kind in ("draw", "redeal"):
                g.draw()
            else:
                break
            assert g.foundation_count <= N_CARDS
        assert g.valid()
        wins += g.won
    assert wins >= 6
