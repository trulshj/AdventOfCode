"""Run every dayXX.py and report runtimes.

Usage:
    uv run run_all.py            # all days
    uv run run_all.py 3 7 12     # only these days
    uv run run_all.py --answers  # also show the answers
    uv run run_all.py -n 10      # median of 10 runs per day
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import median

from utils.input import DAY_RE
from utils.timer import format_duration

ROOT = Path(__file__).resolve().parent
REPORT_ENV = "AOC_REPORT_FILE"  # must match utils.aoc.REPORT_ENV
MIN_BAR_WIDTH, MAX_BAR_WIDTH = 10, 80

BOLD, DIM, RED, YELLOW, GREEN, BLUE, MAGENTA, RESET = (
    ("\033[1m", "\033[2m", "\033[31m", "\033[33m", "\033[32m", "\033[34m", "\033[35m", "\033[0m")
    if sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    else ("",) * 8
)
PART_COLOURS = {1: BLUE, 2: MAGENTA}


def day_number(path: Path) -> int:
    match = DAY_RE.match(path.name)
    if match is None:
        raise ValueError(f"{path.name} is not a dayXX.py file")
    return int(match.group(1))


def find_days(selected: set[int]) -> list[Path]:
    days = sorted(p for p in ROOT.glob("day*.py") if DAY_RE.match(p.name))
    if selected:
        days = [p for p in days if day_number(p) in selected]
    return days


def run_day(path: Path) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        report_file = Path(tmp) / "report.json"
        env = {**os.environ, REPORT_ENV: str(report_file)}
        start = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, path.name], cwd=ROOT, env=env,
            capture_output=True, text=True,
        )
        wall = time.perf_counter() - start
        report = json.loads(report_file.read_text()) if report_file.exists() else {}

    return {
        "name": path.stem,
        "day": day_number(path),
        "ok": proc.returncode == 0,
        "error": proc.stderr.strip().splitlines()[-1:] if proc.returncode else [],
        "wall": wall,
        "total": report.get("total"),
        "parts": {int(k): v for k, v in report.get("parts", {}).items()},
        "answers": {int(k): v for k, v in report.get("answers", {}).items()},
    }


def combine(runs: list[dict]) -> dict:
    """Merge repeated runs of one day: median times, plus how much they varied."""
    first, last = runs[0], runs[-1]
    if not last["ok"]:
        return last
    totals = [r["total"] for r in runs if r["total"] is not None]
    return {
        **first,
        "wall": median(r["wall"] for r in runs),
        "total": median(totals) if totals else None,
        # Half the range, so it reads as "median ± spread"
        "spread": (max(totals) - min(totals)) / 2 if totals else None,
        "parts": {
            k: median(r["parts"][k] for r in runs if k in r["parts"])
            for k in first["parts"]
        },
        "consistent": all(r["answers"] == first["answers"] for r in runs),
    }


def colour_for(seconds: float) -> str:
    if seconds >= 1:
        return RED
    if seconds >= 0.1:
        return YELLOW
    return GREEN


def fmt(seconds: float | None) -> str:
    return format_duration(seconds) if seconds is not None else "-"


def bar_width(used: int) -> int:
    """Whatever the terminal has left after `used` columns and the percentage."""
    spare = shutil.get_terminal_size().columns - used - len(" 100%")
    return max(MIN_BAR_WIDTH, min(spare, MAX_BAR_WIDTH))


def bar(parts: dict[int, float], longest: float, width: int) -> str:
    """Stacked bar with one coloured segment per part, scaled to the slowest day."""
    if not longest:
        return ""
    p1, p2 = parts.get(1, 0), parts.get(2, 0)
    # Round the running total so the segments always add up to the full bar
    end1 = round(width * p1 / longest)
    end2 = round(width * (p1 + p2) / longest)
    widths = {1: end1, 2: end2 - end1}
    if not end2 and p1 + p2:  # too fast to show: keep a sliver for the slower part
        widths[1 if p1 >= p2 else 2] = 1
    return "".join(PART_COLOURS[k] + "█" * w for k, w in widths.items()) + RESET


def legend() -> str:
    if not RESET:  # without colours the segments look identical
        return ""
    return "  ".join(f"{c}█{RESET} part {k}" for k, c in PART_COLOURS.items())


def fastest_per_day(results: list[dict]) -> list[dict]:
    """The quickest working version of each day, e.g. day03_numpy over day03."""
    best = {}
    for r in results:
        if r["ok"] and r["total"] is not None:
            if r["day"] not in best or r["total"] < best[r["day"]]["total"]:
                best[r["day"]] = r
    return list(best.values())


def ordered_rows(results: list[dict], counted: list[dict]) -> list[tuple[str, dict, dict | None]]:
    """Each day's fastest version, with its other versions as a tree underneath.

    Gives (label, result, main) per row, where main is None for a day's own row
    and the day's fastest version for the rows under it.
    """
    fastest = {r["day"]: r for r in counted}
    by_day: dict[int, list[dict]] = {}
    for r in results:
        by_day.setdefault(r["day"], []).append(r)

    rows = []
    for day, versions in sorted(by_day.items()):
        main = fastest.get(day, versions[0])
        others = sorted((v for v in versions if v is not main),
                        key=lambda v: (not v["ok"], v["total"] or 0))
        rows.append((main["name"], main, None))
        for i, v in enumerate(others):
            branch = "└" if i == len(others) - 1 else "├"
            rows.append((f"  {branch} {v['name']}", v, main))
    return rows


def print_report(results: list[dict], show_answers: bool, runs: int):
    timed = [r for r in results if r["total"] is not None]
    # Sum, shares, bars and the slowest list only count one version per day
    counted = fastest_per_day(results)
    counted_names = {r["name"] for r in counted}
    longest = max((r["total"] for r in counted), default=0)
    grand_total = sum(r["total"] for r in counted)
    repeated = runs > 1
    rows = ordered_rows(results, counted)
    name_width = max([8] + [len(label) + 2 for label, _, _ in rows])

    spread_header = f"{'±':>10}" if repeated else ""
    header = (f"{'Day':<{name_width}}{'Part 1':>10}{'Part 2':>10}{'Total':>10}"
              f"{spread_header}{'Wall':>10}  ")
    width = bar_width(len(header))
    rule = "─" * (len(header) + width)
    print(f"\n{BOLD}{header}Share of total{RESET}  {legend()}")
    print(rule)
    for label, r, main in rows:
        if not r["ok"]:
            msg = r["error"][0] if r["error"] else "failed"
            print(f"{label:<{name_width}}{RED}FAILED{RESET}  {DIM}{msg}{RESET}")
            continue
        p = r["parts"]
        total_colour = colour_for(r["total"]) if r["total"] is not None else ""
        spread = f"{DIM}{'±' + fmt(r['spread']):>10}{RESET}" if repeated else ""
        line = (f"{label:<{name_width}}{fmt(p.get(1)):>10}{fmt(p.get(2)):>10}"
                f"{total_colour}{fmt(r['total']):>10}{RESET}{spread}"
                f"{DIM}{fmt(r['wall']):>10}{RESET}  ")
        total = r["total"]
        if total is not None and r["name"] in counted_names:
            share = total / grand_total if grand_total else 0
            line += f"{bar(p, longest, width)} {DIM}{share:.0%}{RESET}"
        elif total is not None and main is not None and main["name"] in counted_names:
            line += f"{DIM}{total / main['total']:.1f}× slower{RESET}"
        print(line)
        if not r.get("consistent", True):
            print(f"{'':<{name_width}}{YELLOW}answers differ between runs{RESET}")
        if show_answers and r["answers"]:
            answers = "   ".join(f"p{k}: {v}" for k, v in sorted(r["answers"].items()))
            print(f"{'':<{name_width}}{DIM}{answers}{RESET}")

    print(rule)
    wall_total = sum(r["wall"] for r in counted)
    print(f"{BOLD}{'Sum':<{name_width}}{'':>20}{fmt(grand_total):>10}{RESET}"
          f"{' ' * len(spread_header)}{DIM}{fmt(wall_total):>10}{RESET}")

    slowest = sorted(counted, key=lambda r: r["total"], reverse=True)[:3]
    if slowest:
        print(f"\n{BOLD}Slowest{RESET}")
        for i, r in enumerate(slowest, 1):
            parts = r["parts"]
            worst = max(parts, key=parts.get) if parts else None
            detail = f" (mostly part {worst})" if worst and len(parts) > 1 else ""
            print(f"  {i}. {r['name']:<{name_width}}{colour_for(r['total'])}"
                  f"{fmt(r['total'])}{RESET}{detail}")

    failed = [r["name"] for r in results if not r["ok"]]
    if failed:
        print(f"\n{RED}{len(failed)} failed: {', '.join(failed)}{RESET}")
    unstable = [r["name"] for r in results if not r.get("consistent", True)]
    if unstable:
        print(f"\n{YELLOW}Answers changed between runs: {', '.join(unstable)}{RESET}")
    print(f"\n{DIM}Total = time inside the solution (from importing utils.aoc). "
          f"Wall = whole process, including interpreter startup.{RESET}")
    if len(counted) < len(timed):
        print(f"{DIM}Days with several versions count only the fastest in Sum and shares.{RESET}")
    if repeated:
        print(f"{DIM}Times are the median of {runs} runs; ± is half the range of Total.{RESET}")


def positive_int(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return n


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run every dayXX.py and report runtimes.")
    parser.add_argument("days", nargs="*", type=int, help="only run these days")
    parser.add_argument("--answers", action="store_true", help="also show the answers")
    parser.add_argument("-n", "--runs", type=positive_int, default=1, metavar="N",
                        help="run each day N times and report the median")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    days = find_days(set(args.days))
    if not days:
        print("No solutions found.")
        return 1

    results = []
    for path in days:
        runs = []
        for i in range(args.runs):
            count = f" ({i + 1}/{args.runs})" if args.runs > 1 else ""
            print(f"{DIM}running {path.name}{count}...{RESET}", end="\r", flush=True)
            runs.append(run_day(path))
            if not runs[-1]["ok"]:
                break  # no point repeating a crash
        results.append(combine(runs))
    print(" " * 40, end="\r")

    print_report(results, args.answers, args.runs)
    ok = all(r["ok"] and r.get("consistent", True) for r in results)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
