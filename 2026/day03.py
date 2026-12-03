from itertools import combinations

import utils.aoc as aoc
from utils.grid import input_grid, square_corners

grid = input_grid()
trees = set(grid.coords_with_value('#'))

aligned = 0
for y, xs in grid.coords_by_row('#').items():
    for x1, x2 in combinations(xs, 2):
        n = x2 - x1
        if (y + n, x1) in trees and (y + n, x2) in trees:
            aligned += 1

aoc.p1(aligned)

rotated = 0
for p1, p2 in combinations(trees, 2):
    corners = square_corners(p1, p2)
    if corners and all(c in trees for c in corners):
        rotated += 1

aoc.p2(rotated // 2)
