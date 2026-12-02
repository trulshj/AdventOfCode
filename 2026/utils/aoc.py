import sys
from pathlib import Path

import utils.callee as callee
from utils.time import start_timer


def _print_title():
    main_file = getattr(sys.modules.get("__main__"), "__file__", None)
    if not main_file:
        return
    path = Path(main_file).resolve()
    match = callee.DAY_RE.match(path.name)
    if match:
        year = path.parent.name
        print(f" AoC {year} - Day {match.group(1)} ".center(32, "#"))


_print_title()
_timer = start_timer()


def p1(data):
    print("Part 1:", data)


def p2(data):
    print("Part 2:", data)
    _timer.stop().print()


def read():
    with open(callee.get_input_path()) as f:
        return f.read().rstrip()

    
def readlines():
    with open(callee.get_input_path()) as f:
        return f.readlines()


def lines():
    with open(callee.get_input_path()) as f:
        return [x.rstrip() for x in f.readlines()]


def sections():
    with open(callee.get_input_path()) as f:
        return (x.split() for x in f.read().split("\n\n"))
