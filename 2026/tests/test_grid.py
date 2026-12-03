import unittest

from utils.grid import Grid, from_list_of_coordinates, square_corners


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


class GridBasicsTests(unittest.TestCase):
    def test_empty_grid(self):
        for grid in (Grid([]), from_list_of_coordinates([])):
            self.assertEqual((grid.height, grid.width), (0, 0))
            self.assertNotIn((0, 0), grid)

    def test_contains_and_get(self):
        grid = Grid([list("ab"), list("cd")])
        self.assertIn((1, 1), grid)
        self.assertNotIn((2, 0), grid)
        self.assertEqual(grid.get(1, 0), "c")
        self.assertEqual(grid.get(-1, 0, "#"), "#")


class SquareHelperTests(unittest.TestCase):
    def test_coords_by_row(self):
        grid = Grid([list("#.#"), list("..."), list(".#.")])
        self.assertEqual(grid.coords_by_row("#"), {0: [0, 2], 2: [1]})

    def test_square_corners_axis_aligned(self):
        self.assertEqual(set(square_corners((0, 0), (2, 2))), {(0, 2), (2, 0)})

    def test_square_corners_rotated(self):
        self.assertEqual(set(square_corners((0, 2), (4, 2))), {(2, 0), (2, 4)})

    def test_square_corners_off_grid(self):
        self.assertIsNone(square_corners((0, 0), (0, 1)))


if __name__ == "__main__":
    unittest.main()