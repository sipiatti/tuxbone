"""Backbone solitaire rules engine (pure Python, no pygame).

Two 52-card packs (104 cards).  Layout (classic Backbone, cf. Parlett, *The Penguin Book of Patience*):

* **Backbone** (reserve): two columns of 11 face-up cards, plus one more card, the **tailbone**
  (coccyx), lying across the foot of both columns.  Only the tailbone is available at first; once it
  is played, the exposed (lowest) card of each column is available.  Nothing is ever built on the
  backbone and an empty backbone column stays empty.
* **Ribs** (tableau): 8 piles, 4 on each side of the backbone, one card each at the start.  They are
  built *down in suit* (7♥ on 8♥), one card at a time.  An empty rib may be filled with *any*
  available card (from the waste, the backbone or another rib).
* **Foundations**: 8 piles built *up in suit* from Ace to King.  Cards never leave a foundation.
* **Stock / waste**: the remaining 73 cards; one card at a time is turned onto the waste.  When the
  stock is empty the waste can be turned over again while passes remain.  ``max_passes`` is the
  total number of passes through the stock (the first deal included): Easy = 3, Hard = 2.

Hints: every difficulty has a maximum number of hints; the player starts with the maximum.  Every
10th card that reaches the foundations (10, 20, 30, ...) gives one hint back, but never above the
maximum.  Each 10-card milestone pays out once per game: undoing a foundation move neither takes a
hint back nor lets the same milestone pay twice, and undo never refunds a used hint.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

SUITS = "hdcs"                 # hearts, diamonds, clubs, spades
SUIT_CHARS = "♥♦♣♠"
RANK_NAMES = {1: "A", 11: "J", 12: "Q", 13: "K"}
N_CARDS = 104
SPINE_LEN = 11                 # cards per backbone column
N_RIBS = 8
N_FOUND = 8
HINT_EVERY = 10                # foundation cards per refilled hint

DIFFICULTIES = {
    # passes through the stock (the first deal included), max hints, friendlier deal
    "easy": {"passes": 3, "hints": 5, "friendly": True},
    "hard": {"passes": 2, "hints": 2, "friendly": False},
}


# ------------------------------------------------------------------ cards
def rank(c: int) -> int:
    """1 (Ace) .. 13 (King)."""
    return c % 13 + 1


def suit(c: int) -> int:
    """0 hearts, 1 diamonds, 2 clubs, 3 spades."""
    return (c % 52) // 13


def card_name(c: int) -> str:
    r = rank(c)
    return f"{RANK_NAMES.get(r, str(r))}{SUIT_CHARS[suit(c)]}"


def same_face(a: int, b: int) -> bool:
    """Same rank and suit (the two packs have identical faces)."""
    return a % 52 == b % 52


# ------------------------------------------------------------------ piles
# A pile reference is a (kind, index) tuple:
#   ("stock", 0) ("waste", 0) ("tail", 0) ("spine", 0|1) ("rib", 0..7) ("found", 0..7)
Pile = tuple


@dataclass(frozen=True)
class Move:
    src: Pile
    dst: Pile

    def to_list(self):
        return [list(self.src), list(self.dst)]


@dataclass(frozen=True)
class Hint:
    kind: str                  # "move", "draw", "redeal" or "none"
    move: Move | None = None


class Game:
    def __init__(self, difficulty: str = "easy", seed: int | None = None):
        if difficulty not in DIFFICULTIES:
            raise ValueError(f"unknown difficulty {difficulty!r}")
        self.difficulty = difficulty
        cfg = DIFFICULTIES[difficulty]
        self.max_passes: int = cfg["passes"]
        self.hint_max: int = cfg["hints"]
        self.seed = random.randrange(1, 2**31) if seed is None else int(seed)
        self.stock: list[int] = []
        self.waste: list[int] = []
        self.tail: int | None = None
        self.spine: list[list[int]] = [[], []]
        self.ribs: list[list[int]] = [[] for _ in range(N_RIBS)]
        self.found: list[list[int]] = [[] for _ in range(N_FOUND)]
        self.passes = 1                      # current pass through the stock (1-based)
        self.moves = 0
        self.undos = 0
        self.hints = self.hint_max
        self.hints_used = 0
        self.milestones = 0                  # 10-card milestones already paid out (or passed at max)
        self.history: list[dict] = []
        self.deal(cfg["friendly"])

    # ------------------------------------------------------------ dealing
    def deal(self, friendly: bool = False) -> None:
        rng = random.Random(self.seed)
        deck = list(range(N_CARDS))
        rng.shuffle(deck)
        left, right = deck[:SPINE_LEN], deck[SPINE_LEN:2 * SPINE_LEN]
        tail = deck[2 * SPINE_LEN]
        ribs = deck[2 * SPINE_LEN + 1:2 * SPINE_LEN + 1 + N_RIBS]
        stock = deck[2 * SPINE_LEN + 1 + N_RIBS:]

        def swap_out(col: list[int], i: int) -> None:
            # exchange col[i] with a random stock card that is not itself an Ace/Two/King
            choices = [k for k, c in enumerate(stock) if rank(c) not in (1, 2, 13)]
            k = rng.choice(choices)
            col[i], stock[k] = stock[k], col[i]

        if rank(tail) == 13:                 # a King as tailbone would block the whole backbone
            k = rng.choice([k for k, c in enumerate(stock) if rank(c) != 13])
            tail, stock[k] = stock[k], tail
        if friendly:
            # Easy deals: no Ace or Two buried in the deepest six cards of a backbone column
            for col in (left, right):
                for i in range(6):
                    if rank(col[i]) in (1, 2):
                        swap_out(col, i)
        self.spine = [left, right]
        self.tail = tail
        self.ribs = [[c] for c in ribs]
        self.stock = stock                   # top of stock = last element
        self.waste = []

    # ------------------------------------------------------------ queries
    def pile(self, ref: Pile) -> list[int]:
        kind, i = ref
        if kind == "stock":
            return self.stock
        if kind == "waste":
            return self.waste
        if kind == "tail":
            return [] if self.tail is None else [self.tail]
        if kind == "spine":
            return self.spine[i]
        if kind == "rib":
            return self.ribs[i]
        if kind == "found":
            return self.found[i]
        raise ValueError(ref)

    def top(self, ref: Pile) -> int | None:
        p = self.pile(ref)
        return p[-1] if p else None

    @property
    def foundation_count(self) -> int:
        return sum(len(f) for f in self.found)

    @property
    def won(self) -> bool:
        return self.foundation_count == N_CARDS

    @property
    def passes_left(self) -> int:
        """Redeals still allowed after the current pass."""
        return self.max_passes - self.passes

    def can_redeal(self) -> bool:
        return not self.stock and bool(self.waste) and self.passes < self.max_passes

    def sources(self) -> list[Pile]:
        """Piles whose top card may be moved right now."""
        out: list[Pile] = []
        if self.waste:
            out.append(("waste", 0))
        if self.tail is not None:
            out.append(("tail", 0))
        else:
            out += [("spine", k) for k in (0, 1) if self.spine[k]]
        out += [("rib", i) for i in range(N_RIBS) if self.ribs[i]]
        return out

    def can_pick(self, ref: Pile) -> bool:
        return ref in self.sources()

    def accepts(self, card: int, dst: Pile) -> bool:
        kind, i = dst
        if kind == "found":
            f = self.found[i]
            if not f:
                return rank(card) == 1
            return suit(f[-1]) == suit(card) and rank(card) == rank(f[-1]) + 1
        if kind == "rib":
            r = self.ribs[i]
            if not r:
                return True
            return suit(r[-1]) == suit(card) and rank(card) == rank(r[-1]) - 1
        return False

    def can_move(self, src: Pile, dst: Pile) -> bool:
        if src == dst or not self.can_pick(src):
            return False
        return self.accepts(self.top(src), dst)

    def foundation_for(self, card: int) -> int | None:
        """Foundation index that accepts ``card`` (a started pile of its suit first)."""
        empty = None
        for i in range(N_FOUND):
            if self.found[i] and self.accepts(card, ("found", i)):
                return i
            if not self.found[i] and empty is None:
                empty = i
        if rank(card) == 1:
            return empty
        return None

    def legal_moves(self) -> list[Move]:
        out = []
        for src in self.sources():
            c = self.top(src)
            f = self.foundation_for(c)
            if f is not None:
                out.append(Move(src, ("found", f)))
            for i in range(N_RIBS):
                dst = ("rib", i)
                if dst != src and self.accepts(c, dst):
                    out.append(Move(src, dst))
        return out

    # ------------------------------------------------------------ actions
    def _snapshot(self) -> dict:
        return {"stock": self.stock[:], "waste": self.waste[:], "tail": self.tail,
                "spine": [s[:] for s in self.spine], "ribs": [r[:] for r in self.ribs],
                "found": [f[:] for f in self.found], "passes": self.passes, "moves": self.moves}

    def _restore(self, s: dict) -> None:
        self.stock, self.waste, self.tail = s["stock"][:], s["waste"][:], s["tail"]
        self.spine = [c[:] for c in s["spine"]]
        self.ribs = [r[:] for r in s["ribs"]]
        self.found = [f[:] for f in s["found"]]
        self.passes, self.moves = s["passes"], s["moves"]

    def _push(self) -> None:
        self.history.append(self._snapshot())
        if len(self.history) > 2000:
            del self.history[0]

    def move(self, src: Pile, dst: Pile) -> dict | None:
        """Play the top card of ``src`` onto ``dst``.  Returns an event dict or None if illegal.

        Event keys: ``card``, ``to_foundation`` (bool), ``hint_gained`` (bool), ``won`` (bool).
        """
        if not self.can_move(src, dst):
            return None
        self._push()
        card = self._take(src)
        self.pile(dst).append(card)
        self.moves += 1
        gained = self._check_milestones()
        return {"card": card, "to_foundation": dst[0] == "found", "hint_gained": gained, "won": self.won}

    def _take(self, src: Pile) -> int:
        kind, i = src
        if kind == "tail":
            c, self.tail = self.tail, None
            return c
        return self.pile(src).pop()

    def draw(self) -> str | None:
        """Turn a stock card (``"draw"``) or turn the waste over (``"redeal"``); None if impossible."""
        if self.stock:
            self._push()
            self.waste.append(self.stock.pop())
            self.moves += 1
            return "draw"
        if self.can_redeal():
            self._push()
            self.stock = self.waste[::-1]
            self.waste = []
            self.passes += 1
            self.moves += 1
            return "redeal"
        return None

    def undo(self) -> bool:
        if not self.history:
            return False
        self._restore(self.history.pop())
        self.undos += 1
        return True

    # ------------------------------------------------------------ hints
    def _check_milestones(self) -> bool:
        gained = False
        while self.foundation_count >= HINT_EVERY * (self.milestones + 1):
            self.milestones += 1
            if self.hints < self.hint_max:
                self.hints += 1
                gained = True
        return gained

    @property
    def hint_progress(self) -> int:
        """Foundation cards collected towards the next hint, 0..HINT_EVERY."""
        p = self.foundation_count - HINT_EVERY * self.milestones
        return max(0, min(HINT_EVERY, p))

    @property
    def hints_full(self) -> bool:
        return self.hints >= self.hint_max

    def best_hint(self) -> Hint:
        """The most useful thing to do now (does not spend a hint)."""
        best, best_score = None, 0
        has_backup = bool(self.waste) or self.tail is not None or any(self.spine)
        for m in self.legal_moves():
            sk, si = m.src
            dk, di = m.dst
            score = 0
            if dk == "found":
                score = 100 + {"tail": 12, "spine": 10, "rib": 6, "waste": 4}[sk]
                if sk == "rib" and len(self.ribs[si]) == 1:
                    score += 2               # also frees a space
            elif sk in ("tail", "spine"):
                score = 80 if self.ribs[di] else 55
            elif sk == "waste":
                score = 50 if self.ribs[di] else (15 if not self.stock else 12)
            elif sk == "rib":
                src_pile = self.ribs[si]
                if not self.ribs[di]:
                    continue                 # rib -> empty rib never helps
                if len(src_pile) == 1:
                    score = 45 if has_backup else 0
                else:
                    below = src_pile[-2]
                    if same_face(below, self.ribs[di][-1]):
                        continue             # swapping between twin piles: no progress
                    score = 70 if self.foundation_for(below) is not None else 25
                    # a revealed card that can go onto another rib is also useful
                    if score == 25 and any(self.accepts(below, ("rib", k)) and self.ribs[k]
                                           for k in range(N_RIBS) if k not in (si, di)):
                        score = 35
            if score > best_score:
                best, best_score = m, score
        if best is not None and best_score >= 20:
            return Hint("move", best)
        if self.stock:
            return Hint("draw")
        if self.can_redeal():
            return Hint("redeal")
        if best is not None and best_score > 0:
            return Hint("move", best)
        return Hint("none")

    def use_hint(self) -> Hint | None:
        """Spend one hint (if any left and there is something to suggest)."""
        if self.hints <= 0:
            return None
        h = self.best_hint()
        if h.kind == "none":
            return h                     # nothing to suggest: free
        self.hints -= 1
        self.hints_used += 1
        return h

    # ------------------------------------------------------------ end of game
    def auto_moves(self) -> list[Move]:
        """Foundation moves available right now (used by auto-collect)."""
        return [m for m in self.legal_moves() if m.dst[0] == "found"]

    def is_stuck(self, limit: int = 1500) -> bool:
        """True when the game can no longer progress: no stock/redeal left, and no sequence of moves
        (bounded search over the layout) lets another card reach the foundations."""
        if self.stock or self.can_redeal() or self.won:
            return False
        if self.auto_moves():
            return False
        seen = set()
        stack = [self._snapshot()]
        start = self._snapshot()
        try:
            while stack and len(seen) < limit:
                s = stack.pop()
                self._restore(s)
                key = self._key()
                if key in seen:
                    continue
                seen.add(key)
                for m in self.legal_moves():
                    if m.dst[0] == "found":
                        return False
                    if m.src[0] == "rib" and not self.ribs[m.dst[1]] and len(self.ribs[m.src[1]]) == 1:
                        continue
                    card = self._take(m.src)
                    self.pile(m.dst).append(card)
                    stack.append(self._snapshot())
                    self._restore(s)
            return not stack or len(seen) < limit
        finally:
            self._restore(start)

    def _key(self):
        return (tuple(c % 52 for c in self.waste[-1:]), self.tail,
                tuple(len(s) for s in self.spine),
                tuple(sorted(tuple(c % 52 for c in r) for r in self.ribs)))

    # ------------------------------------------------------------ save / load
    def to_dict(self) -> dict:
        d = self._snapshot()
        d.update({"difficulty": self.difficulty, "seed": self.seed, "undos": self.undos, "hints": self.hints,
                  "hints_used": self.hints_used, "milestones": self.milestones, "history": self.history[-500:]})
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Game":
        g = cls(d["difficulty"], d["seed"])
        g._restore(d)
        g.undos = int(d.get("undos", 0))
        g.hints = max(0, min(g.hint_max, int(d.get("hints", g.hint_max))))
        g.hints_used = int(d.get("hints_used", 0))
        g.milestones = int(d.get("milestones", 0))
        g.history = list(d.get("history", []))
        if not g.valid():
            raise ValueError("corrupt saved game")
        return g

    def valid(self) -> bool:
        cards = self.stock + self.waste + ([self.tail] if self.tail is not None else [])
        for p in self.spine + self.ribs + self.found:
            cards += p
        return sorted(cards) == list(range(N_CARDS)) and len(self.spine) == 2 \
            and len(self.ribs) == N_RIBS and len(self.found) == N_FOUND
