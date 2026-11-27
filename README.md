# TuxBone 🐧🦴

*[English below](#english)*

Vidám, pingvines **Backbone** („gerinc”) pasziánsz két paklival, Python 3 + pygame alapon.
A Tuxo játékcsalád tagja a [Tuxdoku](https://github.com/sipiatti/tuxdoku), a [TuxoMage](https://github.com/sipiatti/tuxomage) és a [TuxoFlood](https://github.com/sipiatti/tuxoflood) mellett.

> **Szerző:** Siposs Attila <sipiatti@gmail.com>  
> A játék *vibe coding* technikával, a **Grok Bot** segítségével készült.

## A játék

Két francia kártyacsomag, **104 lap**. A cél: mind a 104 lapot feltenni a **8 alapsorra**, színenként ásztól királyig.

**Elrendezés (a klasszikus Backbone szerint):**

* **Gerinc** (középen): két, egyenként **11 lapos** oszlop, az aljukon keresztben fekszik a 23. lap, a **farokcsont**.
  Kezdetben csak a farokcsont játszható ki; amint lement, mindkét oszlop **alsó (szabad) lapja** elvehető.
  A gerincre **nem lehet rakni**, és a kiürült oszlop üres marad.
* **Bordák** (a gerinc két oldalán 4-4): kezdetben 1-1 lap. Rájuk **azonos színben, csökkenő sorrendben** lehet rakni (pl. kőr 7 a kőr 8-ra), **egyszerre egy lapot**.
  **Üres bordára bármelyik lap** mehet (a talonból, a gerincről vagy másik bordáról).
* **Alapsorok** (8 db): **ásszal** kezdődnek, és **színre, növekvő sorrendben** épülnek a királyig. Alapsorról lap nem vehető vissza.
* **Pakli és talon:** a maradék 73 lap. A paklira kattintva **egyesével** fordítasz a talonra, a talon felső lapja játszható.

### Nehézségi szintek

| | Könnyű | Nehéz |
|---|---|---|
| Körök a paklin | **3** | **2** |
| Tippek (maximum, a játék elején ennyi van) | **5** | **2** |
| Osztás | „barátságos”: a gerincoszlopok legalsó 6 lapja között nincs ász és kettes | teljesen véletlen |

**Értelmezés:** a „körök” a pakli **összes átfordítását** jelentik, az elsőt is beleértve.
Könnyű szinten tehát kétszer, nehéz szinten egyszer lehet a talont visszafordítani a paklira (a nehéz szint így pont a klasszikus Backbone-szabály).
A farokcsont egyik szinten sem lehet király (különben az egész gerincet blokkolná).

### Tippek és a Joker-Tux

* A **Tipp** gomb (vagy a **H** billentyű) megmutatja a leghasznosabbnak ítélt lépést: a lap sárga keretet kap, a célhely zöldet, köztük pöttyös ív fut.
  Ha nincs jó lépés, fordítást vagy újrakeverést javasol. Ha egyáltalán nincs mit javasolni, a tipp **nem fogy**.
* A tippek száma **korlátos**: könnyű szinten legfeljebb **5**, nehéz szinten legfeljebb **2**.
* **Visszatöltődés:** minden **10. alapsorra tett lap** után (10., 20., 30. … lap) **+1 tipp** jár, ha kevesebb van a maximumnál. A maximumnál több nem lehet.
* A **Joker-Tux** kártya (csörgősipkás pingvin) a tippgomb mellett **alulról felfelé színnel töltődik**, ahogy közeledik a következő tipp (0–10 lap). Amikor megtelik, felvillan, és jár a tipp.
  Ha a tippjeid teljesek, a kártya végig színes, és lassan pulzál.
* **Visszavonás és tippek:** a visszavonás nem ad vissza elhasznált tippet, és egy 10-es határ csak **egyszer** fizet játszmánként (visszavonással és újrajátszással nem lehet tippet „gyártani”).

### Irányítás

| Egér / billentyű | Hatás |
|---|---|
| Húzd és ejtsd | a lap áthelyezése (szabálytalan helyről visszarepül) |
| Dupla kattintás vagy jobb klikk egy lapon | automatikusan az alapsorra; ha oda nem mehet, egy illő bordára |
| Kattintás a paklira / Szóköz / D | lap fordítása; üres paklinál a talon visszafordítása (ha van még kör) |
| H / Tipp gomb | tipp |
| U, Backspace, Ctrl+Z / Vissza gomb | visszavonás (korlátlan) |
| A / Gyűjt gomb | minden éppen alapsorra tehető lap felrakása |
| N / Új gomb | új játék (ha már léptél, megerősítést kér, és a feladott játszma vereségnek számít) |
| P vagy Esc | szünet (folytatás, új játék, beállítások, súgó, menü) |
| M / S, F11 | zene / hangok be-ki, teljes képernyő |

* **Automatikus gyűjtés** (beállítható, alapból BE): ha a pakli, a talon és a gerinc kiürült, a játék magától felrakja az alapsorokra, amit lehet.
* Ha a pakli és a körök elfogytak, és egy lap sem juthat már az alapsorokra, megjelenik az **Elakadtál** ablak (Visszavonás / Új játék / Menü).
* Győzelemkor a lapok a klasszikus módon **pattogva** hagyják el az alapsorokat, utána jön az eredmény (idő, lépések, tippek, rekordok).
* A félbehagyott játszma **mentődik** (visszavonási előzményekkel együtt), és a főmenüben a **Folytatás** gombbal folytatható.
* A magyar felületen a figurák jele **B** (bubi), **D** (dáma), **K** (király); angolul J, Q, K. A pakli **négyszínű** (kőr rózsaszín-piros, káró narancs, treff zöld, pikk indigó), így a színre építés könnyen látszik.
* Statisztika szintenként: játszott, megnyert, arány, sorozat, legjobb idő, legkevesebb lépés, felhasznált tippek; plusz a legutóbbi győzelmek.
* Mentés helye: `~/.local/share/tuxbone/progress.json` (vagy `$XDG_DATA_HOME/tuxbone`, illetve `$TUXBONE_DATA_DIR`).

## Futtatás

```bash
sudo apt install python3-pygame      # vagy: pip install -r requirements.txt
python3 -m tuxbone                   # a projekt mappájából
python3 -m tuxbone --lang en --fullscreen --mute
```

Tesztek: `python3 -m pytest` (`pip install -r requirements-dev.txt` után).

### Debian/Ubuntu csomag (.deb)

```bash
packaging/build_deb.sh                         # -> dist/tuxbone_0.1.0_all.deb
sudo apt install ./dist/tuxbone_0.1.0_all.deb  # telepítés
tuxbone                                        # vagy a menüből: Játékok → TuxBone
sudo apt remove tuxbone                        # eltávolítás
```

---

## English

A cheerful penguin **Backbone** solitaire for two packs, written in Python 3 with pygame 2.
It belongs to the Tuxo family next to [Tuxdoku](https://github.com/sipiatti/tuxdoku), [TuxoMage](https://github.com/sipiatti/tuxomage) and [TuxoFlood](https://github.com/sipiatti/tuxoflood).

> **Author:** Siposs Attila <sipiatti@gmail.com>  
> This game was created using *vibe coding*, with the help of **Grok Bot**.

**Goal.** Two packs, **104 cards**. Move all of them to the **8 foundations**, by suit from Ace to King.

**Layout (classic Backbone):**
* **Backbone** (centre): two columns of **11 cards**, with a 23rd card, the **tailbone**, lying across their foot.
  Only the tailbone is available at first; once it has been played, the **lowest card of each column** is available. Nothing is ever built on the backbone, and an emptied column stays empty.
* **Ribs** (4 on each side): one card each at the start. Build them **down in suit** (7♥ on 8♥), **one card at a time**. **Any card may fill an empty rib** (from the waste, the backbone or another rib).
* **Foundations** (8): start with an **Ace** and build **up in suit** to the King. Cards never leave a foundation.
* **Stock and waste:** the other 73 cards, turned **one at a time**; the top waste card is playable.

**Difficulty.**

| | Easy | Hard |
|---|---|---|
| Passes through the stock | **3** | **2** |
| Hints (maximum, and what you start with) | **5** | **2** |
| Deal | "friendly": no Ace or Two among the deepest 6 cards of a backbone column | fully random |

*Interpretation:* "passes" counts **every** trip through the stock, the first one included, so Easy allows two redeals and Hard one (Hard is exactly the classic Backbone rule).
On both levels the tailbone is never a King (it would block the whole backbone).

**Hints and Joker-Tux.**
* **Hint** (button or **H**) shows the most useful move: the card gets a yellow frame, its target a green one, with a dotted arc between them. If no card move helps it suggests turning a card or redealing; if there is nothing at all to suggest, the hint is **not** spent.
* Hints are limited: up to **5** on Easy and **2** on Hard.
* **Refill:** after every **10th card placed on the foundations** (the 10th, 20th, 30th … card) you get **+1 hint** if you are below the maximum; never above the maximum.
* The **Joker-Tux** card (a penguin in a jester's cap) next to the hint button **fills with colour from the bottom** as the next hint approaches (0–10 cards). It flashes when it is full and the hint arrives. When your hints are full it stays fully coloured and pulses gently.
* Undo never refunds a used hint, and each 10-card milestone pays out **once** per game (undo + replay cannot farm hints).

**Controls.** Drag & drop cards (illegal drops fly back). **Double click** or **right click** sends a card to a foundation, or to a fitting rib if it cannot go home.
Click the stock (or **Space** / **D**) to turn a card, or to turn the waste over when the stock is empty and passes remain.
**H** hint · **U / Backspace / Ctrl+Z** undo (unlimited) · **A** collect everything that can go to the foundations now · **N** new game (asks first once you have moved; a given-up game counts as a loss) · **P / Esc** pause · **M / S** music / sounds · **F11** fullscreen.

* **Auto-collect** (setting, on by default): once stock, waste and backbone are empty, cards go home automatically.
* When the stock and passes are used up and no card can reach the foundations any more, a **Stuck** dialog offers Undo / New game / Menu.
* Winning plays the classic **bouncing-cards** cascade, then a results card (time, moves, hints, records).
* An unfinished game is **saved** (with its undo history) and can be resumed with **Continue** in the main menu.
* The Hungarian UI labels the court cards **B, D, K** (bubi, dáma, király); English uses J, Q, K. The deck is **four-colour** (hearts pink-red, diamonds orange, clubs green, spades indigo), so building in suit is easy to see.
* Statistics per difficulty plus the latest wins. Save file: `~/.local/share/tuxbone/progress.json` (or `$XDG_DATA_HOME/tuxbone`, or `$TUXBONE_DATA_DIR`).

**Run:** `python3 -m tuxbone [--lang hu|en] [--fullscreen] [--mute]` (needs `python3-pygame` or `pip install -r requirements.txt`). Tests: `python3 -m pytest`.

**Debian package:** `packaging/build_deb.sh` builds a reproducible `dist/tuxbone_0.1.0_all.deb` with plain `dpkg-deb`.
Install it with `sudo apt install ./dist/tuxbone_0.1.0_all.deb`. It depends on `python3 (>= 3.10)` and `python3-pygame (>= 2.1)`.

**Project layout**

```
tuxbone/               game package (python3 -m tuxbone)
  backbone.py            rules engine: deal, moves, passes, undo, hints, stuck detection (pure Python)
  cards.py               card images (pre-rendered art + corner indices in Baloo 2)
  i18n.py                Hungarian / English strings
  storage.py             settings / statistics / saved game JSON
  audio.py               sound effects + music (silent fallback)
  app.py, ui.py, theme.py, resources.py   pygame front end
  assets/                fonts (OFL), cards, penguins, icons, sounds, music (CC0)
tools/make_assets.py     regenerates all artwork (cards, Joker-Tux, icons) from SVG code
tools/make_sounds.py     synthesizes all sound effects + music
tools/screenshots.py     headless screenshots
data/                    desktop entry + icons
packaging/               build_deb.sh, launcher, man page, debian/
tests/                   pytest suite (rules, hints, saves, audio, UI)
```

License: MIT © 2026 Siposs Attila (code); assets see [CREDITS.md](CREDITS.md).
