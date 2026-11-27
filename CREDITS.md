# Credits / Forrásmegjelölés

Author / Szerző: **Siposs Attila** <sipiatti@gmail.com>. The game, its artwork and audio were created using vibe coding, with the help of Grok Bot. / A játék (a grafikával és hangokkal együtt) vibe coding technikával, a Grok Bot segítségével készült.

| Asset | Files | Source | License |
|---|---|---|---|
| Playing cards: 52 penguin-themed faces (four-colour suits, penguin Jack / Queen / King with beanie / bow / crown, penguin on every Ace), card back, the **Joker-Tux** hint card and its grey "empty" version | `tuxbone/assets/cards/*.png`, `tuxbone/assets/svg/card_back.svg`, `joker_tux.svg` | Original artwork drawn as SVG code in `tools/make_assets.py` | **CC0 1.0** |
| Penguin sprites (normal / happy / sad / jester / crown) | `tuxbone/assets/penguins/*.png`, `tuxbone/assets/svg/*.svg` | Original artwork, `tools/make_assets.py` (Tux-*inspired*, not derived from Larry Ewing's Tux files) | **CC0 1.0** |
| UI icons (undo, bulb, wand, cards, stock, restart, pause, trophy, home, globe, gear, music, speaker, …) and the app icon | `tuxbone/assets/icons/*.png`, `data/icons/*` | Original artwork, `tools/make_assets.py` | **CC0 1.0** |
| Sound effects: click, hover, flip, place, found, shuffle, redeal, denied, hint, hint_gain, undo, victory, defeat | `tuxbone/assets/sounds/*.wav` | Original, synthesized from code (numpy) in `tools/make_sounds.py` | **CC0 1.0** |
| Music: "Pingvinpasziánsz" (menu loop, 108 BPM, C major) and "Jégcsigolyák" (gameplay loop, 84 BPM, D major / B minor) | `tuxbone/assets/music/menu.ogg`, `game.ogg` | Original compositions, synthesized by `tools/make_sounds.py` (ffmpeg/libvorbis used only as the encoder) | **CC0 1.0** |
| Font **Baloo 2** (500, 700, 800) | `tuxbone/assets/fonts/Baloo2-*.ttf` | Copyright 2019 The Baloo 2 Project Authors, https://github.com/EkType/Baloo2 | **SIL Open Font License 1.1**, `tuxbone/assets/fonts/OFL.txt` |
| Game engine | not bundled | pygame, https://www.pygame.org | LGPL 2.1 |

**Rules:** *Backbone* is a traditional two-pack patience of Victorian origin (described e.g. in David Parlett, *The Penguin Book of Patience*). TuxBone is an independent implementation and contains no third-party artwork, sounds or music.

"Tux" the Linux penguin was originally drawn by Larry Ewing using The GIMP. TuxBone's penguins are independent drawings in a similar spirit.
