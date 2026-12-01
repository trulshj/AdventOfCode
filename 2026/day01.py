import utils.aoc as aoc
from collections import Counter
from math import prod

c = Counter(int(x) for x in aoc.lines())
first = lambda x: x[0]
part1 = prod(map(first, c.most_common(3)))
part2 = prod(map(first, c.most_common()[:-4:-1]))

print(part1)
print(part2)
