from collections import Counter

import utils.aoc as aoc

c = [value for value, _ in Counter(aoc.lines()).most_common()]
part1 = int(c[0]) * int(c[1]) * int(c[2])
part2 = int(c[-1]) * int(c[-2]) * int(c[-3])

aoc.p1(part1)
aoc.p2(part2)
