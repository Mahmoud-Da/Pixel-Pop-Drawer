"""Canvas renderer for completed sticker artwork."""

from __future__ import annotations

import math
import random
import tkinter as tk

from .geometry import flatten, polar, scale_points
from .models import OnlineDrawing, Palette, Point, VectorPrimitive
from .theme import INK, WHITE


class StickerRenderer:
    """Render design-specific sticker layers onto a Tkinter canvas."""

    def __init__(self, canvas: tk.Canvas, rng: random.Random) -> None:
        self.canvas = canvas
        self.rng = rng
        self.items: list[int] = []
        self.points: list[Point] = []
        self.palette = Palette("#000000", "#000000", "#000000")
        self.prompt = ""
        self.generated_kind = "monogram"
        self.online_drawing: OnlineDrawing | None = None

    def render(
        self,
        points: list[Point],
        palette: Palette,
        design_type: str,
        prompt: str = "",
        generated_kind: str = "monogram",
        online_drawing: OnlineDrawing | None = None,
    ) -> list[int]:
        """Render a complete sticker and return every created canvas item."""
        self.items = []
        self.points = points
        self.palette = palette
        self.prompt = prompt
        self.generated_kind = generated_kind
        self.online_drawing = online_drawing
        coordinates = flatten(points)
        shadow = [
            value + (12 if index % 2 == 0 else 14)
            for index, value in enumerate(coordinates)
        ]
        self.items.append(
            self.canvas.create_polygon(
                *shadow, fill="#C9C1B5", outline="", smooth=True, splinesteps=16
            )
        )
        self.items.append(
            self.canvas.create_polygon(
                *coordinates,
                fill=WHITE,
                outline=WHITE,
                width=18,
                smooth=True,
                splinesteps=16,
            )
        )
        self.items.append(
            self.canvas.create_polygon(
                *coordinates,
                fill=palette.fill,
                outline=INK,
                width=6,
                smooth=True,
                splinesteps=16,
            )
        )

        detail_renderers = {
            "pikachu": self._add_pikachu_details,
            "creed": self._add_creed_details,
            "generated": self._add_generated_details,
            "online": self._add_online_details,
        }
        detail_renderers.get(design_type, self._add_random_details)()
        return self.items.copy()

    def _bounds(self) -> tuple[float, float, float]:
        xs = [point[0] for point in self.points]
        ys = [point[1] for point in self.points]
        return (
            sum(xs) / len(xs),
            sum(ys) / len(ys),
            min(max(xs) - min(xs), max(ys) - min(ys)),
        )

    def _add_online_details(self) -> None:
        if self.online_drawing is None:
            return
        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 400)
        cx, cy = width / 2, height / 2
        radius = min(width, height) * 0.29
        for primitive in self.online_drawing.primitives:
            item = self._draw_online_primitive(primitive, cx, cy, radius)
            if item is not None:
                self.items.append(item)

    def _draw_online_primitive(
        self, primitive: VectorPrimitive, cx: float, cy: float, radius: float
    ) -> int | None:
        points = scale_points(primitive.points, cx, cy, radius)
        coordinates = flatten(points)
        if primitive.kind == "line":
            return self.canvas.create_line(
                *coordinates,
                fill=primitive.outline or primitive.fill or INK,
                width=primitive.width,
                capstyle="round",
                joinstyle="round",
                smooth=True,
            )
        if primitive.kind == "polygon":
            return self.canvas.create_polygon(
                *coordinates,
                fill=primitive.fill,
                outline=primitive.outline,
                width=primitive.width,
                smooth=True,
                splinesteps=16,
            )
        if primitive.kind == "oval":
            return self.canvas.create_oval(
                *coordinates,
                fill=primitive.fill,
                outline=primitive.outline,
                width=primitive.width,
            )
        if primitive.kind == "text":
            x, y = points[0]
            return self.canvas.create_text(
                x,
                y,
                text=primitive.text,
                fill=primitive.fill or primitive.outline or INK,
                font=("Arial", primitive.font_size, "bold"),
            )
        return None

    def _add_pikachu_details(self) -> None:
        cx, cy, size = self._bounds()
        eye_y = cy + size * 0.01

        for side in (-1, 1):
            ear = self.canvas.create_polygon(
                cx + side * size * 0.25,
                cy - size * 0.39,
                cx + side * size * 0.40,
                cy - size * 0.63,
                cx + side * size * 0.30,
                cy - size * 0.70,
                cx + side * size * 0.18,
                cy - size * 0.44,
                fill=INK,
                outline=INK,
                smooth=True,
            )
            eye_x = cx + side * size * 0.16
            eye = self.canvas.create_oval(
                eye_x - size * 0.035,
                eye_y - size * 0.06,
                eye_x + size * 0.035,
                eye_y + size * 0.06,
                fill=INK,
                outline=INK,
            )
            shine = self.canvas.create_oval(
                eye_x - size * 0.012,
                eye_y - size * 0.042,
                eye_x + size * 0.010,
                eye_y - size * 0.020,
                fill=WHITE,
                outline="",
            )
            cheek_x = cx + side * size * 0.29
            cheek = self.canvas.create_oval(
                cheek_x - size * 0.075,
                cy + size * 0.13,
                cheek_x + size * 0.075,
                cy + size * 0.28,
                fill="#FF4057",
                outline=INK,
                width=2,
            )
            self.items.extend((ear, eye, shine, cheek))

        nose = self.canvas.create_polygon(
            cx - 5,
            cy + size * 0.10,
            cx + 5,
            cy + size * 0.10,
            cx,
            cy + size * 0.14,
            fill=INK,
            outline=INK,
        )
        mouth_left = self.canvas.create_arc(
            cx - size * 0.10,
            cy + size * 0.10,
            cx,
            cy + size * 0.23,
            start=190,
            extent=145,
            style="arc",
            outline=INK,
            width=3,
        )
        mouth_right = self.canvas.create_arc(
            cx,
            cy + size * 0.10,
            cx + size * 0.10,
            cy + size * 0.23,
            start=205,
            extent=145,
            style="arc",
            outline=INK,
            width=3,
        )
        self.items.extend((nose, mouth_left, mouth_right))

    def _add_creed_details(self) -> None:
        cx, cy, size = self._bounds()
        red = "#E3263E"
        stroke = max(10, int(size * 0.055))

        left = self.canvas.create_line(
            cx,
            cy - size * 0.34,
            cx - size * 0.12,
            cy - size * 0.02,
            cx - size * 0.30,
            cy + size * 0.31,
            cx - size * 0.08,
            cy + size * 0.20,
            fill=red,
            width=stroke,
            joinstyle="round",
            capstyle="round",
        )
        right = self.canvas.create_line(
            cx,
            cy - size * 0.34,
            cx + size * 0.12,
            cy - size * 0.02,
            cx + size * 0.30,
            cy + size * 0.31,
            cx + size * 0.08,
            cy + size * 0.20,
            fill=red,
            width=stroke,
            joinstyle="round",
            capstyle="round",
        )
        base = self.canvas.create_arc(
            cx - size * 0.29,
            cy + size * 0.01,
            cx + size * 0.29,
            cy + size * 0.40,
            start=195,
            extent=150,
            style="arc",
            outline=red,
            width=max(10, int(size * 0.05)),
        )
        title = self.canvas.create_text(
            cx,
            cy + size * 0.43,
            text="ASSASSIN'S CREED",
            fill=WHITE,
            font=("Arial", max(10, int(size * 0.045)), "bold"),
        )
        self.items.extend((left, right, base, title))

    def _add_generated_details(self) -> None:
        cx, cy, size = self._bounds()
        icon_y = cy - size * 0.08
        r = size * 0.20
        badge = self.canvas.create_oval(
            cx - r,
            icon_y - r,
            cx + r,
            icon_y + r,
            fill=self.palette.accent,
            outline=INK,
            width=4,
        )
        self.items.append(badge)

        renderer = getattr(self, f"_add_{self.generated_kind}_icon", None)
        if renderer is None:
            self._add_monogram_icon(cx, icon_y, r)
        else:
            renderer(cx, icon_y, r)

        label = self.prompt.strip().upper()
        if len(label) > 22:
            label = label[:20] + "…"
        title = self.canvas.create_text(
            cx,
            cy + size * 0.29,
            text=label or "SURPRISE",
            fill=INK if self.palette.fill != "#252A35" else WHITE,
            font=("Arial", max(11, int(size * 0.055)), "bold"),
            width=size * 0.72,
            justify="center",
        )
        self.items.append(title)

    def _add_space_icon(self, cx: float, y: float, r: float) -> None:
        rocket = self.canvas.create_polygon(
            cx,
            y - r * 0.78,
            cx + r * 0.38,
            y + r * 0.28,
            cx,
            y + r * 0.08,
            cx - r * 0.38,
            y + r * 0.28,
            fill=WHITE,
            outline=INK,
            width=3,
            smooth=True,
        )
        window = self.canvas.create_oval(
            cx - r * 0.13,
            y - r * 0.30,
            cx + r * 0.13,
            y - r * 0.04,
            fill=self.palette.detail,
            outline=INK,
            width=2,
        )
        flame = self.canvas.create_polygon(
            cx - r * 0.14,
            y + r * 0.17,
            cx,
            y + r * 0.72,
            cx + r * 0.14,
            y + r * 0.17,
            fill="#FF4B55",
            outline=INK,
            width=2,
        )
        self.items.extend((rocket, window, flame))

    def _add_animal_icon(self, cx: float, y: float, r: float) -> None:
        left_ear = self.canvas.create_polygon(
            cx - r * 0.72,
            y - r * 0.40,
            cx - r * 0.62,
            y - r * 0.95,
            cx - r * 0.18,
            y - r * 0.58,
            fill=WHITE,
            outline=INK,
            width=3,
        )
        right_ear = self.canvas.create_polygon(
            cx + r * 0.72,
            y - r * 0.40,
            cx + r * 0.62,
            y - r * 0.95,
            cx + r * 0.18,
            y - r * 0.58,
            fill=WHITE,
            outline=INK,
            width=3,
        )
        face = self.canvas.create_oval(
            cx - r * 0.68,
            y - r * 0.58,
            cx + r * 0.68,
            y + r * 0.68,
            fill=WHITE,
            outline=INK,
            width=3,
        )
        self.items.extend((left_ear, right_ear, face))
        for side in (-1, 1):
            self.items.append(
                self.canvas.create_oval(
                    cx + side * r * 0.28 - 4,
                    y - r * 0.12 - 5,
                    cx + side * r * 0.28 + 4,
                    y - r * 0.12 + 5,
                    fill=INK,
                    outline="",
                )
            )
        self.items.append(
            self.canvas.create_polygon(
                cx - 5,
                y + r * 0.14,
                cx + 5,
                y + r * 0.14,
                cx,
                y + r * 0.23,
                fill=INK,
            )
        )

    def _add_nature_icon(self, cx: float, y: float, r: float) -> None:
        for index in range(6):
            angle = index * math.tau / 6
            px, py = polar(cx, y, r * 0.50, angle)
            self.items.append(
                self.canvas.create_oval(
                    px - r * 0.28,
                    py - r * 0.28,
                    px + r * 0.28,
                    py + r * 0.28,
                    fill=WHITE,
                    outline=INK,
                    width=2,
                )
            )
        self.items.append(
            self.canvas.create_oval(
                cx - r * 0.27,
                y - r * 0.27,
                cx + r * 0.27,
                y + r * 0.27,
                fill=self.palette.detail,
                outline=INK,
                width=2,
            )
        )

    def _add_food_icon(self, cx: float, y: float, r: float) -> None:
        bun = self.canvas.create_arc(
            cx - r * 0.70,
            y - r * 0.60,
            cx + r * 0.70,
            y + r * 0.30,
            start=0,
            extent=180,
            style="pieslice",
            fill="#FFB83D",
            outline=INK,
            width=3,
        )
        filling = self.canvas.create_line(
            cx - r * 0.68,
            y + r * 0.05,
            cx - r * 0.25,
            y + r * 0.25,
            cx + r * 0.20,
            y,
            cx + r * 0.68,
            y + r * 0.20,
            fill="#35C978",
            width=max(5, int(r * 0.16)),
        )
        base = self.canvas.create_rectangle(
            cx - r * 0.68,
            y + r * 0.25,
            cx + r * 0.68,
            y + r * 0.58,
            fill="#FFB83D",
            outline=INK,
            width=3,
        )
        self.items.extend((bun, filling, base))

    def _add_music_icon(self, cx: float, y: float, r: float) -> None:
        note = self.canvas.create_line(
            cx + r * 0.18,
            y - r * 0.65,
            cx + r * 0.18,
            y + r * 0.34,
            cx - r * 0.36,
            y + r * 0.52,
            cx - r * 0.36,
            y - r * 0.32,
            cx + r * 0.18,
            y - r * 0.50,
            fill=INK,
            width=max(5, int(r * 0.13)),
            joinstyle="round",
        )
        dot1 = self.canvas.create_oval(
            cx - r * 0.62,
            y + r * 0.30,
            cx - r * 0.28,
            y + r * 0.64,
            fill=INK,
            outline="",
        )
        dot2 = self.canvas.create_oval(
            cx,
            y + r * 0.15,
            cx + r * 0.34,
            y + r * 0.49,
            fill=INK,
            outline="",
        )
        self.items.extend((note, dot1, dot2))

    def _add_tech_icon(self, cx: float, y: float, r: float) -> None:
        chip = self.canvas.create_rectangle(
            cx - r * 0.50,
            y - r * 0.50,
            cx + r * 0.50,
            y + r * 0.50,
            fill=INK,
            outline=WHITE,
            width=3,
        )
        core = self.canvas.create_text(
            cx,
            y,
            text="AI",
            fill=self.palette.detail,
            font=("Arial", max(13, int(r * 0.48)), "bold"),
        )
        self.items.extend((chip, core))
        for side in (-1, 1):
            for offset in (-0.30, 0, 0.30):
                self.items.append(
                    self.canvas.create_line(
                        cx + side * r * 0.50,
                        y + offset * r,
                        cx + side * r * 0.75,
                        y + offset * r,
                        fill=INK,
                        width=3,
                    )
                )

    def _add_vehicle_icon(self, cx: float, y: float, r: float) -> None:
        self.items.append(
            self.canvas.create_polygon(
                cx - r * 0.72,
                y + r * 0.28,
                cx - r * 0.45,
                y - r * 0.22,
                cx + r * 0.30,
                y - r * 0.22,
                cx + r * 0.68,
                y + r * 0.28,
                fill=WHITE,
                outline=INK,
                width=3,
            )
        )
        for side in (-1, 1):
            self.items.append(
                self.canvas.create_oval(
                    cx + side * r * 0.42 - r * 0.17,
                    y + r * 0.18,
                    cx + side * r * 0.42 + r * 0.17,
                    y + r * 0.52,
                    fill=INK,
                    outline=WHITE,
                    width=2,
                )
            )

    def _add_love_icon(self, cx: float, y: float, r: float) -> None:
        points = []
        for index in range(40):
            t = index * math.tau / 40
            x = 16 * math.sin(t) ** 3
            heart_y = -(
                13 * math.cos(t)
                - 5 * math.cos(2 * t)
                - 2 * math.cos(3 * t)
                - math.cos(4 * t)
            )
            points.append((cx + x * r / 18, y + heart_y * r / 18))
        self.items.append(
            self.canvas.create_polygon(
                *flatten(points),
                fill="#FF3F66",
                outline=INK,
                width=3,
                smooth=True,
            )
        )

    def _add_monogram_icon(self, cx: float, y: float, r: float) -> None:
        first = next((char for char in self.prompt.upper() if char.isalnum()), "?")
        self.items.append(
            self.canvas.create_text(
                cx,
                y,
                text=first,
                fill=INK,
                font=("Arial", max(22, int(r * 0.95)), "bold"),
            )
        )

    def _add_random_details(self) -> None:
        cx, cy, size = self._bounds()
        badge_r = size * 0.22
        self.items.append(
            self.canvas.create_oval(
                cx - badge_r,
                cy - badge_r,
                cx + badge_r,
                cy + badge_r,
                fill=self.palette.accent,
                outline=INK,
                width=5,
            )
        )
        self.items.append(
            self.canvas.create_text(
                cx,
                cy,
                text=self.rng.choice(("WOW!", "POP!", "YEAH!", "ZAP!")),
                fill=INK,
                font=("Arial", max(14, int(size * 0.075)), "bold"),
                angle=self.rng.choice((-8, -4, 4, 8)),
            )
        )
        for angle in (-2.55, -0.6, 0.55, 2.5):
            x1, y1 = polar(cx, cy, size * 0.31, angle)
            x2, y2 = polar(cx, cy, size * 0.39, angle)
            self.items.append(
                self.canvas.create_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=self.palette.detail,
                    width=7,
                    capstyle="round",
                )
            )
