"""Application and procedural art engine for Pixel Pop Drawer.

The application uses only Python's standard library. Run it with:

    python -m pixel_pop_drawer
"""

from __future__ import annotations

import os
import queue
import random
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Callable

from ..offline.designs import DesignFactory
from ..offline.prompts import classify_prompt
from ..online.client import generate_drawing
from .geometry import flatten, interpolate_path
from .models import OnlineDrawing, Point
from .renderer import StickerRenderer
from .theme import GRID, INK, PALETTES, PAPER, WHITE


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
        self.online_mode = False
        self.online_loading = False
        self.online_drawing: OnlineDrawing | None = None
        self.online_results: queue.Queue[tuple[int, OnlineDrawing | Exception]] = (
            queue.Queue()
        )
        self.online_request_id = 0

        self.root.title("Pixel Pop Drawer")
        self.root.geometry("1040x720")
        self.root.minsize(760, 560)
        self.root.configure(bg=PAPER)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_ui()
        self.design_factory = DesignFactory(self.rng)
        self.renderer = StickerRenderer(self.canvas, self.rng)
        self.canvas.bind("<Configure>", self._on_resize)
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
        self.mode_button = self._button(top, "MODE: OFFLINE", self.toggle_mode)
        self.mode_button.configure(bg="#DCE4F2")
        self.mode_button.pack(side="right", padx=(0, 8), pady=20)

        prompt_bar = tk.Frame(
            self.root,
            bg="#FFD60A",
            height=66,
            highlightthickness=1,
            highlightbackground=INK,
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
        self.draw_button = self._button(
            prompt_bar, "DRAW IT  [ENTER]", self.draw_prompt
        )
        self.draw_button.pack(side="right", padx=18, pady=11)

        controls = tk.Frame(
            self.root,
            bg=WHITE,
            height=58,
            highlightthickness=1,
            highlightbackground=GRID,
        )
        controls.pack(fill="x")
        controls.pack_propagate(False)

        self.pause_button = self._button(controls, "PAUSE", self.toggle_pause)
        self.pause_button.pack(side="left", padx=(22, 7), pady=10)
        self._button(controls, "NEW STICKER", self.new_sticker).pack(
            side="left", padx=7, pady=10
        )
        self.speed_button = self._button(controls, "SPEED: BREEZY", self.cycle_speed)
        self.speed_button.pack(side="left", padx=7, pady=10)
        self._button(controls, "SAVE", self.save_art).pack(
            side="right", padx=22, pady=10
        )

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
            self.canvas.create_line(
                x, 0, x, height, fill=GRID, width=1, tags="background"
            )
        for y in range(0, height, grid):
            self.canvas.create_line(
                0, y, width, y, fill=GRID, width=1, tags="background"
            )
        for x, y, color in ((46, 43, "#FF3B6B"), (width - 48, 45, "#00D6A3")):
            self.canvas.create_oval(
                x - 7,
                y - 7,
                x + 7,
                y + 7,
                fill=color,
                outline=INK,
                width=2,
                tags="background",
            )
        self.canvas.tag_lower("background")

    def draw_prompt(self) -> None:
        """Choose a built-in picture from natural, forgiving keywords."""
        self.current_prompt = self.prompt_entry.get().strip()
        if self.online_mode:
            self._draw_online_prompt()
            return
        self.design_type = classify_prompt(self.current_prompt)
        self.new_sticker(keep_design=True)

    def toggle_mode(self) -> None:
        """Switch between the existing local generator and LLM vector planning."""
        self.online_mode = not self.online_mode
        self.online_request_id += 1
        self.online_loading = False
        self.draw_button.configure(state="normal")
        if self.online_mode:
            self.mode_button.configure(text="MODE: ONLINE", bg="#5CF2C7")
            if os.environ.get("GROQ_API_KEY"):
                self.status.configure(text="ONLINE • GROQ READY", fg="#5CF2C7")
            else:
                self.status.configure(text="ONLINE • GROQ KEY NEEDED", fg="#FF8A9E")
        else:
            self.mode_button.configure(text="MODE: OFFLINE", bg="#DCE4F2")
            self.status.configure(text="OFFLINE • LOCAL DRAWING", fg="#FFD60A")

    def _draw_online_prompt(self) -> None:
        if self.online_loading:
            return
        if not self.current_prompt:
            self.status.configure(text="TYPE A SHAPE FIRST", fg="#FF8A9E")
            return

        self.online_loading = True
        self.online_request_id += 1
        request_id = self.online_request_id
        self.draw_button.configure(state="disabled")
        self.status.configure(text="AI • THINKING IN SHAPES...", fg="#00E5FF")
        prompt = self.current_prompt

        def worker() -> None:
            try:
                result: OnlineDrawing | Exception = generate_drawing(prompt)
            except Exception as exc:
                result = exc
            self.online_results.put((request_id, result))

        threading.Thread(target=worker, daemon=True).start()
        self.root.after(100, self._poll_online_result)

    def _poll_online_result(self) -> None:
        try:
            request_id, result = self.online_results.get_nowait()
        except queue.Empty:
            if self.online_loading:
                self.root.after(100, self._poll_online_result)
            return

        if request_id != self.online_request_id:
            if self.online_loading:
                self.root.after(100, self._poll_online_result)
            return
        self.online_loading = False
        self.draw_button.configure(state="normal")
        if isinstance(result, Exception):
            full_message = str(result)
            message = full_message.upper()
            if len(message) > 48:
                message = message[:46] + "…"
            self.status.configure(text=f"ONLINE ERROR • {message}", fg="#FF8A9E")
            messagebox.showerror(
                "Online drawing failed", full_message, parent=self.root
            )
            return
        self.online_drawing = result
        self.design_type = "online"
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
        self.pause_button.configure(text="PAUSE")

        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 400)
        cx, cy = width / 2, height / 2
        radius = min(width, height) * 0.29
        if not keep_design:
            self.design_type = "random"

        design = self.design_factory.create(
            self.design_type,
            self.current_prompt,
            cx,
            cy,
            radius,
            self.online_drawing,
        )
        self.shape_name = design.name
        self.palette = design.palette
        self.current_points = design.points
        self.generated_kind = design.generated_kind
        self.path = interpolate_path(self.current_points)
        self.path_index = 1
        self.sticker_number += 1
        self.counter.configure(
            text=f"STICKER {self.sticker_number:03d}  /  {self.shape_name}"
        )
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
                x,
                y,
                x + 42,
                y - 34,
                x + 54,
                y - 22,
                x + 12,
                y + 11,
                fill="#FFD60A",
                outline=INK,
                width=3,
            ),
            self.canvas.create_polygon(
                x, y, x + 12, y + 11, x + 4, y + 15, fill=INK, outline=INK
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
        self.sticker_items = self.renderer.render(
            points=self.current_points,
            palette=self.palette,
            design_type=self.design_type,
            prompt=self.current_prompt,
            generated_kind=self.generated_kind,
            online_drawing=self.online_drawing,
        )
        self.status.configure(text="POP! • STICKER READY", fg="#5CF2C7")
        if self.design_type == "random":
            self.animation_id = self.root.after(2100, self.new_sticker)
        else:
            self.animation_id = None

    def toggle_pause(self) -> None:
        if not self.drawing:
            return
        self.paused = not self.paused
        if self.paused:
            if self.animation_id:
                self.root.after_cancel(self.animation_id)
                self.animation_id = None
            self.pause_button.configure(text="RESUME")
            self.status.configure(text="PAUSED • PEN UP", fg="#FF8A9E")
        else:
            self.pause_button.configure(text="PAUSE")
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
        self.online_request_id += 1
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
        self.root.destroy()
