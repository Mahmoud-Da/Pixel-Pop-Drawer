"""Procedural outline geometry and path utilities."""

from __future__ import annotations

import math
import random
from typing import Callable, Sequence

from .models import Point

ShapeMaker = Callable[[float, float, float, random.Random], list[Point]]


def polar(cx: float, cy: float, radius: float, angle: float) -> Point:
    return cx + math.cos(angle) * radius, cy + math.sin(angle) * radius


def star_points(cx: float, cy: float, radius: float, rng: random.Random) -> list[Point]:
    points = []
    count = rng.choice((5, 6, 7))
    for i in range(count * 2):
        r = radius if i % 2 == 0 else radius * rng.uniform(0.43, 0.56)
        points.append(polar(cx, cy, r, -math.pi / 2 + i * math.pi / count))
    return points


def burst_points(
    cx: float, cy: float, radius: float, rng: random.Random
) -> list[Point]:
    points = []
    count = rng.choice((10, 11, 12))
    for i in range(count * 2):
        if i % 2 == 0:
            r = radius * rng.uniform(0.92, 1.08)
        else:
            r = radius * rng.uniform(0.65, 0.76)
        points.append(polar(cx, cy, r, -math.pi / 2 + i * math.pi / count))
    return points


def blob_points(cx: float, cy: float, radius: float, rng: random.Random) -> list[Point]:
    points = []
    phase = rng.uniform(0, math.tau)
    for i in range(18):
        angle = -math.pi / 2 + i * math.tau / 18
        ripple = 0.90 + 0.10 * math.sin(angle * 3 + phase)
        ripple += rng.uniform(-0.035, 0.035)
        points.append(polar(cx, cy, radius * ripple, angle))
    return points


def flower_points(
    cx: float, cy: float, radius: float, rng: random.Random
) -> list[Point]:
    points = []
    petals = rng.choice((6, 7, 8))
    samples = petals * 4
    for i in range(samples):
        angle = -math.pi / 2 + i * math.tau / samples
        petal = (1 + math.cos(petals * angle)) / 2
        r = radius * (0.62 + 0.38 * petal)
        points.append(polar(cx, cy, r, angle))
    return points


def pikachu_points(
    cx: float, cy: float, radius: float, _rng: random.Random
) -> list[Point]:
    """Return a friendly electric-mouse head silhouette with long ears."""
    template = (
        (-0.58, 0.25),
        (-0.66, -0.05),
        (-0.86, -0.88),
        (-0.63, -1.03),
        (-0.25, -0.40),
        (-0.05, -0.47),
        (0.05, -0.47),
        (0.25, -0.40),
        (0.63, -1.03),
        (0.86, -0.88),
        (0.66, -0.05),
        (0.58, 0.25),
        (0.66, 0.48),
        (0.54, 0.70),
        (0.28, 0.84),
        (0.00, 0.88),
        (-0.28, 0.84),
        (-0.54, 0.70),
        (-0.66, 0.48),
    )
    return [(cx + x * radius, cy + y * radius) for x, y in template]


def creed_badge_points(
    cx: float, cy: float, radius: float, _rng: random.Random
) -> list[Point]:
    """Return the shield used for the Assassin-inspired insignia."""
    template = (
        (-0.68, -0.78),
        (0.00, -0.98),
        (0.68, -0.78),
        (0.82, -0.15),
        (0.66, 0.48),
        (0.00, 0.92),
        (-0.66, 0.48),
        (-0.82, -0.15),
    )
    return [(cx + x * radius, cy + y * radius) for x, y in template]


SHAPES: tuple[tuple[str, ShapeMaker], ...] = (
    ("SUPER STAR", star_points),
    ("POP BURST", burst_points),
    ("HAPPY BLOB", blob_points),
    ("POWER FLOWER", flower_points),
)


def flatten(points: Sequence[Point]) -> list[float]:
    return [coordinate for point in points for coordinate in point]


def interpolate_path(points: Sequence[Point], spacing: float = 7.0) -> list[Point]:
    """Return evenly dense points along a closed polygon."""
    result: list[Point] = []
    closed = list(points) + [points[0]]
    for start, end in zip(closed, closed[1:]):
        distance = math.dist(start, end)
        steps = max(1, math.ceil(distance / spacing))
        for step in range(steps):
            t = step / steps
            result.append(
                (start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t)
            )
    result.append(points[0])
    return result


def scale_points(
    points: Sequence[Point], cx: float, cy: float, radius: float
) -> list[Point]:
    """Scale normalized model coordinates into canvas coordinates."""
    return [(cx + x * radius, cy + y * radius) for x, y in points]
