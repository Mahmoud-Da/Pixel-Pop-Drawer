import math
import random
import unittest

from pixel_pop_drawer.app import (
    blob_points,
    burst_points,
    classify_prompt,
    creed_badge_points,
    flower_points,
    generated_category,
    generated_palette,
    interpolate_path,
    pikachu_points,
    prompt_seed,
    star_points,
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
            self.assertTrue(all(math.isfinite(value) for point in points for value in point))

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


if __name__ == "__main__":
    unittest.main()
