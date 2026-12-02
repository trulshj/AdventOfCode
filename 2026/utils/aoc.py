import atexit
import re
from collections.abc import Callable

from utils import input as _input
from utils.timer import format_duration, start_timer


_total = start_timer()
_lap = start_timer()


def _print_total():
    print(f"Total: {format_duration(_total.lap())}")


# When run as a dayXX.py script: print a title now and the total time at exit.
if _found := _input.day_file():
    _path, _day = _found
    print(f" AoC {_path.parent.name} - Day {_day} ".center(32, "#"))
    atexit.register(_print_total)


def _answer(part: int, data):
    print(f"Part {part}: {data}  ({format_duration(_lap.lap())})")


def p1(data):
    _answer(1, data)


def p2(data):
    _answer(2, data)


def read() -> str:
    """The whole input as one string (trailing whitespace stripped)."""
    return _input.raw()


def lines() -> list[str]:
    return read().splitlines()


def sections() -> list[list[str]]:
    """Blank-line separated blocks, each split into lines."""
    return [block.splitlines() for block in read().split("\n\n")]


def ints(s: str | None = None) -> list[int]:
    """Every (signed) integer in s, or in the whole input."""
    return [int(x) for x in re.findall(r"-?\d+", read() if s is None else s)]


def regex(pattern: str | re.Pattern, cast: Callable | None = None) -> list[list]:
    """re.findall(pattern) applied to each input line.

    Without groups each line gives a list of strings, with groups a list of
    tuples. `cast` (e.g. int) is applied to every captured value.
    """
    compiled = re.compile(pattern)
    result = []
    for line in lines():
        matches = compiled.findall(line)
        if cast is not None:
            matches = [
                tuple(map(cast, m)) if isinstance(m, tuple) else cast(m)
                for m in matches
            ]
        result.append(matches)
    return result
