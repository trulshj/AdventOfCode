from itertools import combinations
from collections import defaultdict

import utils.aoc as aoc

trees = aoc.coords("#")
rows = defaultdict(list)
for y, x in sorted(trees):
    rows[y].append(x)

aligned = 0
for y, xs in rows.items():
    for x1, x2 in combinations(xs, 2):
        n = x2 - x1
        if (y + n, x1) in trees and (y + n, x2) in trees:
            aligned += 1

aoc.p1(aligned)


def part2(trees):
    matches = 0
    # The other two corners only land on whole cells when both ends of the
    # diagonal have the same (y + x) parity, so only pair trees within a group.
    for parity in (0, 1):
        group = [(y, x) for y, x in trees if (y + x) % 2 == parity]
        for (y1, x1), (y2, x2) in combinations(group, 2):
            # Stay in integers: (sum_y, sum_x) is twice the centre,
            # (dy, dx) is the full diagonal from tree 1 to tree 2.
            sum_y, sum_x = y1 + y2, x1 + x2
            dy, dx = y2 - y1, x2 - x1
            # The other diagonal is this one turned 90°: (dy, dx) -> (dx, -dy).
            corner = ((sum_y + dx) // 2, (sum_x - dy) // 2)
            if corner not in trees:
                continue
            opposite = ((sum_y - dx) // 2, (sum_x + dy) // 2)
            if opposite in trees:
                matches += 1
    # Every square has two diagonals, so it was found twice.
    return matches // 2


aoc.p2(part2(trees))
