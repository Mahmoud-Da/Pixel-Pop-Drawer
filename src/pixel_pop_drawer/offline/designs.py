"""Design planning for offline presets and validated online drawings."""

from __future__ import annotations

import random
from dataclasses import dataclass

from ..common.geometry import (
    SHAPES,
    Point,
    blob_points,
    burst_points,
    creed_badge_points,
    flower_points,
    pikachu_points,
    scale_points,
    star_points,
)
from ..common.models import OnlineDrawing, Palette
from ..common.theme import PALETTES, WHITE
from .prompts import generated_category, generated_palette, prompt_seed


@dataclass(frozen=True)
class DesignPlan:
    name: str
    palette: Palette
    points: list[Point]
    generated_kind: str = "monogram"


class DesignFactory:
    """Build canvas-ready design plans without knowing about Tkinter widgets."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def create(
        self,
        design_type: str,
        prompt: str,
        cx: float,
        cy: float,
        radius: float,
        online_drawing: OnlineDrawing | None = None,
    ) -> DesignPlan:
        if design_type == "pikachu":
            return DesignPlan(
                "PIKACHU",
                Palette("#FFD928", "#FF4057", "#6D4C41"),
                pikachu_points(cx, cy, radius, self.rng),
            )
        if design_type == "creed":
            return DesignPlan(
                "ASSASSIN'S CREED",
                Palette("#202634", "#D62035", WHITE),
                creed_badge_points(cx, cy, radius, self.rng),
            )
        if design_type == "generated":
            return self._generated(prompt, cx, cy, radius)
        if design_type == "online" and online_drawing is not None:
            return DesignPlan(
                online_drawing.title.upper(),
                Palette(
                    online_drawing.fill,
                    online_drawing.accent,
                    online_drawing.detail,
                ),
                scale_points(online_drawing.outline, cx, cy, radius),
            )
        name, shape_maker = self.rng.choice(SHAPES)
        return DesignPlan(
            name,
            self.rng.choice(PALETTES),
            shape_maker(cx, cy, radius, self.rng),
        )

    def _generated(
        self, prompt: str, cx: float, cy: float, radius: float
    ) -> DesignPlan:
        design_rng = random.Random(prompt_seed(prompt))
        kind = generated_category(prompt)
        text = prompt.lower()
        if any(word in text for word in ("star", "sharp", "energy", "power", "wild")):
            shape_maker = star_points if "star" in text else burst_points
        elif any(word in text for word in ("flower", "nature", "garden", "soft")):
            shape_maker = flower_points
        else:
            shape_maker = design_rng.choice(
                (star_points, burst_points, blob_points, flower_points)
            )
        return DesignPlan(
            prompt.upper()[:28] or "SMART SHAPE",
            generated_palette(prompt, design_rng),
            shape_maker(cx, cy, radius, design_rng),
            kind,
        )
