import json

from tuxbone.backbone import Game
from tuxbone.storage import Store, data_dir


def test_data_dir_env(tmp_path, monkeypatch):
    monkeypatch.setenv("TUXBONE_DATA_DIR", str(tmp_path / "x"))
    assert data_dir() == tmp_path / "x"
    monkeypatch.delenv("TUXBONE_DATA_DIR")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    assert data_dir() == tmp_path / "xdg" / "tuxbone"


def test_defaults(tmp_path):
    st = Store(tmp_path / "p.json")
    assert st.settings["lang"] == "hu" and st.settings["difficulty"] == "easy"
    assert st.current() is None
    assert st.stats("easy")["played"] == 0 and st.stats("hard")["won"] == 0


def test_win_and_loss_statistics_persist(tmp_path):
    p = tmp_path / "p.json"
    st = Store(p)
    flags = st.record("easy", True, 300.0, 250, 2, 104)
    assert flags == {"best_time": True, "best_moves": True}
    flags = st.record("easy", True, 400.0, 200, 0, 104)
    assert flags == {"best_time": False, "best_moves": True}
    st.record("easy", False, 50.0, 30, 1, 12)
    again = Store(p)
    e = again.stats("easy")
    assert (e["played"], e["won"], e["lost"]) == (3, 2, 1)
    assert e["best_time"] == 300.0 and e["best_moves"] == 200
    assert e["best_streak"] == 2 and e["streak"] == 0
    assert e["hints_used"] == 3 and e["cards_home"] == 220
    assert again.stats("hard")["played"] == 0
    assert len(again.data["recent"]) == 2 and again.data["recent"][0]["moves"] == 200


def test_game_in_progress_round_trip(tmp_path):
    p = tmp_path / "p.json"
    st = Store(p)
    g = Game("hard", seed=11)
    g.draw()
    g.draw()
    st.save_game(g.to_dict(), 42.5)
    cur = Store(p).current()
    assert cur["elapsed"] == 42.5
    g2 = Game.from_dict(cur)
    assert g2.waste == g.waste and g2.stock == g.stock and g2.difficulty == "hard"
    assert g2.undo() and len(g2.waste) == 1
    # a finished game clears the saved one
    st.record("hard", False, 42.5, g.moves, 0, 0)
    assert Store(p).current() is None


def test_corrupt_or_foreign_files_are_ignored(tmp_path):
    p = tmp_path / "p.json"
    p.write_text("{ not json", encoding="utf-8")
    assert Store(p).settings["lang"] == "hu"
    p.write_text(json.dumps([1, 2, 3]), encoding="utf-8")
    assert Store(p).current() is None
    p.write_text(json.dumps({"settings": {"difficulty": "nightmare", "lang": "en"}, "stats": {"easy": "x"}}),
                 encoding="utf-8")
    st = Store(p)
    assert st.settings["difficulty"] == "easy" and st.settings["lang"] == "en"
    assert st.stats("easy")["played"] == 0
