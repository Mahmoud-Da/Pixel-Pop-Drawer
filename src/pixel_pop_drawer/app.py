"""Application and procedural art engine for Pixel Pop Drawer.

The application uses only Python's standard library. Run it with:

    python -m pixel_pop_drawer
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog
from typing import Callable, Sequence


Point = tuple[float, float]


@dataclass(frozen=True)
class Palette:
    fill: str
    accent: str
    detail: str


PALETTES = (
    Palette("#FF3B6B", "#FFD60A", "#6C4DFF"),
    Palette("#00D6A3", "#FF5A5F", "#0A4FFF"),
    Palette("#7B61FF", "#00E5FF", "#FFCC00"),
    Palette("#FF7A00", "#FF2D95", "#5CF2C7"),
    Palette("#00B8FF", "#FFEA00", "#FF3D81"),
)

INK = "#172033"
PAPER = "#F7F3EA"
GRID = "#E8E1D4"
WHITE = "#FFFDF8"


def polar(cx: float, cy: float, radius: float, angle: float) -> Point:
    return cx + math.cos(angle) * radius, cy + math.sin(angle) * radius


def star_points(cx: float, cy: float, radius: float, rng: random.Random) -> list[Point]:
    points = []
    count = rng.choice((5, 6, 7))
    for i in range(count * 2):
        r = radius if i % 2 == 0 else radius * rng.uniform(0.43, 0.56)
        points.append(polar(cx, cy, r, -math.pi / 2 + i * math.pi / count))
    return points


def burst_points(cx: float, cy: float, radius: float, rng: random.Random) -> list[Point]:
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
    count = 18
    phase = rng.uniform(0, math.tau)
    for i in range(count):
        angle = -math.pi / 2 + i * math.tau / count
        ripple = 0.90 + 0.10 * math.sin(angle * 3 + phase)
        ripple += rng.uniform(-0.035, 0.035)
        points.append(polar(cx, cy, radius * ripple, angle))
    return points


def flower_points(cx: float, cy: float, radius: float, rng: random.Random) -> list[Point]:
    points = []
    petals = rng.choice((6, 7, 8))
    samples = petals * 4
    for i in range(samples):
        angle = -math.pi / 2 + i * math.tau / samples
        petal = (1 + math.cos(petals * angle)) / 2
        r = radius * (0.62 + 0.38 * petal)
        points.append(polar(cx, cy, r, angle))
    return points


SHAPES: tuple[tuple[str, Callable[[float, float, float, random.Random], list[Point]]], ...] = (
    ("SUPER STAR", star_points),
    ("POP BURST", burst_points),
    ("HAPPY BLOB", blob_points),
    ("POWER FLOWER", flower_points),
)


def classify_prompt(prompt: str) -> str:
    """Map friendly user text to a built-in design."""
    text = prompt.strip().lower()
    if any(word in text for word in ("pikachu", "picachu", "picacho", "pokemon")):
        return "pikachu"
    if any(word in text for word in ("assassin", "creed", "ezio")):
        return "creed"
    return "generated" if text else "random"


def prompt_seed(prompt: str) -> int:
    """Create a stable random seed, avoiding Python's session-randomized hash()."""
    digest = hashlib.sha256(prompt.strip().lower().encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def generated_category(prompt: str) -> str:
    text = prompt.lower()
    keyword_groups = (
        ("space", ("space", "rocket", "planet", "moon", "star", "galaxy", "alien")),
        ("animal", ("animal", "cat", "dog", "bear", "fox", "lion", "tiger", "bunny", "bird")),
        ("nature", ("nature", "flower", "tree", "leaf", "garden", "forest", "plant")),
        ("food", ("food", "burger", "pizza", "cake", "coffee", "fruit", "taco", "donut")),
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


def pikachu_points(cx: float, cy: float, radius: float, _rng: random.Random) -> list[Point]:
    """A friendly electric-mouse head silhouette, including the long ears."""
    template = (
        (-0.58, 0.25), (-0.66, -0.05), (-0.86, -0.88), (-0.63, -1.03),
        (-0.25, -0.40), (-0.05, -0.47), (0.05, -0.47), (0.25, -0.40),
        (0.63, -1.03), (0.86, -0.88), (0.66, -0.05), (0.58, 0.25),
        (0.66, 0.48), (0.54, 0.70), (0.28, 0.84), (0.00, 0.88),
        (-0.28, 0.84), (-0.54, 0.70), (-0.66, 0.48),
    )
    return [(cx + x * radius, cy + y * radius) for x, y in template]


def creed_badge_points(cx: float, cy: float, radius: float, _rng: random.Random) -> list[Point]:
    """Shield used as the canvas for the Assassin-inspired insignia."""
    template = (
        (-0.68, -0.78), (0.00, -0.98), (0.68, -0.78), (0.82, -0.15),
        (0.66, 0.48), (0.00, 0.92), (-0.66, 0.48), (-0.82, -0.15),
    )
    return [(cx + x * radius, cy + y * radius) for x, y in template]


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


class PixelPopDrawer:
    SPEEDS = (("CHILL", 24), ("BREEZY", 14), ("TURBO", 7))

    def __init__(self, root: tk.Tk, seed: int | None = None) -> None:
        self.root = root
        self.rng = random.Random(seed)
        self.paused = False
        self.drawing = False
        self.animation_id: str | None = None
        self.speed_index = 1
        self.path: list[Point] = []
        self.path_index = 0
        self.current_points: list[Point] = []
        self.palette = PALETTES[0]
        self.shape_name = ""
        self.design_type = "random"
        self.current_prompt = ""
        self.generated_kind = "monogram"
        self.sticker_number = 0
        self.pen_items: list[int] = []
        self.trace_items: list[int] = []
        self.sticker_items: list[int] = []

        self.root.title("Pixel Pop Drawer")
        self.root.geometry("1040x720")
        self.root.minsize(760, 560)
        self.root.configure(bg=PAPER)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_ui()
        self.canvas.bind("<Configure>", self._on_resize)
        self.root.bind("<space>", lambda _event: self.toggle_pause())
        self.root.bind("<n>", lambda _event: self.new_sticker())
        self.root.bind("<s>", lambda _event: self.save_art())
        self.root.after(350, self.new_sticker)

    def _build_ui(self) -> None:
        top = tk.Frame(self.root, bg=INK, height=74)
        top.pack(fill="x")
        top.pack_propagate(False)

        logo = tk.Label(
            top,
            text="PIXEL  POP",
            font=("Arial", 22, "bold"),
            fg=WHITE,
            bg=INK,
            padx=26,
        )
        logo.pack(side="left", fill="y")
        tk.Label(
            top,
            text="AUTO STICKER LAB",
            font=("Arial", 10, "bold"),
            fg="#9DA8BD",
            bg=INK,
        ).pack(side="left")

        self.status = tk.Label(
            top,
            text="WARMING UP...",
            font=("Arial", 11, "bold"),
            fg="#FFD60A",
            bg=INK,
            padx=24,
        )
        self.status.pack(side="right", fill="y")

        prompt_bar = tk.Frame(
            self.root, bg="#FFD60A", height=66, highlightthickness=1, highlightbackground=INK
        )
        prompt_bar.pack(fill="x")
        prompt_bar.pack_propagate(False)
        tk.Label(
            prompt_bar,
            text="WHAT SHOULD I DRAW?",
            font=("Arial", 10, "bold"),
            fg=INK,
            bg="#FFD60A",
        ).pack(side="left", padx=(22, 12))
        self.prompt_entry = tk.Entry(
            prompt_bar,
            font=("Arial", 14, "bold"),
            fg=INK,
            bg=WHITE,
            insertbackground=INK,
            relief="solid",
            bd=2,
        )
        self.prompt_entry.pack(side="left", fill="x", expand=True, ipady=7, pady=11)
        self.prompt_entry.insert(0, "Pikachu")
        self.prompt_entry.bind("<Return>", lambda _event: self.draw_prompt())
        self._button(prompt_bar, "DRAW IT  [ENTER]", self.draw_prompt).pack(
            side="right", padx=18, pady=11
        )

        controls = tk.Frame(self.root, bg=WHITE, height=58, highlightthickness=1, highlightbackground=GRID)
        controls.pack(fill="x")
        controls.pack_propagate(False)

        self.pause_button = self._button(controls, "PAUSE  [SPACE]", self.toggle_pause)
        self.pause_button.pack(side="left", padx=(22, 7), pady=10)
        self._button(controls, "NEW STICKER  [N]", self.new_sticker).pack(
            side="left", padx=7, pady=10
        )
        self.speed_button = self._button(controls, "SPEED: BREEZY", self.cycle_speed)
        self.speed_button.pack(side="left", padx=7, pady=10)
        self._button(controls, "SAVE  [S]", self.save_art).pack(side="right", padx=22, pady=10)

        body = tk.Frame(self.root, bg=PAPER)
        body.pack(fill="both", expand=True, padx=24, pady=22)
        self.canvas = tk.Canvas(
            body,
            bg=PAPER,
            bd=0,
            highlightthickness=2,
            highlightbackground=INK,
        )
        self.canvas.pack(fill="both", expand=True)

        footer = tk.Frame(self.root, bg=PAPER, height=32)
        footer.pack(fill="x", padx=24)
        self.counter = tk.Label(
            footer,
            text="STICKER 000",
            bg=PAPER,
            fg=INK,
            font=("Courier", 10, "bold"),
        )
        self.counter.pack(side="left")
        tk.Label(
            footer,
            text="DRAWN LIVE WITH PYTHON + TKINTER",
            bg=PAPER,
            fg="#737B8C",
            font=("Arial", 9, "bold"),
        ).pack(side="right")

    @staticmethod
    def _button(parent: tk.Widget, text: str, command: Callable[[], None]) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 9, "bold"),
            fg=INK,
            bg=WHITE,
            activebackground="#FFD60A",
            activeforeground=INK,
            relief="solid",
            bd=1,
            padx=13,
            pady=5,
            cursor="hand2",
        )

    def _on_resize(self, _event: tk.Event) -> None:
        self._draw_background()

    def _draw_background(self) -> None:
        self.canvas.delete("background")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        grid = 28
        for x in range(0, width, grid):
            self.canvas.create_line(x, 0, x, height, fill=GRID, width=1, tags="background")
        for y in range(0, height, grid):
            self.canvas.create_line(0, y, width, y, fill=GRID, width=1, tags="background")
        for x, y, color in ((46, 43, "#FF3B6B"), (width - 48, 45, "#00D6A3")):
            self.canvas.create_oval(
                x - 7, y - 7, x + 7, y + 7, fill=color, outline=INK, width=2, tags="background"
            )
        self.canvas.tag_lower("background")

    def draw_prompt(self) -> None:
        """Choose a built-in picture from natural, forgiving keywords."""
        self.current_prompt = self.prompt_entry.get().strip()
        self.design_type = classify_prompt(self.current_prompt)
        self.new_sticker(keep_design=True)

    def new_sticker(self, keep_design: bool = False) -> None:
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        for item in self.trace_items + self.sticker_items + self.pen_items:
            self.canvas.delete(item)
        self.trace_items.clear()
        self.sticker_items.clear()
        self.pen_items.clear()
        self.paused = False
        self.drawing = True
        self.pause_button.configure(text="PAUSE  [SPACE]")

        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 400)
        cx, cy = width / 2, height / 2
        radius = min(width, height) * 0.29
        if not keep_design:
            self.design_type = "random"

        if self.design_type == "pikachu":
            self.shape_name, shape_maker = "PIKACHU", pikachu_points
            self.palette = Palette("#FFD928", "#FF4057", "#6D4C41")
        elif self.design_type == "creed":
            self.shape_name, shape_maker = "ASSASSIN'S CREED", creed_badge_points
            self.palette = Palette("#202634", "#D62035", WHITE)
        elif self.design_type == "generated":
            design_rng = random.Random(prompt_seed(self.current_prompt))
            self.generated_kind = generated_category(self.current_prompt)
            text = self.current_prompt.lower()
            if any(word in text for word in ("star", "sharp", "energy", "power", "wild")):
                shape_maker = star_points if "star" in text else burst_points
            elif any(word in text for word in ("flower", "nature", "garden", "soft")):
                shape_maker = flower_points
            else:
                shape_maker = design_rng.choice((star_points, burst_points, blob_points, flower_points))
            self.shape_name = self.current_prompt.upper()[:28] or "SMART SHAPE"
            self.palette = generated_palette(self.current_prompt, design_rng)
            self.current_points = shape_maker(cx, cy, radius, design_rng)
        else:
            self.shape_name, shape_maker = self.rng.choice(SHAPES)
            self.palette = self.rng.choice(PALETTES)
        if self.design_type != "generated":
            self.current_points = shape_maker(cx, cy, radius, self.rng)
        self.path = interpolate_path(self.current_points)
        self.path_index = 1
        self.sticker_number += 1
        self.counter.configure(text=f"STICKER {self.sticker_number:03d}  /  {self.shape_name}")
        self.status.configure(text="PEN DOWN • DRAWING", fg="#FFD60A")

        # Two simultaneous traces create a real sticker's white cut-line.
        start = self.path[0]
        white_trace = self.canvas.create_line(
            *start, *start, fill=WHITE, width=18, capstyle="round", joinstyle="round"
        )
        ink_trace = self.canvas.create_line(
            *start, *start, fill=INK, width=7, capstyle="round", joinstyle="round"
        )
        self.trace_items.extend((white_trace, ink_trace))
        self._draw_pen(*start)
        self._animate()

    def _animate(self) -> None:
        if self.paused or not self.drawing:
            return
        if self.path_index >= len(self.path):
            self._finish_sticker()
            return

        # Turbo advances farther per frame, while the delay also changes.
        advance = 2 if self.speed_index == 2 else 1
        self.path_index = min(len(self.path), self.path_index + advance)
        visible = flatten(self.path[: self.path_index])
        for item in self.trace_items:
            self.canvas.coords(item, *visible)
        x, y = self.path[self.path_index - 1]
        self._move_pen(x, y)
        delay = self.SPEEDS[self.speed_index][1]
        self.animation_id = self.root.after(delay, self._animate)

    def _draw_pen(self, x: float, y: float) -> None:
        self.pen_items = [
            self.canvas.create_polygon(
                x, y, x + 42, y - 34, x + 54, y - 22, x + 12, y + 11,
                fill="#FFD60A", outline=INK, width=3
            ),
            self.canvas.create_polygon(
                x, y, x + 12, y + 11, x + 4, y + 15,
                fill=INK, outline=INK
            ),
            self.canvas.create_line(
                x + 39, y - 31, x + 51, y - 19, fill="#FF3B6B", width=7
            ),
        ]

    def _move_pen(self, x: float, y: float) -> None:
        if not self.pen_items:
            return
        box = self.canvas.bbox(self.pen_items[0])
        if box:
            current_tip_x, current_tip_y = box[0] + 1, box[3] - 15
            dx, dy = x - current_tip_x, y - current_tip_y
            for item in self.pen_items:
                self.canvas.move(item, dx, dy)
                self.canvas.tag_raise(item)

    def _finish_sticker(self) -> None:
        self.drawing = False
        for item in self.trace_items + self.pen_items:
            self.canvas.delete(item)
        self.trace_items.clear()
        self.pen_items.clear()

        points = flatten(self.current_points)
        shadow = [value + (12 if index % 2 == 0 else 14) for index, value in enumerate(points)]
        self.sticker_items.append(
            self.canvas.create_polygon(
                *shadow, fill="#C9C1B5", outline="", smooth=True, splinesteps=16
            )
        )
        self.sticker_items.append(
            self.canvas.create_polygon(
                *points, fill=WHITE, outline=WHITE, width=18, smooth=True, splinesteps=16
            )
        )
        self.sticker_items.append(
            self.canvas.create_polygon(
                *points,
                fill=self.palette.fill,
                outline=INK,
                width=6,
                smooth=True,
                splinesteps=16,
            )
        )
        if self.design_type == "pikachu":
            self._add_pikachu_details()
        elif self.design_type == "creed":
            self._add_creed_details()
        elif self.design_type == "generated":
            self._add_generated_details()
        else:
            self._add_sticker_details()
        self.status.configure(text="POP! • STICKER READY", fg="#5CF2C7")
        if self.design_type == "random":
            self.animation_id = self.root.after(2100, self.new_sticker)
        else:
            self.animation_id = None

    def _add_pikachu_details(self) -> None:
        xs = [p[0] for p in self.current_points]
        ys = [p[1] for p in self.current_points]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        size = min(max(xs) - min(xs), max(ys) - min(ys))
        eye_y = cy + size * 0.01

        for side in (-1, 1):
            ear = self.canvas.create_polygon(
                cx + side * size * 0.25, cy - size * 0.39,
                cx + side * size * 0.40, cy - size * 0.63,
                cx + side * size * 0.30, cy - size * 0.70,
                cx + side * size * 0.18, cy - size * 0.44,
                fill=INK, outline=INK, smooth=True,
            )
            eye_x = cx + side * size * 0.16
            eye = self.canvas.create_oval(
                eye_x - size * 0.035, eye_y - size * 0.06,
                eye_x + size * 0.035, eye_y + size * 0.06,
                fill=INK, outline=INK,
            )
            shine = self.canvas.create_oval(
                eye_x - size * 0.012, eye_y - size * 0.042,
                eye_x + size * 0.010, eye_y - size * 0.020,
                fill=WHITE, outline="",
            )
            cheek_x = cx + side * size * 0.29
            cheek = self.canvas.create_oval(
                cheek_x - size * 0.075, cy + size * 0.13,
                cheek_x + size * 0.075, cy + size * 0.28,
                fill="#FF4057", outline=INK, width=2,
            )
            self.sticker_items.extend((ear, eye, shine, cheek))

        nose = self.canvas.create_polygon(
            cx - 5, cy + size * 0.10, cx + 5, cy + size * 0.10, cx, cy + size * 0.14,
            fill=INK, outline=INK,
        )
        mouth_left = self.canvas.create_arc(
            cx - size * 0.10, cy + size * 0.10, cx, cy + size * 0.23,
            start=190, extent=145, style="arc", outline=INK, width=3,
        )
        mouth_right = self.canvas.create_arc(
            cx, cy + size * 0.10, cx + size * 0.10, cy + size * 0.23,
            start=205, extent=145, style="arc", outline=INK, width=3,
        )
        self.sticker_items.extend((nose, mouth_left, mouth_right))

    def _add_creed_details(self) -> None:
        xs = [p[0] for p in self.current_points]
        ys = [p[1] for p in self.current_points]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        size = min(max(xs) - min(xs), max(ys) - min(ys))
        red = "#E3263E"
        stroke = max(10, int(size * 0.055))

        left = self.canvas.create_line(
            cx, cy - size * 0.34,
            cx - size * 0.12, cy - size * 0.02,
            cx - size * 0.30, cy + size * 0.31,
            cx - size * 0.08, cy + size * 0.20,
            fill=red, width=stroke, joinstyle="round", capstyle="round",
        )
        right = self.canvas.create_line(
            cx, cy - size * 0.34,
            cx + size * 0.12, cy - size * 0.02,
            cx + size * 0.30, cy + size * 0.31,
            cx + size * 0.08, cy + size * 0.20,
            fill=red, width=stroke, joinstyle="round", capstyle="round",
        )
        base = self.canvas.create_arc(
            cx - size * 0.29, cy + size * 0.01,
            cx + size * 0.29, cy + size * 0.40,
            start=195, extent=150, style="arc", outline=red,
            width=max(10, int(size * 0.05)),
        )
        title = self.canvas.create_text(
            cx, cy + size * 0.43,
            text="ASSASSIN'S CREED",
            fill=WHITE,
            font=("Arial", max(10, int(size * 0.045)), "bold"),
        )
        self.sticker_items.extend((left, right, base, title))

    def _add_generated_details(self) -> None:
        """Compose a subject-aware icon and title for any free-form prompt."""
        xs = [p[0] for p in self.current_points]
        ys = [p[1] for p in self.current_points]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        size = min(max(xs) - min(xs), max(ys) - min(ys))
        icon_y = cy - size * 0.08
        r = size * 0.20

        badge = self.canvas.create_oval(
            cx - r, icon_y - r, cx + r, icon_y + r,
            fill=self.palette.accent, outline=INK, width=4,
        )
        self.sticker_items.append(badge)
        kind = self.generated_kind

        if kind == "space":
            rocket = self.canvas.create_polygon(
                cx, icon_y - r * 0.78,
                cx + r * 0.38, icon_y + r * 0.28,
                cx, icon_y + r * 0.08,
                cx - r * 0.38, icon_y + r * 0.28,
                fill=WHITE, outline=INK, width=3, smooth=True,
            )
            window = self.canvas.create_oval(
                cx - r * 0.13, icon_y - r * 0.30,
                cx + r * 0.13, icon_y - r * 0.04,
                fill=self.palette.detail, outline=INK, width=2,
            )
            flame = self.canvas.create_polygon(
                cx - r * 0.14, icon_y + r * 0.17,
                cx, icon_y + r * 0.72,
                cx + r * 0.14, icon_y + r * 0.17,
                fill="#FF4B55", outline=INK, width=2,
            )
            self.sticker_items.extend((rocket, window, flame))
        elif kind == "animal":
            left_ear = self.canvas.create_polygon(
                cx - r * 0.72, icon_y - r * 0.40,
                cx - r * 0.62, icon_y - r * 0.95,
                cx - r * 0.18, icon_y - r * 0.58,
                fill=WHITE, outline=INK, width=3,
            )
            right_ear = self.canvas.create_polygon(
                cx + r * 0.72, icon_y - r * 0.40,
                cx + r * 0.62, icon_y - r * 0.95,
                cx + r * 0.18, icon_y - r * 0.58,
                fill=WHITE, outline=INK, width=3,
            )
            face = self.canvas.create_oval(
                cx - r * 0.68, icon_y - r * 0.58,
                cx + r * 0.68, icon_y + r * 0.68,
                fill=WHITE, outline=INK, width=3,
            )
            self.sticker_items.extend((left_ear, right_ear, face))
            for side in (-1, 1):
                eye = self.canvas.create_oval(
                    cx + side * r * 0.28 - 4, icon_y - r * 0.12 - 5,
                    cx + side * r * 0.28 + 4, icon_y - r * 0.12 + 5,
                    fill=INK, outline="",
                )
                self.sticker_items.append(eye)
            nose = self.canvas.create_polygon(
                cx - 5, icon_y + r * 0.14, cx + 5, icon_y + r * 0.14,
                cx, icon_y + r * 0.23, fill=INK,
            )
            self.sticker_items.append(nose)
        elif kind == "nature":
            for index in range(6):
                angle = index * math.tau / 6
                px, py = polar(cx, icon_y, r * 0.50, angle)
                petal = self.canvas.create_oval(
                    px - r * 0.28, py - r * 0.28,
                    px + r * 0.28, py + r * 0.28,
                    fill=WHITE, outline=INK, width=2,
                )
                self.sticker_items.append(petal)
            center = self.canvas.create_oval(
                cx - r * 0.27, icon_y - r * 0.27,
                cx + r * 0.27, icon_y + r * 0.27,
                fill=self.palette.detail, outline=INK, width=2,
            )
            self.sticker_items.append(center)
        elif kind == "food":
            bun = self.canvas.create_arc(
                cx - r * 0.70, icon_y - r * 0.60,
                cx + r * 0.70, icon_y + r * 0.30,
                start=0, extent=180, style="pieslice",
                fill="#FFB83D", outline=INK, width=3,
            )
            filling = self.canvas.create_line(
                cx - r * 0.68, icon_y + r * 0.05,
                cx - r * 0.25, icon_y + r * 0.25,
                cx + r * 0.20, icon_y,
                cx + r * 0.68, icon_y + r * 0.20,
                fill="#35C978", width=max(5, int(r * 0.16)),
            )
            base = self.canvas.create_rectangle(
                cx - r * 0.68, icon_y + r * 0.25,
                cx + r * 0.68, icon_y + r * 0.58,
                fill="#FFB83D", outline=INK, width=3,
            )
            self.sticker_items.extend((bun, filling, base))
        elif kind == "music":
            note = self.canvas.create_line(
                cx + r * 0.18, icon_y - r * 0.65,
                cx + r * 0.18, icon_y + r * 0.34,
                cx - r * 0.36, icon_y + r * 0.52,
                cx - r * 0.36, icon_y - r * 0.32,
                cx + r * 0.18, icon_y - r * 0.50,
                fill=INK, width=max(5, int(r * 0.13)), joinstyle="round",
            )
            dot1 = self.canvas.create_oval(
                cx - r * 0.62, icon_y + r * 0.30,
                cx - r * 0.28, icon_y + r * 0.64, fill=INK, outline="",
            )
            dot2 = self.canvas.create_oval(
                cx, icon_y + r * 0.15,
                cx + r * 0.34, icon_y + r * 0.49, fill=INK, outline="",
            )
            self.sticker_items.extend((note, dot1, dot2))
        elif kind == "tech":
            chip = self.canvas.create_rectangle(
                cx - r * 0.50, icon_y - r * 0.50,
                cx + r * 0.50, icon_y + r * 0.50,
                fill=INK, outline=WHITE, width=3,
            )
            core = self.canvas.create_text(
                cx, icon_y, text="AI", fill=self.palette.detail,
                font=("Arial", max(13, int(r * 0.48)), "bold"),
            )
            self.sticker_items.extend((chip, core))
            for side in (-1, 1):
                for offset in (-0.30, 0, 0.30):
                    pin = self.canvas.create_line(
                        cx + side * r * 0.50, icon_y + offset * r,
                        cx + side * r * 0.75, icon_y + offset * r,
                        fill=INK, width=3,
                    )
                    self.sticker_items.append(pin)
        elif kind == "vehicle":
            car = self.canvas.create_polygon(
                cx - r * 0.72, icon_y + r * 0.28,
                cx - r * 0.45, icon_y - r * 0.22,
                cx + r * 0.30, icon_y - r * 0.22,
                cx + r * 0.68, icon_y + r * 0.28,
                fill=WHITE, outline=INK, width=3,
            )
            self.sticker_items.append(car)
            for side in (-1, 1):
                wheel = self.canvas.create_oval(
                    cx + side * r * 0.42 - r * 0.17, icon_y + r * 0.18,
                    cx + side * r * 0.42 + r * 0.17, icon_y + r * 0.52,
                    fill=INK, outline=WHITE, width=2,
                )
                self.sticker_items.append(wheel)
        elif kind == "love":
            heart_points = []
            for index in range(40):
                t = index * math.tau / 40
                x = 16 * math.sin(t) ** 3
                y = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
                heart_points.append((cx + x * r / 18, icon_y + y * r / 18))
            heart = self.canvas.create_polygon(
                *flatten(heart_points), fill="#FF3F66", outline=INK,
                width=3, smooth=True,
            )
            self.sticker_items.append(heart)
        else:
            first = next((char for char in self.current_prompt.upper() if char.isalnum()), "?")
            monogram = self.canvas.create_text(
                cx, icon_y, text=first, fill=INK,
                font=("Arial", max(22, int(r * 0.95)), "bold"),
            )
            self.sticker_items.append(monogram)

        label = self.current_prompt.strip().upper()
        if len(label) > 22:
            label = label[:20] + "…"
        title = self.canvas.create_text(
            cx, cy + size * 0.29, text=label or "SURPRISE",
            fill=INK if self.palette.fill != "#252A35" else WHITE,
            font=("Arial", max(11, int(size * 0.055)), "bold"),
            width=size * 0.72, justify="center",
        )
        self.sticker_items.append(title)

    def _add_sticker_details(self) -> None:
        xs = [p[0] for p in self.current_points]
        ys = [p[1] for p in self.current_points]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        size = min(max(xs) - min(xs), max(ys) - min(ys))

        # A punchy central badge.
        badge_r = size * 0.22
        badge = self.canvas.create_oval(
            cx - badge_r,
            cy - badge_r,
            cx + badge_r,
            cy + badge_r,
            fill=self.palette.accent,
            outline=INK,
            width=5,
        )
        self.sticker_items.append(badge)
        font_size = max(14, int(size * 0.075))
        word = self.rng.choice(("WOW!", "POP!", "YEAH!", "ZAP!"))
        text = self.canvas.create_text(
            cx,
            cy,
            text=word,
            fill=INK,
            font=("Arial", font_size, "bold"),
            angle=self.rng.choice((-8, -4, 4, 8)),
        )
        self.sticker_items.append(text)

        # Confetti marks add contrast while staying inside the sticker.
        for angle in (-2.55, -0.6, 0.55, 2.5):
            x1, y1 = polar(cx, cy, size * 0.31, angle)
            x2, y2 = polar(cx, cy, size * 0.39, angle)
            mark = self.canvas.create_line(
                x1, y1, x2, y2, fill=self.palette.detail, width=7, capstyle="round"
            )
            self.sticker_items.append(mark)

    def toggle_pause(self) -> None:
        if not self.drawing:
            return
        self.paused = not self.paused
        if self.paused:
            if self.animation_id:
                self.root.after_cancel(self.animation_id)
                self.animation_id = None
            self.pause_button.configure(text="RESUME  [SPACE]")
            self.status.configure(text="PAUSED • PEN UP", fg="#FF8A9E")
        else:
            self.pause_button.configure(text="PAUSE  [SPACE]")
            self.status.configure(text="PEN DOWN • DRAWING", fg="#FFD60A")
            self._animate()

    def cycle_speed(self) -> None:
        self.speed_index = (self.speed_index + 1) % len(self.SPEEDS)
        name = self.SPEEDS[self.speed_index][0]
        self.speed_button.configure(text=f"SPEED: {name}")

    def save_art(self) -> None:
        export_dir = Path("/app/exports")
        initial_dir = str(export_dir) if export_dir.is_dir() else None
        destination = filedialog.asksaveasfilename(
            title="Save your sticker",
            defaultextension=".ps",
            filetypes=(("PostScript image", "*.ps"), ("All files", "*.*")),
            initialfile=f"pixel-pop-{self.sticker_number:03d}.ps",
            initialdir=initial_dir,
        )
        if destination:
            self.canvas.postscript(file=destination, colormode="color")
            self.status.configure(text="SAVED • NICE!", fg="#5CF2C7")

    def close(self) -> None:
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
        self.root.destroy()


def main() -> None:
    parser = argparse.ArgumentParser(description="Animated automatic sticker drawer")
    parser.add_argument("--seed", type=int, help="repeat the same random sequence")
    args = parser.parse_args()
    root = tk.Tk()
    PixelPopDrawer(root, seed=args.seed)
    root.mainloop()


if __name__ == "__main__":
    main()
