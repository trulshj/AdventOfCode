import utils.aoc as aoc
from collections import Counter
from itertools import pairwise

ROYGBV = "roygbv"
START = "r"

DIST = {
    (a, b): (j - i - 1) % len(ROYGBV) + 1
    for i, a in enumerate(ROYGBV)
    for j, b in enumerate(ROYGBV)
}


def part1(sequence):
    moves = Counter(pairwise(START + sequence))
    return sum(DIST[move] * n for move, n in moves.items())


def part2(sequence):
    counts = Counter(sequence)
    order = "rvbgyo"

    total, current = 0, START
    for c in order:
        if counts[c]:
            total += DIST[current, c] + 6 * (counts[c] - 1)
            current = c
    return total


sequence = aoc.read().strip()
aoc.p1(part1(sequence))
aoc.p2(part2(sequence))
