"""Card images: pre-rendered penguin card art + corner indices drawn with the game font."""
from __future__ import annotations

import pygame

from . import theme
from .backbone import rank, suit
from .i18n import lang, rank_label
from .resources import font, image

CW, CH = theme.CARD_W, theme.CARD_H
SUIT_IDS = "hdcs"

_cache: dict[tuple, pygame.Surface] = {}


def _art(name: str, w: int = CW, h: int = CH) -> pygame.Surface:
    key = ("art", name, w, h)
    if key not in _cache:
        from .resources import _raw_image
        _cache[key] = pygame.transform.smoothscale(_raw_image(f"cards/{name}.png"), (w, h))
    return _cache[key]


def suit_icon(s: int, size: int) -> pygame.Surface:
    return image(f"cards/suit_{SUIT_IDS[s]}.png", size)


def _corner(surf: pygame.Surface, c: int, x: int, right: bool) -> None:
    s, r = suit(c), rank(c)
    col = theme.SUIT_COLORS[s]
    label = rank_label(r)
    size = 21 if len(label) == 1 else 19
    img = font(size, "black").render(label, True, col)
    if label == "10":
        img = pygame.transform.smoothscale(img, (int(img.get_width() * 0.82), img.get_height()))
    rect = img.get_rect()
    rect.top = -1
    if right:
        rect.right = x
    else:
        rect.left = x
    cx = rect.centerx
    surf.blit(img, rect)
    ic = suit_icon(s, 15)
    surf.blit(ic, ic.get_rect(midtop=(cx, 21)))


def face(c: int) -> pygame.Surface:
    """80 x 112 face of card ``c`` (both packs share the same art)."""
    key = ("face", c % 52, lang())
    if key not in _cache:
        s, r = suit(c), rank(c)
        surf = _art(f"{SUIT_IDS[s]}{r}").copy()
        _corner(surf, c, 4, right=False)
        _corner(surf, c, CW - 4, right=True)
        _cache[key] = surf
    return _cache[key]


def back() -> pygame.Surface:
    return _art("back")


def joker(w: int = CW, h: int = CH, gray: bool = False) -> pygame.Surface:
    return _art("joker_gray" if gray else "joker", w, h)


def rotated(surf: pygame.Surface, angle: float) -> pygame.Surface:
    key = ("rot", id(surf), angle)
    if key not in _cache:
        _cache[key] = pygame.transform.rotate(surf, angle)
    return _cache[key]


def shadow(w: int = CW, h: int = CH, alpha: int = 70) -> pygame.Surface:
    key = ("shadow", w, h, alpha)
    if key not in _cache:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (*theme.SHADOW, alpha), s.get_rect(), border_radius=9)
        _cache[key] = s
    return _cache[key]


def clear_cache() -> None:
    _cache.clear()
