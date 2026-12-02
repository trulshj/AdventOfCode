from collections import deque

from utils import input as _input


def input_grid():
    return Grid([list(line) for line in _input.raw().splitlines()])


def from_list_of_coordinates(coordinates, default_value: str | int = 0, set_value: str | int = 1):
    if not coordinates:
        return Grid([])
    max_y = max(y for y, _ in coordinates)
    max_x = max(x for _, x in coordinates)
    grid_data = [[default_value for _ in range(max_x + 1)] for _ in range(max_y + 1)]
    for y, x in coordinates:
        grid_data[y][x] = set_value
    return Grid(grid_data)

class Grid:
    DELTAS = [(0, 1), (0, -1), (1, 0), (-1, 0),
              (1, 1), (1, -1), (-1, 1), (-1, -1)]
    ORTHO_DELTAS = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    def __init__(self, grid: list[list[str | int]]):
        self._grid = grid
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0

    def __getitem__(self, y):
        return self._grid[y]

    def __setitem__(self, y, data):
        self._grid[y] = data

    def __contains__(self, pos):
        return self.in_bounds(*pos)

    def get(self, y, x, default=None):
        return self._grid[y][x] if self.in_bounds(y, x) else default

    def __iter__(self):
        yield from self._grid

    def __str__(self):
        s = ""
        for row in self._grid:
            s += "".join(str(x) for x in row) + "\n"
        return s

    def in_bounds(self, y, x):
        return 0 <= y < self.height and 0 <= x < self.width

    def filter_cells(self, filter):
        for y, row in enumerate(self._grid):
            for x, cell in enumerate(row):
                if filter(y, x, cell):
                    yield (y, x)

    def coords_with_value(self, value):
        return self.filter_cells(lambda _y, _x, cell: cell == value)

    def neighbour_coords(self, y, x, ortho=False):
        for dy, dx in (self.DELTAS if not ortho else self.ORTHO_DELTAS):
            if self.in_bounds(ny := dy + y, nx := dx + x):
                yield (ny, nx)

    def neighbours(self, y: int, x: int, ortho=False, filter=None):
        for ny, nx in self.neighbour_coords(y, x, ortho):
            cell = self._grid[ny][nx]
            if filter is None or filter(cell):
                yield (ny, nx), cell

    def count_neighbours(self, y: int, x: int, ortho=False, filter=None):
        return sum(1 for _ in self.neighbours(y, x, ortho, filter))

    def copy(self):
        return Grid([row[:] for row in self._grid])

    def bulk_set(self, coordinates, data):
        for y, x in coordinates:
            self._grid[y][x] = data

    def fill_closed_path(self, coordinates, value, background_value):
        """Draw an orthogonal closed path and fill enclosed background cells.

        Existing non-background cells are preserved and act as barriers.
        Coordinates must be in bounds and consecutive points axis-aligned.
        """
        if not coordinates:
            return

        segments = list(zip(coordinates, coordinates[1:] + coordinates[:1]))
        for (y1, x1), (y2, x2) in segments:
            if not self.in_bounds(y1, x1) or not self.in_bounds(y2, x2):
                raise ValueError("Path coordinates must be within the grid")
            if y1 != y2 and x1 != x2:
                raise ValueError("Path segments must be axis-aligned")

        for (y1, x1), (y2, x2) in segments:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    if self[y][x] == background_value:
                        self[y][x] = value

        outside = set()
        queue = deque()
        for y, x in self.coords_with_value(background_value):
            if y == 0 or y == self.height - 1 or x == 0 or x == self.width - 1:
                outside.add((y, x))
                queue.append((y, x))

        while queue:
            y, x = queue.popleft()
            for ny, nx in self.neighbour_coords(y, x, ortho=True):
                if self[ny][nx] == background_value and (ny, nx) not in outside:
                    outside.add((ny, nx))
                    queue.append((ny, nx))

        for y, x in self.coords_with_value(background_value):
            if (y, x) not in outside:
                self[y][x] = value

        return self


def left(p: tuple[int, int]):
    return (p[0], p[1]-1)


def right(p: tuple[int, int]):
    return (p[0], p[1]+1)


def up(p: tuple[int, int]):
    return (p[0]-1, p[1])


def down(p: tuple[int, int]):
    return (p[0]+1, p[1])
