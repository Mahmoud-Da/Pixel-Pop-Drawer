"""Offline prompt classification and deterministic design choices."""

from __future__ import annotations

import hashlib
import random

from ..common.models import Palette
from ..common.theme import PALETTES


def classify_prompt(prompt: str) -> str:
    """Map friendly user text to a built-in design."""
    text = prompt.strip().lower()
    if any(word in text for word in ("pikachu", "picachu", "picacho", "pokemon")):
        return "pikachu"
    if any(word in text for word in ("assassin", "creed", "ezio")):
        return "creed"
    return "generated" if text else "random"


def prompt_seed(prompt: str) -> int:
    """Create a stable random seed, avoiding Python's randomized hash()."""
    digest = hashlib.sha256(prompt.strip().lower().encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def generated_category(prompt: str) -> str:
    text = prompt.lower()
    keyword_groups = (
        ("space", ("space", "rocket", "planet", "moon", "star", "galaxy", "alien")),
        (
            "animal",
            ("animal", "cat", "dog", "bear", "fox", "lion", "tiger", "bunny", "bird"),
        ),
        ("nature", ("nature", "flower", "tree", "leaf", "garden", "forest", "plant")),
        (
            "food",
            ("food", "burger", "pizza", "cake", "coffee", "fruit", "taco", "donut"),
        ),
        ("music", ("music", "song", "guitar", "piano", "drum", "dance", "dj")),
        ("tech", ("tech", "robot", "computer", "code", "game", "phone", "ai")),
        ("vehicle", ("car", "truck", "bike", "train", "plane", "vehicle")),
        ("love", ("love", "heart", "romance", "valentine")),
    )
    for category, keywords in keyword_groups:
        if any(word in text for word in keywords):
            return category
    return "monogram"


def generated_palette(prompt: str, rng: random.Random) -> Palette:
    text = prompt.lower()
    color_palettes = (
        ("red", Palette("#FF365E", "#FFD400", "#6F42FF")),
        ("blue", Palette("#159BFF", "#FFE03B", "#FF4F88")),
        ("green", Palette("#18CF83", "#FFCE32", "#7259FF")),
        ("yellow", Palette("#FFD82E", "#FF496C", "#2764FF")),
        ("purple", Palette("#855CFF", "#45E6D0", "#FFD229")),
        ("pink", Palette("#FF55A5", "#FFE04A", "#4B67FF")),
        ("orange", Palette("#FF7B22", "#24E0B2", "#744DFF")),
        ("black", Palette("#252A35", "#FF3D5D", "#FFF4D7")),
    )
    for color, palette in color_palettes:
        if color in text:
            return palette
    return rng.choice(PALETTES)
