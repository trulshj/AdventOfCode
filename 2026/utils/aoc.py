import atexit
import json
import os
import re
from collections.abc import Callable

from utils import input as _input
from utils.timer import format_duration, start_timer

# run_all.py sets this to a file path; timings and answers are written there.
REPORT_ENV = "AOC_REPORT_FILE"

_total = start_timer()
_lap = start_timer()
_part_times: dict[int, float] = {}
_answers: dict[int, str] = {}


def _finish():
    total = _total.lap()
    print(f"Total: {format_duration(total)}")
    if path := os.environ.get(REPORT_ENV):
        with open(path, "w") as f:
            json.dump({"total": total, "parts": _part_times, "answers": _answers}, f)


# When run as a dayXX.py script: print a title now and the total time at exit.
if _found := _input.day_file():
    _path, _day = _found
    print(f" AoC {_path.parent.name} - Day {_day} ".center(32, "#"))
    atexit.register(_finish)


def _answer(part: int, data):
    elapsed = _lap.lap()
    _part_times[part] = elapsed
    _answers[part] = str(data)
    print(f"Part {part}: {data}  ({format_duration(elapsed)})")


def p1(data):
    _answer(1, data)


def p2(data):
    _answer(2, data)


def read() -> str:
    """The whole input as one string (trailing whitespace stripped)."""
    return _input.raw()


def lines() -> list[str]:
    return read().splitlines()


def coords(char) -> set[tuple[int, int]]:
    return {
        (y, x)
        for y, line in enumerate(lines())
        for x, c in enumerate(line)
        if c == char
    }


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
