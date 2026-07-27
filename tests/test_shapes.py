import math
import os
import random
import unittest
from unittest.mock import patch

from pixel_pop_drawer.common.geometry import (
    blob_points,
    burst_points,
    creed_badge_points,
    flower_points,
    interpolate_path,
    pikachu_points,
    star_points,
)
from pixel_pop_drawer.online.client import (
    DEFAULT_API_URL,
    DEFAULT_MODEL,
    DRAWING_SCHEMA,
    LEGACY_RESPONSES_URL,
    USER_AGENT,
    _api_url,
    _response_text,
    generate_drawing,
    parse_drawing,
)
from pixel_pop_drawer.offline.prompts import (
    classify_prompt,
    generated_category,
    generated_palette,
    prompt_seed,
)


class ShapeTests(unittest.TestCase):
    def test_shape_generators_return_usable_closed_outlines(self):
        rng = random.Random(7)
        for generator in (
            star_points,
            burst_points,
            blob_points,
            flower_points,
            pikachu_points,
            creed_badge_points,
        ):
            points = generator(100, 120, 50, rng)
            self.assertGreaterEqual(len(points), 8)
            self.assertTrue(
                all(math.isfinite(value) for point in points for value in point)
            )

    def test_interpolated_path_closes_shape(self):
        points = [(0, 0), (20, 0), (20, 20), (0, 20)]
        path = interpolate_path(points, spacing=5)
        self.assertEqual(path[0], path[-1])
        self.assertGreater(len(path), len(points))

    def test_seed_makes_shapes_repeatable(self):
        first = star_points(0, 0, 100, random.Random(42))
        second = star_points(0, 0, 100, random.Random(42))
        self.assertEqual(first, second)

    def test_prompt_recognizes_requested_pictures(self):
        self.assertEqual(classify_prompt("draw picacho"), "pikachu")
        self.assertEqual(classify_prompt("Assassin's Creed"), "creed")
        self.assertEqual(classify_prompt("something new"), "generated")
        self.assertEqual(classify_prompt(""), "random")

    def test_open_prompt_interpreter(self):
        self.assertEqual(generated_category("a cat in a red hat"), "animal")
        self.assertEqual(generated_category("retro rocket"), "space")
        self.assertEqual(generated_category("totally original"), "monogram")
        self.assertEqual(prompt_seed("Blue Robot"), prompt_seed("blue robot"))
        palette = generated_palette("bright purple robot", random.Random(1))
        self.assertEqual(palette.fill, "#855CFF")

    def test_online_drawing_is_validated(self):
        drawing = parse_drawing(
            {
                "title": "Math Cat",
                "fill": "#ffaa00",
                "accent": "#00aaff",
                "detail": "#111111",
                "outline": [
                    [-0.8, 0.4],
                    [-0.7, -0.4],
                    [-0.4, -0.8],
                    [0, -1],
                    [0.4, -0.8],
                    [0.7, -0.4],
                    [0.8, 0.4],
                    [0, 0.9],
                ],
                "primitives": [
                    {
                        "kind": "oval",
                        "points": [[-0.4, -0.2], [-0.1, 0.1]],
                        "fill": "#ffffff",
                        "outline": "#111111",
                        "width": 2,
                        "text": "",
                        "font_size": 12,
                    }
                ],
            }
        )
        self.assertEqual(drawing.title, "Math Cat")
        self.assertEqual(drawing.fill, "#FFAA00")
        self.assertEqual(drawing.primitives[0].kind, "oval")

    def test_online_schema_uses_named_numeric_coordinates(self):
        point_schema = DRAWING_SCHEMA["properties"]["outline"]["items"]
        self.assertEqual(point_schema["properties"]["x"]["type"], "number")
        self.assertEqual(point_schema["properties"]["y"]["type"], "number")
        drawing = parse_drawing(
            {
                "title": "Object points",
                "fill": "#ffaa00",
                "accent": "#00aaff",
                "detail": "#111111",
                "outline": [
                    {"x": 0, "y": -1},
                    {"x": 0.7, "y": -0.7},
                    {"x": 1, "y": 0},
                    {"x": 0.7, "y": 0.7},
                    {"x": 0, "y": 1},
                    {"x": -0.7, "y": 0.7},
                    {"x": -1, "y": 0},
                    {"x": -0.7, "y": -0.7},
                ],
                "primitives": [],
            }
        )
        self.assertEqual(drawing.outline[0], (0.0, -1.0))

    def test_online_drawing_rejects_unsafe_coordinates(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            parse_drawing(
                {
                    "title": "Bad",
                    "fill": "#ffffff",
                    "accent": "#ffffff",
                    "detail": "#ffffff",
                    "outline": [[2, 0]] * 8,
                    "primitives": [],
                }
            )

    def test_online_mode_uses_groq_configuration(self):
        self.assertEqual(
            DEFAULT_API_URL, "https://api.groq.com/openai/v1/chat/completions"
        )
        self.assertEqual(DEFAULT_MODEL, "openai/gpt-oss-20b")
        self.assertEqual(USER_AGENT, "PixelPopDrawer/1.0")
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "GROQ_API_KEY"):
                generate_drawing("a blue triangle")

    def test_legacy_responses_url_is_migrated_to_chat_completions(self):
        with patch.dict(os.environ, {"PIXEL_POP_GROQ_API_URL": LEGACY_RESPONSES_URL}):
            self.assertEqual(_api_url(), DEFAULT_API_URL)

    def test_chat_completion_text_is_extracted(self):
        content = '{"title":"test"}'
        response = {"choices": [{"message": {"content": content}}]}
        self.assertEqual(_response_text(response), content)


if __name__ == "__main__":
    unittest.main()
