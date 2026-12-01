from itertools import combinations

import utils.aoc as aoc
import utils.grid as grid

tiles = [x.rstrip().split(",") for x in aoc.readlines()]
tiles = [[int(y) for y in x] for x in tiles]

def area_between(a, b):
    y1,x1 = a
    y2,x2 = b
    width = abs(x1 - x2) + 1
    height = abs(y1 - y2) + 1
    return width * height

max_area = 0
for tile, other in combinations(tiles, 2):
    area = area_between(tile, other)
    if area > max_area:
        max_area = area
print(max_area)

ys = sorted({y + offset for y, _ in tiles for offset in (-1, 0, 1)})
xs = sorted({x + offset for _, x in tiles for offset in (-1, 0, 1)})
y_indices = {y: index for index, y in enumerate(ys)}
x_indices = {x: index for index, x in enumerate(xs)}
compressed_tiles = [(y_indices[y], x_indices[x]) for y, x in tiles]
map = grid.Grid([[" "] * len(xs) for _ in ys])
map.bulk_set(compressed_tiles, "X")
map.fill_closed_path(compressed_tiles, value="#", background_value=" ")

empty_counts = [[0] * (map.width + 1) for _ in range(map.height + 1)]
for y in range(map.height):
    row_count = 0
    for x in range(map.width):
        row_count += map[y][x] == " "
        empty_counts[y + 1][x + 1] = empty_counts[y][x + 1] + row_count

max_filled_area = 0
for tile, other in combinations(tiles, 2):
    area = area_between(tile, other)
    if area <= max_filled_area:
        continue
    y1, y2 = sorted((y_indices[tile[0]], y_indices[other[0]]))
    x1, x2 = sorted((x_indices[tile[1]], x_indices[other[1]]))
    empty = (
        empty_counts[y2 + 1][x2 + 1] - empty_counts[y1][x2 + 1]
        - empty_counts[y2 + 1][x1] + empty_counts[y1][x1]
    )
    if empty == 0:
        max_filled_area = area
print(max_filled_area)

