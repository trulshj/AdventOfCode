"""Locate and read the puzzle input for the running dayXX.py file."""

import re
import sys
from functools import cache
from pathlib import Path

DAY_RE = re.compile(r"^day(\d{2})(?:_.*)?\.py$")


def day_file() -> tuple[Path, str] | None:
    """Return (path, day) of the dayXX.py being run, or None if there isn't one.

    Walks the whole call stack first, so day modules executed via runpy (tests)
    are found, then falls back to the __main__ module.
    """
    frame = sys._getframe(1)
    while frame is not None:
        path = Path(frame.f_code.co_filename)
        if match := DAY_RE.match(path.name):
            return path.resolve(), match.group(1)
        frame = frame.f_back

    main_file = getattr(sys.modules.get("__main__"), "__file__", None)
    if main_file and (match := DAY_RE.match(Path(main_file).name)):
        return Path(main_file).resolve(), match.group(1)
    return None


def input_path() -> Path:
    """`python dayXX.py example.txt` reads example.txt; otherwise inputXX.txt."""
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    found = day_file()
    if found is None:
        raise RuntimeError(
            "Could not figure out which AoC day to read. "
            "Is the file following the naming scheme 'dayXX.py'?"
        )
    path, day = found
    return path.parent / f"input{day}.txt"


@cache
def _read(path: Path) -> str:
    return path.read_text().rstrip()


def raw() -> str:
    """The whole input, with trailing whitespace stripped. Read once per file."""
    return _read(input_path())
