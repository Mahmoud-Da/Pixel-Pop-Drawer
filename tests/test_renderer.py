import random
import unittest

from pixel_pop_drawer.common.geometry import blob_points
from pixel_pop_drawer.common.renderer import StickerRenderer
from pixel_pop_drawer.common.theme import PALETTES
from pixel_pop_drawer.online.client import parse_drawing


class FakeCanvas:
    """Small Tkinter canvas stand-in for renderer unit tests."""

    def __init__(self):
        self.created = []

    def __getattr__(self, name):
        if not name.startswith("create_"):
            raise AttributeError(name)

        def create(*args, **kwargs):
            self.created.append((name, args, kwargs))
            return len(self.created)

        return create

    @staticmethod
    def winfo_width():
        return 800

    @staticmethod
    def winfo_height():
        return 500


class StickerRendererTests(unittest.TestCase):
    def setUp(self):
        self.canvas = FakeCanvas()
        self.renderer = StickerRenderer(self.canvas, random.Random(7))
        self.points = blob_points(400, 250, 140, random.Random(3))

    def test_all_offline_renderer_strategies_create_canvas_items(self):
        scenarios = [
            ("random", "monogram"),
            ("pikachu", "monogram"),
            ("creed", "monogram"),
            ("generated", "space"),
            ("generated", "animal"),
            ("generated", "nature"),
            ("generated", "food"),
            ("generated", "music"),
            ("generated", "tech"),
            ("generated", "vehicle"),
            ("generated", "love"),
            ("generated", "monogram"),
        ]
        for design_type, generated_kind in scenarios:
            with self.subTest(design_type=design_type, generated_kind=generated_kind):
                items = self.renderer.render(
                    self.points,
                    PALETTES[0],
                    design_type,
                    prompt="test sticker",
                    generated_kind=generated_kind,
                )
                self.assertGreaterEqual(len(items), 4)

    def test_online_renderer_draws_validated_primitives(self):
        drawing = parse_drawing(
            {
                "title": "AI badge",
                "fill": "#FFAA00",
                "accent": "#00AAFF",
                "detail": "#111111",
                "outline": [
                    [0, -1],
                    [0.7, -0.7],
                    [1, 0],
                    [0.7, 0.7],
                    [0, 1],
                    [-0.7, 0.7],
                    [-1, 0],
                    [-0.7, -0.7],
                ],
                "primitives": [
                    {
                        "kind": "text",
                        "points": [[0, 0]],
                        "fill": "#111111",
                        "outline": "",
                        "width": 1,
                        "text": "AI",
                        "font_size": 20,
                    }
                ],
            }
        )
        items = self.renderer.render(
            self.points,
            PALETTES[0],
            "online",
            online_drawing=drawing,
        )
        self.assertTrue(
            any(name == "create_text" for name, _args, _kwargs in self.canvas.created)
        )
        self.assertGreaterEqual(len(items), 4)


if __name__ == "__main__":
    unittest.main()
