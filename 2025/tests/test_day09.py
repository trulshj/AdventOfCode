import contextlib
import io
import runpy
import unittest
from itertools import combinations
from unittest.mock import patch

from utils.grid import from_list_of_coordinates


class Day09Tests(unittest.TestCase):
    def filled_area(self, points):
        lines = [f"{y},{x}\n" for y, x in points]
        output = io.StringIO()
        with patch("utils.aoc.readlines", return_value=lines), contextlib.redirect_stdout(output):
            runpy.run_module("day09", run_name="__main__")
        return int(output.getvalue().splitlines()[-1])

    def test_sample_excludes_rectangles_outside_shape(self):
        points = [(7, 1), (11, 1), (11, 7), (9, 7),
                  (9, 5), (2, 5), (2, 3), (7, 3)]
        self.assertEqual(self.filled_area(points), 24)

    def test_single_pair_is_considered(self):
        self.assertEqual(self.filled_area([(0, 0), (0, 3)]), 4)

    def test_large_coordinates_preserve_area_and_exterior(self):
        points = [(7, 1), (11, 1), (11, 7), (9, 7),
                  (9, 5), (2, 5), (2, 3), (7, 3)]
        scaled = [(1_000_000_000 + y * 100_000, 1_000_000_000 + x * 100_000)
                  for y, x in points]
        self.assertEqual(self.filled_area(scaled), 700_001 * 200_001)

    def test_compression_matches_uncompressed_grid(self):
        paths = [
            [(1, 1), (1, 7), (7, 7), (7, 5), (2, 5), (2, 3), (7, 3), (7, 1)],
            [(1, 1), (1, 3), (3, 3), (3, 1), (1, 1),
             (1, 5), (3, 5), (3, 3), (1, 3)],
        ]
        for points in paths:
            with self.subTest(points=points):
                grid = from_list_of_coordinates(points, default_value=" ", set_value="X")
                grid.fill_closed_path(points, "#", " ")
                expected = 0
                for (y1, x1), (y2, x2) in combinations(points, 2):
                    ys = range(min(y1, y2), max(y1, y2) + 1)
                    xs = range(min(x1, x2), max(x1, x2) + 1)
                    if all(grid[y][x] != " " for y in ys for x in xs):
                        expected = max(expected, len(ys) * len(xs))
                self.assertEqual(self.filled_area(points), expected)


if __name__ == "__main__":
    unittest.main()