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
    squares = 0
    for parity in (0, 1):
        group = [(y + x, y - x) for y, x in trees if (y + x) % 2 == parity]
        for (s1, d1), (s2, d2) in combinations(group, 2):
            corner = (d1 + s2) // 2, (s1 - d2) // 2
            if corner not in trees:
                continue
            opposite = (s1 + d2) // 2, (-d1 + s2) // 2
            if opposite in trees:
                squares += 1
    return squares // 2


aoc.p2(part2(trees))
