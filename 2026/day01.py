import utils.aoc as aoc
from collections import Counter
from math import prod

c = [value for value, _ in Counter(int(x) for x in aoc.lines()).most_common()]
part1 = prod(c[:3])
part2 = prod(c[-3:])

aoc.p1(part1)
aoc.p2(part2)
