"""Persist settings, statistics, recent wins and the game in progress as JSON.

Location: $TUXBONE_DATA_DIR, else $XDG_DATA_HOME/tuxbone, else ~/.local/share/tuxbone
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

MAX_RECENT = 10
DIFFS = ("easy", "hard")


def data_dir() -> Path:
    env = os.environ.get("TUXBONE_DATA_DIR")
    if env:
        return Path(env)
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "tuxbone"


def _empty_stats() -> dict:
    return {"played": 0, "won": 0, "lost": 0, "streak": 0, "best_streak": 0, "best_time": None,
            "best_moves": None, "seconds": 0.0, "hints_used": 0, "cards_home": 0}


def default_save() -> dict:
    return {
        "version": 1,
        "stats": {d: _empty_stats() for d in DIFFS},
        "recent": [],              # latest wins: [{"diff", "seconds", "moves", "hints", "date"}]
        "current": None,           # game in progress: Game.to_dict() + {"elapsed": s}
        "settings": {"lang": "hu", "fullscreen": False, "music_volume": 0.5, "sfx_volume": 0.8,
                     "music_muted": False, "sfx_muted": False, "animations": True, "difficulty": "easy",
                     "auto_collect": True},
    }


class Store:
    def __init__(self, path: Path | None = None):
        self.path = path or data_dir() / "progress.json"
        self.data = default_save()
        self.load()

    def load(self) -> None:
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if not isinstance(loaded, dict):
            return
        base = default_save()
        base["settings"].update(loaded.get("settings") or {})
        if base["settings"].get("difficulty") not in DIFFS:
            base["settings"]["difficulty"] = "easy"
        stats = loaded.get("stats") or {}
        for d in DIFFS:
            if isinstance(stats.get(d), dict):
                base["stats"][d].update(stats[d])
        if isinstance(loaded.get("recent"), list):
            base["recent"] = [e for e in loaded["recent"] if isinstance(e, dict)][:MAX_RECENT]
        if isinstance(loaded.get("current"), dict):
            base["current"] = loaded["current"]
        self.data = base

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass

    @property
    def settings(self) -> dict:
        return self.data["settings"]

    def stats(self, diff: str) -> dict:
        return self.data["stats"][diff]

    # ------------------------------------------------------------ game in progress
    def save_game(self, game_dict: dict | None, elapsed: float = 0.0) -> None:
        if game_dict is None:
            self.data["current"] = None
        else:
            d = dict(game_dict)
            d["elapsed"] = round(float(elapsed), 1)
            self.data["current"] = d
        self.save()

    def current(self) -> dict | None:
        return self.data.get("current")

    # ------------------------------------------------------------ results
    def record(self, diff: str, won: bool, seconds: float, moves: int, hints_used: int, cards_home: int) -> dict:
        """Count a finished (won) or abandoned/stuck (lost) game.  Returns {"best_time", "best_moves"} flags."""
        st = self.data["stats"][diff]
        st["played"] += 1
        st["seconds"] = round(st.get("seconds", 0.0) + seconds, 1)
        st["hints_used"] += hints_used
        st["cards_home"] += cards_home
        flags = {"best_time": False, "best_moves": False}
        if won:
            st["won"] += 1
            st["streak"] += 1
            st["best_streak"] = max(st["best_streak"], st["streak"])
            if st["best_time"] is None or seconds < st["best_time"]:
                st["best_time"] = round(seconds, 1)
                flags["best_time"] = True
            if st["best_moves"] is None or moves < st["best_moves"]:
                st["best_moves"] = moves
                flags["best_moves"] = True
            self.data["recent"].insert(0, {"diff": diff, "seconds": round(seconds, 1), "moves": moves,
                                           "hints": hints_used, "date": time.strftime("%Y-%m-%d")})
            del self.data["recent"][MAX_RECENT:]
        else:
            st["lost"] += 1
            st["streak"] = 0
        self.data["current"] = None
        self.save()
        return flags
