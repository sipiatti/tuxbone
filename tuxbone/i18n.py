"""Hungarian (default) and English UI strings."""
from __future__ import annotations

LANGS = ("hu", "en")
_lang = "hu"

S = {
    # menu
    "subtitle": ("Pingvines gerinc-pasziánsz – két pakli, egy gerinc, nyolc borda",
                 "Penguin Backbone solitaire – two packs, one spine, eight ribs"),
    "continue_game": ("Folytatás ({d}, {n} lap kint)", "Continue ({d}, {n} cards home)"),
    "new_easy": ("Új játék – Könnyű", "New game – Easy"),
    "new_hard": ("Új játék – Nehéz", "New game – Hard"),
    "easy": ("Könnyű", "Easy"),
    "hard": ("Nehéz", "Hard"),
    "diff_info_easy": ("3 kör a paklin · max. 5 tipp", "3 passes through the stock · max 5 hints"),
    "diff_info_hard": ("2 kör a paklin · max. 2 tipp", "2 passes through the stock · max 2 hints"),
    "howto": ("Hogyan játssz?", "How to play"),
    "stats": ("Statisztika", "Statistics"),
    "quit": ("Kilépés", "Quit"),
    "menu": ("Menü", "Menu"),
    "back": ("Vissza", "Back"),
    "done": ("Kész", "Done"),
    "ok": ("Értem!", "Got it!"),
    "continue": ("Folytatás", "Resume"),
    "yes": ("Igen", "Yes"),
    "cancel": ("Mégse", "Cancel"),
    "confirm_title": ("Új játék", "New game"),
    "confirm_abandon": ("A mostani játszmát feladod, és vereségnek számít.",
                        "The current game will be given up and counted as a loss."),
    "confirm_new": ("Új {d} játékot kezdesz.", "You start a new {d} game."),
    "confirm_now": ("Most: {n} lap az alapsorokon · {t}", "Now: {n} cards on the foundations · {t}"),
    # play HUD
    "hud_diff": ("{d}", "{d}"),
    "hud_time": ("Idő {t}", "Time {t}"),
    "hud_moves": ("Lépés {n}", "Moves {n}"),
    "hud_pass": ("Kör {a}/{b}", "Pass {a}/{b}"),
    "hud_home": ("Kint {n}/104", "Home {n}/104"),
    "hint_btn": ("Tipp", "Hint"),
    "hint_next": ("Következő tipp: {p}/10", "Next hint: {p}/10"),
    "hint_full": ("Tele vagy tippel!", "Hints are full!"),
    "hint_left": ("{n}/{m}", "{n}/{m}"),
    "undo": ("Vissza", "Undo"),
    "new": ("Új", "New"),
    "auto": ("Gyűjt", "Collect"),
    "tip_undo": ("Visszavonás (U / Ctrl+Z)", "Undo (U / Ctrl+Z)"),
    "tip_hint": ("Tipp (H)", "Hint (H)"),
    "tip_new": ("Új játék (N)", "New game (N)"),
    "tip_auto": ("Minden lehetséges lap az alapsorokra (A)", "All possible cards to the foundations (A)"),
    "tip_pause": ("Szünet (P / Esc)", "Pause (P / Esc)"),
    "tip_joker": ("Minden 10. alapsorra tett lap után egy tipp visszajár (max. {m})",
                  "Every 10th card on the foundations gives a hint back (max {m})"),
    "stock_label": ("Pakli", "Stock"),
    "stock_empty": ("Elfogyott", "Empty"),
    "redeal_label": ("Újra", "Redeal"),
    "spine_label": ("Gerinc", "Backbone"),
    "found_label": ("Alapsorok", "Foundations"),
    # hints / messages
    "hint_move": ("Tipp: a kijelölt lapot tedd a zöld helyre!", "Hint: move the marked card to the green spot!"),
    "hint_draw": ("Tipp: fordíts lapot a pakliból!", "Hint: turn a card from the stock!"),
    "hint_redeal": ("Tipp: fordítsd át újra a paklit!", "Hint: turn the waste over into the stock!"),
    "hint_none": ("Nincs hasznos lépés – próbáld a visszavonást!", "No useful move – try undo!"),
    "no_hints": ("Elfogytak a tippek – tegyél fel lapokat az alapsorokra!",
                 "No hints left – put cards on the foundations!"),
    "hint_gained": ("+1 tipp! A Joker-Tux megtelt!", "+1 hint! Joker-Tux is full!"),
    "hint_gained_full": ("A Joker-Tux megtelt, de a tippjeid már teljesek.",
                         "Joker-Tux filled up, but your hints are already full."),
    "redealt": ("Új kör a paklin!", "New pass through the stock!"),
    "last_pass": ("Utolsó kör a paklin!", "Last pass through the stock!"),
    "spine_open": ("A farokcsont lement – nyitva a gerinc!", "Tailbone played – the backbone is open!"),
    "illegal": ("Ide nem teheted.", "That card can't go there."),
    "tail_first": ("Előbb a farokcsontot (keresztben fekvő lap) kell kijátszani!",
                   "Play the tailbone (the crosswise card) first!"),
    "nothing_to_undo": ("Nincs mit visszavonni.", "Nothing to undo."),
    "collected": ("{n} lap az alapsorokra.", "{n} cards to the foundations."),
    "nothing_collect": ("Most nincs alapsorra tehető lap.", "No card can go to the foundations now."),
    # results
    "won_title": ("Győzelem!", "You won!"),
    "won_text": ("Mind a 104 lap a helyén – szép munka, pingvin!", "All 104 cards home – well done, penguin!"),
    "res_time": ("Idő: {t}", "Time: {t}"),
    "res_moves": ("Lépések: {n} · visszavonás: {u}", "Moves: {n} · undos: {u}"),
    "res_hints": ("Felhasznált tippek: {n}", "Hints used: {n}"),
    "best_time": ("Új időrekord!", "New best time!"),
    "best_moves": ("Új lépésrekord!", "New fewest-moves record!"),
    "stuck_title": ("Elakadtál", "Stuck"),
    "stuck_text": ("Nincs több lépés: a pakli elfogyott, és egy lap sem juthat már az alapsorokra.",
                   "No more moves: the stock is used up and no card can reach the foundations any more."),
    "stuck_home": ("{n} lap jutott az alapsorokra.", "{n} cards reached the foundations."),
    "new_game": ("Új játék", "New game"),
    "click_skip": ("Kattints a folytatáshoz", "Click to continue"),
    "paused": ("Szünet", "Paused"),
    # stats
    "stats_title": ("Statisztika", "Statistics"),
    "st_played": ("Játszott", "Played"),
    "st_won": ("Megnyert", "Won"),
    "st_rate": ("Nyerési arány", "Win rate"),
    "st_streak": ("Leghosszabb sorozat", "Best streak"),
    "st_best_time": ("Legjobb idő", "Best time"),
    "st_best_moves": ("Legkevesebb lépés", "Fewest moves"),
    "st_hints": ("Felhasznált tippek", "Hints used"),
    "st_cards": ("Alapsorra tett lapok", "Cards on foundations"),
    "recent": ("Legutóbbi győzelmek", "Recent wins"),
    "no_wins": ("Még nincs győzelem – hajrá!", "No wins yet – go for it!"),
    "recent_line": ("{d} · {t} · {m} lépés · {h} tipp", "{d} · {t} · {m} moves · {h} hints"),
    # help
    "help_title": ("Hogyan játssz?", "How to play"),
    "h_goal": ("Cél", "Goal"),
    "h_goal_t": ("Két pakli, 104 lap. Tedd fel az összes lapot a 8 alapsorra színenként, ásztól királyig.",
                 "Two packs, 104 cards. Build all cards onto the 8 foundations by suit, from Ace to King."),
    "h_spine": ("Gerinc és farokcsont", "Backbone and tailbone"),
    "h_spine_t": ("Középen két 11 lapos oszlop a gerinc, alján keresztben a farokcsont. Előbb a farokcsontot kell "
                  "kijátszani, utána mindig az oszlopok alsó lapja vehető el. A gerincre nem lehet rakni.",
                  "The backbone is two columns of 11 cards with the tailbone lying across their foot. Play the "
                  "tailbone first; after that the lowest card of each column is available. Nothing is built on it."),
    "h_ribs": ("Bordák", "Ribs"),
    "h_ribs_t": ("A gerinc két oldalán 4-4 borda van. Ezekre egyesével, azonos színben, csökkenő sorrendben rakhatsz "
                 "(pl. kőr 7 a kőr 8-ra). Üres bordára bármelyik lap mehet.",
                 "Four ribs on each side of the backbone. Build them down in suit, one card at a time (e.g. 7 of "
                 "hearts on the 8 of hearts). Any card may fill an empty rib."),
    "h_stock": ("Pakli és körök", "Stock and passes"),
    "h_stock_t": ("A pakliból egyesével fordítasz. Könnyű szinten 3-szor, nehéz szinten 2-szer mehetsz végig a "
                  "paklin (az első kör is beleszámít).",
                  "Turn the stock one card at a time. You may go through the stock 3 times on Easy and 2 times on "
                  "Hard (the first pass included)."),
    "h_hints": ("Tippek és a Joker-Tux", "Hints and Joker-Tux"),
    "h_hints_t": ("Könnyű: max. 5, nehéz: max. 2 tipp. Minden 10. alapsorra tett lap után egy tipp visszajár, ha "
                  "kevesebb van a maximumnál. A Joker-Tux kártya színnel töltődik, ahogy közeledik a következő tipp.",
                  "Easy: up to 5 hints, Hard: up to 2. Every 10th card placed on the foundations gives one hint back "
                  "if you are below the maximum. The Joker-Tux card fills with colour as the next hint approaches."),
    "h_mouse": ("Irányítás", "Controls"),
    "h_mouse_t": ("Húzd a lapot a helyére. Dupla vagy jobb kattintás: automatikusan az alapsorra (vagy egy bordára). "
                  "Kattints a paklira a fordításhoz.",
                  "Drag a card to its place. Double or right click: send it to a foundation (or a rib) "
                  "automatically. Click the stock to turn a card."),
    "h_keys": ("Billentyűk", "Keys"),
    "h_keys_t": ("Szóköz: fordítás · H: tipp · U / Ctrl+Z: vissza · A: gyűjtés · N: új játék · P / Esc: szünet · "
                 "M: zene · S: hangok · F11: teljes képernyő",
                 "Space: turn · H: hint · U / Ctrl+Z: undo · A: collect · N: new game · P / Esc: pause · "
                 "M: music · S: sounds · F11: fullscreen"),
    "h_credit": ("TuxBone · Siposs Attila · vibe coding, a Grok Bot segítségével · MIT · grafika és hang: CC0",
                 "TuxBone · Siposs Attila · made with vibe coding, with the help of Grok Bot · MIT · art & audio: CC0"),
    # settings
    "settings": ("Beállítások", "Settings"),
    "music": ("Zene", "Music"),
    "sfx": ("Hangok", "Sounds"),
    "muted": ("némítva", "muted"),
    "language": ("Nyelv: Magyar", "Language: English"),
    "fullscreen": ("Teljes képernyő: {v}", "Fullscreen: {v}"),
    "animations": ("Animációk: {v}", "Animations: {v}"),
    "auto_collect": ("Automatikus gyűjtés a végén: {v}", "Auto-collect at the end: {v}"),
    "on": ("BE", "ON"),
    "off": ("KI", "OFF"),
    "no_audio": ("Nem található hangeszköz – a játék hang nélkül fut.", "No audio device found – the game runs silently."),
    "keys_settings": ("M: zene · S: hangok · F11: teljes képernyő", "M: music · S: sounds · F11: fullscreen"),
    "tip_music": ("Zene (M)", "Music (M)"),
    "tip_sfx": ("Hangok (S)", "Sounds (S)"),
    "tip_settings": ("Beállítások", "Settings"),
    "tip_help": ("Súgó", "Help"),
}

# rank letters on the cards: Hungarian French-suited cards use A (ász), B (bubi), D (dáma), K (király)
RANKS = {
    "hu": {1: "A", 11: "B", 12: "D", 13: "K"},
    "en": {1: "A", 11: "J", 12: "Q", 13: "K"},
}


def set_lang(lang: str) -> None:
    global _lang
    _lang = lang if lang in LANGS else "hu"


def lang() -> str:
    return _lang


def rank_label(r: int) -> str:
    return RANKS[_lang].get(r, str(r))


def tr(key: str, **kw) -> str:
    pair = S.get(key)
    if pair is None:
        return key
    s = pair[0] if _lang == "hu" else pair[1]
    return s.format(**kw) if kw else s
