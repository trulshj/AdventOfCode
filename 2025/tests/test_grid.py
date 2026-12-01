import unittest

from utils.grid import Grid


class FillClosedPathTests(unittest.TestCase):
    def test_concave_path_preserves_tiles_and_exterior(self):
        points = [(1, 1), (1, 5), (3, 5), (3, 3), (5, 3), (5, 1)]
        grid = Grid([list("      ") for _ in range(6)])
        grid.bulk_set(points, "X")

        grid.fill_closed_path(points, "#", " ")

        self.assertEqual(list(grid), [list(row) for row in [
            "      ", " X###X", " #####", " ##X#X", " ###  ", " X#X  "
        ]])

    def test_shared_edge_fills_both_loops(self):
        points = [(1, 1), (1, 3), (3, 3), (3, 1),
                  (1, 1), (1, 5), (3, 5), (3, 3), (1, 3)]
        grid = Grid([list("      ") for _ in range(4)])
        grid.bulk_set(points, "X")

        grid.fill_closed_path(points, "#", " ")

        self.assertEqual(list(grid), [list(row) for row in [
            "      ", " X#X#X", " #####", " X#X#X"
        ]])

    def test_path_on_grid_boundary(self):
        points = [(0, 0), (0, 2), (2, 2), (2, 0)]
        grid = Grid([list("   ") for _ in range(3)])
        grid.bulk_set(points, "X")

        grid.fill_closed_path(points, "#", " ")

        self.assertEqual(list(grid), [list(row) for row in ["X#X", "###", "X#X"]])

    def test_invalid_path_does_not_change_grid(self):
        for points in ([(0, 0), (1, 1)], [(0, 0), (0, 3)]):
            with self.subTest(points=points):
                grid = Grid([list("   ") for _ in range(3)])
                with self.assertRaises(ValueError):
                    grid.fill_closed_path(points, "#", " ")
                self.assertEqual(list(grid), [list("   ") for _ in range(3)])


if __name__ == "__main__":
    unittest.main()