from itertools import combinations
from collections import defaultdict

import utils.aoc as aoc

trees = aoc.coords("#")
rows = defaultdict(list)
for y, x in sorted(trees):
    rows[y].append(x)

# Two trees in a row form a top edge; look for the bottom edge n rows down
aligned = 0
for y, xs in rows.items():
    for x1, x2 in combinations(xs, 2):
        n = x2 - x1
        if (y + n, x1) in trees and (y + n, x2) in trees:
            aligned += 1

aoc.p1(aligned)


def part2(trees):
    # Pack (y, x) into one int, which hashes faster than a tuple.
    # S only needs to be wide enough that corners off the grid can't collide.
    S = 4096
    # Doubled, so the corners never need halving
    keys = {2 * y * S + 2 * x for y, x in trees}
    squares = 0
    # The corners only land on whole cells if both ends share (y + x) parity
    for parity in (0, 1):
        # Precomputed per tree so each corner is one addition: a1 + b2 and b1 + a2
        group = [
            ((y - x) * S + (y + x), (y + x) * S - (y - x))
            for y, x in trees
            if (y + x) % 2 == parity
        ]
        for (a1, b1), (a2, b2) in combinations(group, 2):
            corner = a1 + b2
            if corner not in keys:
                continue
            opposite = a2 + b1
            if opposite in keys:
                squares += 1
    # Each square has two diagonals, so it was counted twice
    return squares // 2


aoc.p2(part2(trees))
