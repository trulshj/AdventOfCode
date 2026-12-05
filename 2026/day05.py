from collections import deque
from collections.abc import Callable

import utils.aoc as aoc


def make_button(label: str) -> Callable[[int], int]:
    if label.isdigit():
        digit = int(label)
        return lambda x: x * 10 + digit
    if label.startswith("*"):
        factor = int(label[1:])
        return lambda x: x * factor
    if label.startswith("/"):
        divisor = int(label[1:])
        return lambda x: x // divisor
    if "->" in label:
        old, new = label.split("->")
        return lambda x: int(str(x).replace(old, new))
    if label == "oct":
        return lambda x: int(f"{x:o}")
    if label == "bksp":
        return lambda x: x // 10
    raise ValueError(f"Unknown button label: {label}")


buttons = [make_button(label) for label in aoc.regex(r"\[(.*?)\]")[0]]

numbers = {0}
for _ in range(3):
    numbers = {button(n) for n in numbers for button in buttons}
aoc.p1(sum(numbers))


LIMIT = 9999

reachable = {0}
queue = deque([0])
while queue:
    current = queue.popleft()
    for button in buttons:
        new = button(current)
        if new <= LIMIT and new not in reachable:
            reachable.add(new)
            queue.append(new)

aoc.p2(sum(reachable))
