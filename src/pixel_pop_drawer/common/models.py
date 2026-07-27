"""Shared immutable domain models."""

from __future__ import annotations

from dataclasses import dataclass


Point = tuple[float, float]


@dataclass(frozen=True)
class Palette:
    fill: str
    accent: str
    detail: str


@dataclass(frozen=True)
class VectorPrimitive:
    kind: str
    points: tuple[Point, ...]
    fill: str
    outline: str
    width: int
    text: str
    font_size: int


@dataclass(frozen=True)
class OnlineDrawing:
    title: str
    fill: str
    accent: str
    detail: str
    outline: tuple[Point, ...]
    primitives: tuple[VectorPrimitive, ...]
