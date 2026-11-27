#!/usr/bin/env python3
"""Generate TuxBone's original artwork: the penguin-themed playing cards
(faces, back, the Joker-Tux hint card), penguin mascots, UI icons and the
application icon (SVG sources + PNG renders).

Everything this script produces is original work for TuxBone and is
released under CC0 1.0 (public domain dedication). Re-run after editing:

    pip install cairosvg
    python3 tools/make_assets.py
"""
from pathlib import Path

import cairosvg

HERE = Path(__file__).resolve().parent

ROOT = HERE.parent / "tuxbone" / "assets"
PNG_SIZE = 256
OUTLINE = "#4a3d6b"

# (file id, body colour, body outline, accessory id, mood)
PENGUINS = [
    ("penguin", "#3b4060", "#262a40", "sailor", "normal"),
    ("penguin_happy", "#3b4060", "#262a40", "sailor", "happy"),
    ("penguin_sad", "#3b4060", "#262a40", "sailor", "sad"),
    ("penguin_jester", "#3b4060", "#262a40", "jester", "happy"),
    ("penguin_crown", "#3b4060", "#262a40", "crown", "happy"),
]

ACCESSORIES = {
    "jester": """
      <path d="M58 58 Q50 30 18 22 Q40 44 44 60 Z" fill="#ff5d8f" stroke="#c9184a" stroke-width="4" stroke-linejoin="round"/>
      <path d="M142 58 Q150 30 182 22 Q160 44 156 60 Z" fill="#5cb8ff" stroke="#2f6fb8" stroke-width="4" stroke-linejoin="round"/>
      <path d="M62 58 Q70 20 100 -4 Q130 20 138 58 Z" fill="#ffd23f" stroke="#e09f00" stroke-width="4" stroke-linejoin="round"/>
      <path d="M48 52 Q100 38 152 52 L152 64 Q100 50 48 64 Z" fill="#9b5de5" stroke="#5a189a" stroke-width="4" stroke-linejoin="round"/>
      <circle cx="18" cy="22" r="8" fill="#ffe66d" stroke="#e09f00" stroke-width="3"/>
      <circle cx="182" cy="22" r="8" fill="#ffe66d" stroke="#e09f00" stroke-width="3"/>
      <circle cx="100" cy="-4" r="8" fill="#80ed99" stroke="#38a169" stroke-width="3"/>""",
    "sailor": """
      <path d="M52 56 Q56 22 100 20 Q144 22 148 56 Z" fill="#ffffff" stroke="#4a6fa5" stroke-width="4" stroke-linejoin="round"/>
      <rect x="46" y="48" width="108" height="16" rx="8" fill="#5cb8ff" stroke="#2f6fb8" stroke-width="4"/>
      <path d="M100 28 l3 7 8 1 -6 5 2 8 -7 -4 -7 4 2 -8 -6 -5 8 -1 Z" fill="#ffd60a" stroke="#d39e00" stroke-width="2" stroke-linejoin="round"/>
      <path d="M148 58 Q164 64 160 78" fill="none" stroke="#2f6fb8" stroke-width="5" stroke-linecap="round"/>""",
    "float": """
      <path d="M52 56 Q56 22 100 20 Q144 22 148 56 Z" fill="#ffffff" stroke="#4a6fa5" stroke-width="4" stroke-linejoin="round"/>
      <rect x="46" y="48" width="108" height="16" rx="8" fill="#5cb8ff" stroke="#2f6fb8" stroke-width="4"/>
      <ellipse cx="100" cy="150" rx="78" ry="26" fill="none" stroke="#2f6fb8" stroke-width="30"/>
      <ellipse cx="100" cy="150" rx="78" ry="26" fill="none" stroke="#ff7aa2" stroke-width="22"/>
      <path d="M40 160 Q46 172 58 174 M142 174 Q156 172 162 160 M96 176 H106" fill="none" stroke="#ffffff" stroke-width="22"/>
      <path d="M22 150 Q22 128 50 124" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity="0.8"/>""",
    "bowtie": """
      <g transform="translate(100 120)">
        <path d="M0 0 L-24 -13 Q-29 0 -24 13 Z" fill="#ff4d6d" stroke="#c9184a" stroke-width="3" stroke-linejoin="round"/>
        <path d="M0 0 L24 -13 Q29 0 24 13 Z" fill="#ff4d6d" stroke="#c9184a" stroke-width="3" stroke-linejoin="round"/>
        <circle r="7" fill="#ff758f" stroke="#c9184a" stroke-width="3"/>
      </g>""",
    "beanie": """
      <path d="M50 58 Q52 12 100 10 Q148 12 150 58 Z" fill="#4cc9f0" stroke="#277da1" stroke-width="4" stroke-linejoin="round"/>
      <path d="M62 30 Q100 18 138 30" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round"/>
      <rect x="44" y="50" width="112" height="20" rx="10" fill="#ffffff" stroke="#277da1" stroke-width="4"/>
      <circle cx="100" cy="10" r="13" fill="#ffffff" stroke="#277da1" stroke-width="4"/>""",
    "party": """
      <path d="M72 56 L100 -2 L128 56 Z" fill="#9b5de5" stroke="#5a189a" stroke-width="4" stroke-linejoin="round"/>
      <path d="M82 36 L118 36 M77 47 L123 47 M89 20 L111 20" stroke="#fee440" stroke-width="6" stroke-linecap="round"/>
      <circle cx="100" cy="0" r="10" fill="#00f5d4" stroke="#00a896" stroke-width="4"/>""",
    "headphones": """
      <path d="M44 86 Q44 20 100 20 Q156 20 156 86" fill="none" stroke="#ff4d8d" stroke-width="10" stroke-linecap="round"/>
      <rect x="28" y="72" width="26" height="40" rx="12" fill="#ff4d8d" stroke="#b5179e" stroke-width="4"/>
      <rect x="146" y="72" width="26" height="40" rx="12" fill="#ff4d8d" stroke="#b5179e" stroke-width="4"/>""",
    "sprout": """
      <path d="M100 48 Q98 30 100 18" fill="none" stroke="#2d6a4f" stroke-width="6" stroke-linecap="round"/>
      <path d="M100 26 Q74 2 58 20 Q76 38 100 26 Z" fill="#95d5b2" stroke="#2d6a4f" stroke-width="4" stroke-linejoin="round"/>
      <path d="M100 22 Q124 -4 144 12 Q126 34 100 22 Z" fill="#b7e4c7" stroke="#2d6a4f" stroke-width="4" stroke-linejoin="round"/>
      <circle cx="58" cy="122" r="0" fill="none"/>""",
    "crown": """
      <path d="M62 56 L58 14 L80 34 L100 6 L120 34 L142 14 L138 56 Z" fill="#ffd60a" stroke="#d39e00" stroke-width="4" stroke-linejoin="round"/>
      <circle cx="100" cy="40" r="7" fill="#ff4d6d" stroke="#c9184a" stroke-width="3"/>
      <circle cx="76" cy="44" r="5" fill="#4cc9f0" stroke="#277da1" stroke-width="3"/>
      <circle cx="124" cy="44" r="5" fill="#80ed99" stroke="#38a169" stroke-width="3"/>""",
    "wizard": """
      <path d="M48 60 Q100 44 152 60 Q160 66 150 70 Q100 58 50 70 Q40 66 48 60 Z" fill="#3a3f9e" stroke="#23266b" stroke-width="4" stroke-linejoin="round"/>
      <path d="M64 60 Q86 30 96 -2 Q110 16 136 58 Z" fill="#4a52c9" stroke="#23266b" stroke-width="4" stroke-linejoin="round"/>
      <path d="M100 22 l4 9 10 1 -8 6 3 10 -9 -6 -9 6 3 -10 -8 -6 10 -1 Z" fill="#ffd60a" stroke="#d39e00" stroke-width="2" stroke-linejoin="round"/>""",
    "bow": """
      <g transform="translate(128 40) rotate(18)">
        <path d="M0 0 Q-30 -26 -36 0 Q-30 26 0 0 Z" fill="#ffd23f" stroke="#e09f00" stroke-width="4" stroke-linejoin="round"/>
        <path d="M0 0 Q30 -26 36 0 Q30 26 0 0 Z" fill="#ffd23f" stroke="#e09f00" stroke-width="4" stroke-linejoin="round"/>
        <circle r="8" fill="#ffe66d" stroke="#e09f00" stroke-width="4"/>
      </g>""",
    "tophat": """
      <rect x="46" y="48" width="108" height="14" rx="7" fill="#2b2d42" stroke="#14151f" stroke-width="4"/>
      <rect x="66" y="0" width="68" height="54" rx="6" fill="#2b2d42" stroke="#14151f" stroke-width="4"/>
      <rect x="66" y="34" width="68" height="12" fill="#ff8fab"/>""",
}


def penguin_svg(body: str, outline: str, accessory: str, mood: str = "normal", extra: str = "") -> str:
    acc = ACCESSORIES[accessory]
    # Accessories that sit *under* the head outline (headphones band) are drawn first.
    if mood == "happy":
        eyes = """  <path d="M74 86 Q84 72 94 86" fill="none" stroke="#1d1d2c" stroke-width="5" stroke-linecap="round"/>
  <path d="M106 86 Q116 72 126 86" fill="none" stroke="#1d1d2c" stroke-width="5" stroke-linecap="round"/>"""
    elif mood == "sad":
        eyes = """  <ellipse cx="84" cy="84" rx="8" ry="9" fill="#1d1d2c"/>
  <ellipse cx="116" cy="84" rx="8" ry="9" fill="#1d1d2c"/>
  <circle cx="86" cy="80" r="3" fill="#ffffff"/><circle cx="118" cy="80" r="3" fill="#ffffff"/>
  <path d="M72 70 L92 64 M128 70 L108 64" stroke="#1d1d2c" stroke-width="4" stroke-linecap="round"/>
  <path d="M124 94 Q130 104 124 108 Q118 104 124 94 Z" fill="#7cc6fe" stroke="#3a86ff" stroke-width="2"/>"""
    else:
        eyes = """  <ellipse cx="84" cy="82" rx="9" ry="11" fill="#1d1d2c"/>
  <ellipse cx="116" cy="82" rx="9" ry="11" fill="#1d1d2c"/>
  <circle cx="87" cy="77" r="3.6" fill="#ffffff"/>
  <circle cx="119" cy="77" r="3.6" fill="#ffffff"/>"""
    behind = acc if accessory == "headphones" else ""
    front = "" if accessory == "headphones" else acc
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -8 200 212" width="{PNG_SIZE}" height="{PNG_SIZE}">
  <ellipse cx="100" cy="196" rx="62" ry="7" fill="#000000" opacity="0.12"/>
  {behind}
  <!-- feet -->
  <ellipse cx="72" cy="186" rx="24" ry="10" fill="#ffa62b" stroke="#e07b00" stroke-width="4"/>
  <ellipse cx="128" cy="186" rx="24" ry="10" fill="#ffa62b" stroke="#e07b00" stroke-width="4"/>
  <!-- wings -->
  <ellipse cx="42" cy="128" rx="16" ry="38" transform="rotate(18 42 128)" fill="{body}" stroke="{outline}" stroke-width="4"/>
  <ellipse cx="158" cy="128" rx="16" ry="38" transform="rotate(-18 158 128)" fill="{body}" stroke="{outline}" stroke-width="4"/>
  <!-- body -->
  <path d="M100 40 C146 40 162 84 162 124 C162 166 136 184 100 184 C64 184 38 166 38 124 C38 84 54 40 100 40 Z"
        fill="{body}" stroke="{outline}" stroke-width="4"/>
  <!-- belly + face -->
  <path d="M100 92 C130 92 142 116 142 140 C142 164 124 176 100 176 C76 176 58 164 58 140 C58 116 70 92 100 92 Z" fill="#fffdf7"/>
  <ellipse cx="82" cy="82" rx="21" ry="24" fill="#fffdf7"/>
  <ellipse cx="118" cy="82" rx="21" ry="24" fill="#fffdf7"/>
{eyes}
  <!-- cheeks -->
  <ellipse cx="68" cy="102" rx="9" ry="6" fill="#ff8fab" opacity="0.65"/>
  <ellipse cx="132" cy="102" rx="9" ry="6" fill="#ff8fab" opacity="0.65"/>
  <!-- beak -->
  <path d="M86 98 Q100 90 114 98 Q108 112 100 113 Q92 112 86 98 Z" fill="#ffb627" stroke="#e07b00" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M90 102 Q100 106 110 102" fill="none" stroke="#e07b00" stroke-width="2.5" stroke-linecap="round"/>
  {extra}
  {front}
</svg>"""


# ----------------------------------------------------------------- UI icons
BASE_ICONS = {
    "heart": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M50 88 C20 66 6 50 6 32 C6 18 17 8 30 8 C40 8 46 14 50 22 C54 14 60 8 70 8 C83 8 94 18 94 32 C94 50 80 66 50 88 Z"
        fill="#ff5d8f" stroke="#c9184a" stroke-width="5" stroke-linejoin="round"/>
  <path d="M24 26 Q28 18 36 18" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="0.8"/>
</svg>""",
    "music": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M38 22 L82 12 L82 66" fill="none" stroke="#ffffff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>
  <path d="M38 22 L38 74" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>
  <path d="M38 30 L82 20" stroke="#ffffff" stroke-width="12"/>
  <ellipse cx="27" cy="76" rx="15" ry="11" transform="rotate(-20 27 76)" fill="#ffffff"/>
  <ellipse cx="71" cy="68" rx="15" ry="11" transform="rotate(-20 71 68)" fill="#ffffff"/>
</svg>""",
    "music_off": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <g opacity="0.75">
  <path d="M38 22 L82 12 L82 66" fill="none" stroke="#ffffff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>
  <path d="M38 22 L38 74" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>
  <path d="M38 30 L82 20" stroke="#ffffff" stroke-width="12"/>
  <ellipse cx="27" cy="76" rx="15" ry="11" transform="rotate(-20 27 76)" fill="#ffffff"/>
  <ellipse cx="71" cy="68" rx="15" ry="11" transform="rotate(-20 71 68)" fill="#ffffff"/>
  </g>
  <path d="M12 12 L88 88" stroke="#ff4d6d" stroke-width="12" stroke-linecap="round"/>
</svg>""",
    "speaker": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M10 38 L28 38 L50 18 L50 82 L28 62 L10 62 Z" fill="#ffffff" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"/>
  <path d="M62 36 Q72 50 62 64" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round"/>
  <path d="M72 24 Q92 50 72 76" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round"/>
</svg>""",
    "speaker_off": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M10 38 L28 38 L50 18 L50 82 L28 62 L10 62 Z" fill="#ffffff" stroke="#ffffff" stroke-width="6" stroke-linejoin="round" opacity="0.75"/>
  <path d="M64 36 L88 64 M88 36 L64 64" stroke="#ff4d6d" stroke-width="10" stroke-linecap="round"/>
</svg>""",
    "gear": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <g fill="#ffffff">
    <circle cx="50" cy="50" r="28"/>
    <g id="t"><rect x="42" y="6" width="16" height="22" rx="4"/></g>
    <use href="#t" transform="rotate(45 50 50)"/><use href="#t" transform="rotate(90 50 50)"/>
    <use href="#t" transform="rotate(135 50 50)"/><use href="#t" transform="rotate(180 50 50)"/>
    <use href="#t" transform="rotate(225 50 50)"/><use href="#t" transform="rotate(270 50 50)"/>
    <use href="#t" transform="rotate(315 50 50)"/>
  </g>
  <circle cx="50" cy="50" r="11" fill="#b291ff"/>
</svg>""",
    "question": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M30 34 Q30 12 50 12 Q72 12 72 32 Q72 46 56 52 Q50 55 50 64" fill="none" stroke="#ffffff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="50" cy="84" r="8" fill="#ffffff"/>
</svg>""",
    "star": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="128" height="128">
  <path d="M50 6 L62 36 L94 38 L69 58 L78 90 L50 72 L22 90 L31 58 L6 38 L38 36 Z" fill="#ffd60a" stroke="#e09f00" stroke-width="5" stroke-linejoin="round"/>
  <path d="M40 40 L46 30" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>
</svg>""",
    "snowflake": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="64" height="64">
  <g stroke="#ffffff" stroke-width="7" stroke-linecap="round" fill="none">
    <path d="M50 8 L50 92 M14 29 L86 71 M14 71 L86 29"/>
    <path d="M40 16 L50 26 L60 16 M40 84 L50 74 L60 84"/>
  </g>
</svg>""",
}


def _icon(inner: str, size=128) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="{size}" height="{size}">'
            f'<g stroke="{OUTLINE}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">{inner}</g></svg>')


UI_ICONS = {
    "eye": _icon("""<path d="M6 50 Q50 6 94 50 Q50 94 6 50 Z" fill="#ffffff"/><circle cx="50" cy="50" r="17" fill="#5cb8ff"/>
        <circle cx="50" cy="50" r="7" fill="#4a3d6b" stroke="none"/><circle cx="56" cy="44" r="4" fill="#ffffff" stroke="none"/>"""),
    "restart": _icon("""<path d="M76 34 A32 32 0 1 0 82 56" fill="none" stroke="#ffffff" stroke-width="12"/>
        <path d="M60 18 L84 30 L70 50 Z" fill="#ffffff" stroke="#ffffff" stroke-width="4"/>""").replace(f'stroke="{OUTLINE}"', 'stroke="#ffffff"', 1),
    "pause": _icon("""<rect x="22" y="16" width="20" height="68" rx="6" fill="#ffffff"/><rect x="58" y="16" width="20" height="68" rx="6" fill="#ffffff"/>"""),
    "lock": _icon("""<path d="M30 46 V32 Q30 12 50 12 Q70 12 70 32 V46" fill="none" stroke-width="10"/>
        <rect x="18" y="44" width="64" height="46" rx="10" fill="#d8ccf2"/><circle cx="50" cy="64" r="7" fill="#4a3d6b" stroke="none"/>
        <rect x="47" y="64" width="6" height="14" rx="3" fill="#4a3d6b" stroke="none"/>"""),
    "trophy": _icon("""<path d="M28 12 H72 V36 Q72 62 50 62 Q28 62 28 36 Z" fill="#ffd166"/>
        <path d="M28 20 H14 Q12 40 30 46 M72 20 H86 Q88 40 70 46" fill="none" stroke-width="6"/>
        <path d="M42 62 H58 L60 76 H40 Z" fill="#ffd166"/><rect x="28" y="76" width="44" height="14" rx="4" fill="#ff9f7a"/>"""),
    "home": _icon("""<path d="M10 50 L50 12 L90 50" fill="none" stroke-width="8"/><path d="M22 46 V88 H78 V46 L50 20 Z" fill="#ffd6a5"/>
        <rect x="42" y="62" width="16" height="26" fill="#ff8fab"/>"""),
    "globe": _icon("""<circle cx="50" cy="50" r="40" fill="#9bf6ff"/><path d="M10 50 H90 M50 10 Q28 50 50 90 Q72 50 50 10" fill="none" stroke-width="4"/>
        <path d="M18 30 H82 M18 70 H82" stroke-width="3"/>"""),
    "arrow_left": _icon("""<path d="M64 14 L28 50 L64 86" fill="none" stroke-width="14"/><path d="M64 14 L28 50 L64 86" fill="none" stroke="#ffffff" stroke-width="5"/>"""),
    "arrow_right": _icon("""<path d="M36 14 L72 50 L36 86" fill="none" stroke-width="14"/><path d="M36 14 L72 50 L36 86" fill="none" stroke="#ffffff" stroke-width="5"/>"""),
    "star_empty": _icon("""<path d="M50 6 L62 36 L94 38 L69 58 L78 90 L50 72 L22 90 L31 58 L6 38 L38 36 Z" fill="#efe8fb" stroke="#c9b6f2"/>"""),
    "drop": _icon("""<path d="M50 6 Q80 46 80 62 A30 30 0 0 1 20 62 Q20 46 50 6 Z" fill="#7cc6fe"/>
        <path d="M34 60 Q34 74 46 80" fill="none" stroke="#ffffff" stroke-width="6"/>"""),
    "steps": _icon("""<ellipse cx="34" cy="62" rx="14" ry="20" fill="#ffb627"/><ellipse cx="66" cy="38" rx="14" ry="20" fill="#ffb627"/>
        <circle cx="26" cy="36" r="5" fill="#ffb627"/><circle cx="36" cy="33" r="5" fill="#ffb627"/><circle cx="45" cy="37" r="5" fill="#ffb627"/>
        <circle cx="58" cy="12" r="5" fill="#ffb627"/><circle cx="68" cy="9" r="5" fill="#ffb627"/><circle cx="77" cy="13" r="5" fill="#ffb627"/>"""),
    "palette": _icon("""<path d="M50 8 Q92 8 92 46 Q92 64 74 62 Q60 60 62 72 Q64 90 48 90 Q8 88 8 50 Q8 8 50 8 Z" fill="#fff4d6"/>
        <circle cx="30" cy="40" r="8" fill="#ff7aa2"/><circle cx="48" cy="26" r="8" fill="#ffd166"/>
        <circle cx="70" cy="32" r="8" fill="#5cb8ff"/><circle cx="28" cy="64" r="8" fill="#66ce76"/>"""),
}


UI_ICONS.update({
    "undo": _icon("""<path d="M30 40 H64 Q86 40 86 62 Q86 84 64 84 H40" fill="none" stroke="#ffffff" stroke-width="12"/>
        <path d="M38 18 L12 40 L38 62 Z" fill="#ffffff" stroke="#ffffff" stroke-width="6"/>""").replace(f'stroke="{OUTLINE}"', 'stroke="#ffffff"', 1),
    "bulb": _icon("""<path d="M50 8 Q80 8 80 38 Q80 54 66 64 V74 H34 V64 Q20 54 20 38 Q20 8 50 8 Z" fill="#fff3a3"/>
        <rect x="34" y="74" width="32" height="10" rx="3" fill="#d8ccf2"/><rect x="38" y="84" width="24" height="9" rx="4" fill="#d8ccf2"/>
        <path d="M40 40 Q50 52 60 40" fill="none" stroke="#ffb627" stroke-width="5"/>"""),
    "cards": _icon("""<rect x="14" y="20" width="44" height="62" rx="8" fill="#ffffff" transform="rotate(-14 36 51)"/>
        <rect x="42" y="16" width="44" height="62" rx="8" fill="#ffffff" transform="rotate(10 64 47)"/>
        <path d="M64 36 C58 30 50 34 52 42 C54 48 64 54 64 54 C64 54 74 48 76 42 C78 34 70 30 64 36 Z" fill="#ff5d8f" stroke="#c9184a" stroke-width="3" transform="rotate(10 64 47)"/>"""),
    "wand": _icon("""<path d="M18 86 L62 42" stroke-width="14"/><path d="M18 86 L62 42" stroke="#ffffff" stroke-width="6"/>
        <path d="M72 8 L77 22 L92 24 L80 33 L84 48 L72 39 L60 48 L64 33 L52 24 L67 22 Z" fill="#ffd60a"/>"""),
    "clock": _icon("""<circle cx="50" cy="50" r="40" fill="#ffffff"/><path d="M50 26 V50 L66 60" fill="none" stroke-width="7"/>"""),
    "stock": _icon("""<path d="M76 34 A32 32 0 1 0 82 56" fill="none" stroke="#ffffff" stroke-width="12"/>
        <path d="M60 18 L84 30 L70 50 Z" fill="#ffffff" stroke="#ffffff" stroke-width="4"/>""").replace(f'stroke="{OUTLINE}"', 'stroke="#ffffff"', 1),
})

# ------------------------------------------------------------------ cards
CARD_W, CARD_H = 160, 224          # rendered at 2x of the in-game 80 x 112 px
SUIT_IDS = "hdcs"
SUIT_PATHS = {
    "h": '<path d="M50 90 C20 68 4 52 4 32 C4 17 16 6 30 6 C40 6 46 12 50 20 C54 12 60 6 70 6 C84 6 96 17 96 32 C96 52 80 68 50 90 Z"/>',
    "d": '<path d="M50 2 Q66 30 90 50 Q66 70 50 98 Q34 70 10 50 Q34 30 50 2 Z"/>',
    "c": '<g><circle cx="50" cy="27" r="21"/><circle cx="27" cy="56" r="21"/><circle cx="73" cy="56" r="21"/>'
         '<path d="M44 50 Q44 82 30 96 H70 Q56 82 56 50 Z"/></g>',
    "s": '<path d="M50 4 C64 30 96 44 96 64 C96 80 82 88 70 86 C61 85 56 80 54 75 Q56 88 68 96 H32 Q44 88 46 75 '
         'C44 80 39 85 30 86 C18 88 4 80 4 64 C4 44 36 30 50 4 Z"/>',
}
SUIT_COLORS = {"h": ("#f2456f", "#c11d48"), "d": ("#ff8a1f", "#d0620a"),
               "c": ("#22a865", "#117a44"), "s": ("#4b4fa8", "#2c2f74")}
SUIT_TINTS = {"h": "#ffe3ea", "d": "#ffeedb", "c": "#dcf5e7", "s": "#e4e5fb"}


def suit_svg(s: str, cx: float, cy: float, size: float, rot: float = 0, gloss=True) -> str:
    fill, edge = SUIT_COLORS[s]
    k = size / 100
    shine = ('<ellipse cx="32" cy="30" rx="10" ry="6" fill="#ffffff" opacity="0.55" transform="rotate(-35 32 30)"/>'
             if gloss else "")
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({k}) translate(-50 -50)" fill="{fill}" '
            f'stroke="{edge}" stroke-width="{max(3, 5 / max(k, 0.2)):.1f}" stroke-linejoin="round">{SUIT_PATHS[s]}'
            f'<g stroke="none">{shine}</g></g>')


def card_frame(inner: str, bg="#fffdf8", edge="#d8cbee") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" width="{CARD_W}" height="{CARD_H}">
  <rect x="2" y="2" width="{CARD_W - 4}" height="{CARD_H - 4}" rx="16" fill="{bg}" stroke="{edge}" stroke-width="3"/>
  {inner}
</svg>"""


# pip positions inside the art area; the in-game corner indices (rank over suit, both top corners) sit above it
_X = (58, 80, 102)
_T, _B = 84, 192
_M = (_T + _B) // 2
_R4 = (84, 120, 156, 192)
_PIPS = {
    2: [(_X[1], _T), (_X[1], _B)],
    3: [(_X[1], _T), (_X[1], _M), (_X[1], _B)],
    4: [(_X[0], _T), (_X[2], _T), (_X[0], _B), (_X[2], _B)],
    5: [(_X[0], _T), (_X[2], _T), (_X[1], _M), (_X[0], _B), (_X[2], _B)],
    6: [(_X[0], _T), (_X[2], _T), (_X[0], _M), (_X[2], _M), (_X[0], _B), (_X[2], _B)],
    7: [(_X[0], _T), (_X[2], _T), (_X[1], (_T + _M) // 2), (_X[0], _M), (_X[2], _M), (_X[0], _B), (_X[2], _B)],
    8: [(_X[0], _T), (_X[2], _T), (_X[1], (_T + _M) // 2), (_X[0], _M), (_X[2], _M), (_X[1], (_M + _B) // 2),
        (_X[0], _B), (_X[2], _B)],
    9: [(x, y) for y in _R4 for x in (_X[0], _X[2])] + [(_X[1], _M)],
    10: [(x, y) for y in _R4 for x in (_X[0], _X[2])] + [(_X[1], 102), (_X[1], 174)],
}


def _nested_penguin(svg: str, x, y, w, h) -> str:
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 -8 200 212">{inner}</svg>'


def face_svg(s: str, r: int) -> str:
    tint = SUIT_TINTS[s]
    if r == 1:
        peng = penguin_svg("#3b4060", "#262a40", "sailor", "happy")
        inner = (f'<circle cx="80" cy="140" r="50" fill="{tint}"/>' + suit_svg(s, 80, 134, 68)
                 + _nested_penguin(peng, 94, 164, 42, 46))
    elif r <= 10:
        pips = "".join(suit_svg(s, x, y, 24, 180 if y > _M else 0, gloss=False) for x, y in _PIPS[r])
        inner = pips
    else:
        acc = {11: "beanie", 12: "bow", 13: "crown"}[r]
        emblem = suit_svg(s, 100, 146, 34)
        peng = penguin_svg("#3b4060", "#262a40", acc, "happy", extra=emblem)
        fill, edge = SUIT_COLORS[s]
        inner = (f'<rect x="26" y="80" width="108" height="134" rx="12" fill="{tint}" stroke="{fill}" stroke-width="3"/>'
                 + _nested_penguin(peng, 30, 84, 100, 126))
    return card_frame(inner)


def back_svg() -> str:
    flakes = []
    for row in range(7):
        for col in range(5):
            x = 22 + col * 29 + (14 if row % 2 else 0)
            y = 22 + row * 30
            if x > 146:
                continue
            flakes.append(f'<g transform="translate({x} {y}) scale(0.11) translate(-50 -50)" stroke="#ffffff" '
                          f'stroke-width="9" stroke-linecap="round" fill="none" opacity="0.7">'
                          f'<path d="M50 8 L50 92 M14 29 L86 71 M14 71 L86 29"/></g>')
    peng = penguin_svg("#3b4060", "#262a40", "beanie", "happy")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" width="{CARD_W}" height="{CARD_H}">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#8fd0ff"/><stop offset="1" stop-color="#c3a9ff"/></linearGradient></defs>
  <rect x="2" y="2" width="{CARD_W - 4}" height="{CARD_H - 4}" rx="16" fill="url(#g)" stroke="#8a74d6" stroke-width="3"/>
  <rect x="10" y="10" width="{CARD_W - 20}" height="{CARD_H - 20}" rx="10" fill="none" stroke="#ffffff" stroke-width="3" opacity="0.9"/>
  {''.join(flakes)}
  <circle cx="80" cy="112" r="44" fill="#ffffff" opacity="0.92"/>
  <circle cx="80" cy="112" r="44" fill="none" stroke="#ff8fab" stroke-width="4"/>
  {_nested_penguin(peng, 44, 70, 72, 80)}
</svg>"""


def joker_svg() -> str:
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="0.8"/>' for x, y, r, c in [
        (24, 30, 5, "#ff8fab"), (136, 34, 4, "#5cb8ff"), (30, 190, 4, "#ffd23f"), (132, 196, 6, "#80ed99"),
        (20, 110, 3, "#b284fa"), (142, 120, 4, "#ff9f1c"), (118, 66, 3, "#ff5d8f"), (40, 150, 3, "#5cb8ff")])
    peng = penguin_svg("#3b4060", "#262a40", "jester", "happy")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" width="{CARD_W}" height="{CARD_H}">
  <defs><linearGradient id="j" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff6cf"/><stop offset="1" stop-color="#ffe0f0"/></linearGradient></defs>
  <rect x="2" y="2" width="{CARD_W - 4}" height="{CARD_H - 4}" rx="16" fill="url(#j)" stroke="#e09f00" stroke-width="4"/>
  <rect x="10" y="10" width="{CARD_W - 20}" height="{CARD_H - 20}" rx="10" fill="none" stroke="#ffb627" stroke-width="2" stroke-dasharray="6 5"/>
  {dots}
  {_nested_penguin(peng, 10, 30, 140, 168)}
  <path d="M80 182 l5 11 12 1 -9 8 3 12 -11 -6 -11 6 3 -12 -9 -8 12 -1 Z" fill="#ffd60a" stroke="#e09f00" stroke-width="2.5" stroke-linejoin="round"/>
</svg>"""


def app_icon_svg() -> str:
    """Three fanned cards (back, Ace of hearts, Joker-Tux) - the application icon."""
    def nested(svg, x, y, w, h, rot):
        inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
        return (f'<g transform="rotate({rot} {x + w / 2} {y + h})"><svg x="{x}" y="{y}" width="{w}" height="{h}" '
                f'viewBox="0 0 {CARD_W} {CARD_H}">{inner}</svg></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">
  <rect x="8" y="8" width="240" height="240" rx="56" fill="#e6f3ff"/>
  <rect x="8" y="8" width="240" height="240" rx="56" fill="none" stroke="#c9b6f2" stroke-width="8"/>
  {nested(back_svg(), 52, 40, 110, 154, -22)}
  {nested(face_svg("h", 1), 73, 36, 110, 154, 0)}
  {nested(joker_svg(), 94, 40, 110, 154, 22)}
</svg>"""


def render(svg: str, out: Path, w=None, h=None) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=w, output_height=h)


def write_gray(src: Path, dst: Path) -> None:
    """Desaturated, lighter copy (the empty state of the filling Joker-Tux hint card)."""
    import numpy as np
    import pygame
    img = pygame.image.load(str(src))
    rgb = pygame.surfarray.array3d(img).astype(float)
    alpha = pygame.surfarray.array_alpha(img)
    lum = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    lum = 150 + lum * 0.42                      # washed-out light grey-lilac
    out = np.stack([lum, lum * 0.98, lum * 1.04], axis=-1).clip(0, 255).astype("uint8")
    surf = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    pygame.surfarray.blit_array(surf, out)
    pygame.surfarray.pixels_alpha(surf)[:] = alpha
    pygame.image.save(surf, str(dst))


def main() -> None:
    for d in ("penguins", "icons", "svg", "cards"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    for old in (ROOT / "icons").glob("*.png"):
        old.unlink()
    for old in (ROOT / "svg").glob("*.svg"):
        old.unlink()
    for pid, body, outline, acc, mood in PENGUINS:
        svg = penguin_svg(body, outline, acc, mood)
        (ROOT / "svg" / f"{pid}.svg").write_text(svg, encoding="utf-8")
        render(svg, ROOT / "penguins" / f"{pid}.png", PNG_SIZE, PNG_SIZE)
    for name, svg in {**BASE_ICONS, **UI_ICONS}.items():
        (ROOT / "svg" / f"{name}.svg").write_text(svg, encoding="utf-8")
        render(svg, ROOT / "icons" / f"{name}.png", 128, 128)
    for s in SUIT_IDS:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="64" height="64">{suit_svg(s, 50, 50, 92)}</svg>'
        render(svg, ROOT / "cards" / f"suit_{s}.png", 64, 64)
        for r in range(1, 14):
            render(face_svg(s, r), ROOT / "cards" / f"{s}{r}.png", CARD_W, CARD_H)
    render(back_svg(), ROOT / "cards" / "back.png", CARD_W, CARD_H)
    (ROOT / "svg" / "card_back.svg").write_text(back_svg(), encoding="utf-8")
    render(joker_svg(), ROOT / "cards" / "joker.png", CARD_W, CARD_H)
    (ROOT / "svg" / "joker_tux.svg").write_text(joker_svg(), encoding="utf-8")
    write_gray(ROOT / "cards" / "joker.png", ROOT / "cards" / "joker_gray.png")
    app = app_icon_svg()
    render(app, ROOT / "icons" / "tuxbone.png", 128, 128)
    data = ROOT.parent.parent / "data" / "icons"
    data.mkdir(parents=True, exist_ok=True)
    (data / "tuxbone.svg").write_text(app, encoding="utf-8")
    for size in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        render(app, data / "hicolor" / f"{size}x{size}" / "apps" / "tuxbone.png", size, size)
    print("assets written to", ROOT)


if __name__ == "__main__":
    main()
