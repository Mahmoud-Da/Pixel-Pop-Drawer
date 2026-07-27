import random
import unittest

from pixel_pop_drawer.offline.designs import DesignFactory
from pixel_pop_drawer.online.client import parse_drawing


class DesignFactoryTests(unittest.TestCase):
    def setUp(self):
        self.factory = DesignFactory(random.Random(5))

    def test_factory_builds_each_design_type(self):
        for design_type in ("random", "pikachu", "creed", "generated"):
            with self.subTest(design_type=design_type):
                design = self.factory.create(
                    design_type,
                    "purple space rocket",
                    300,
                    200,
                    100,
                )
                self.assertTrue(design.name)
                self.assertGreaterEqual(len(design.points), 8)

    def test_factory_scales_online_design(self):
        drawing = parse_drawing(
            {
                "title": "Octagon",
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
                "primitives": [],
            }
        )
        design = self.factory.create("online", "octagon", 300, 200, 100, drawing)
        self.assertEqual(design.name, "OCTAGON")
        self.assertEqual(design.points[0], (300, 100))


if __name__ == "__main__":
    unittest.main()
