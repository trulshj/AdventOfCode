"""Run every dayXX.py and report runtimes.

Usage:
    uv run run_all.py            # all days
    uv run run_all.py 3 7 12     # only these days
    uv run run_all.py --answers  # also show the answers
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from utils.input import DAY_RE
from utils.timer import format_duration

ROOT = Path(__file__).resolve().parent
REPORT_ENV = "AOC_REPORT_FILE"  # must match utils.aoc.REPORT_ENV
BAR_WIDTH = 24

BOLD, DIM, RED, YELLOW, GREEN, RESET = (
    ("\033[1m", "\033[2m", "\033[31m", "\033[33m", "\033[32m", "\033[0m")
    if sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    else ("",) * 6
)


def find_days(selected: set[int]) -> list[Path]:
    days = sorted(p for p in ROOT.glob("day*.py") if DAY_RE.match(p.name))
    if selected:
        days = [p for p in days if int(DAY_RE.match(p.name).group(1)) in selected]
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
        "ok": proc.returncode == 0,
        "error": proc.stderr.strip().splitlines()[-1:] if proc.returncode else [],
        "wall": wall,
        "total": report.get("total"),
        "parts": {int(k): v for k, v in report.get("parts", {}).items()},
        "answers": {int(k): v for k, v in report.get("answers", {}).items()},
    }


def colour_for(seconds: float) -> str:
    if seconds >= 1:
        return RED
    if seconds >= 0.1:
        return YELLOW
    return GREEN


def fmt(seconds: float | None) -> str:
    return format_duration(seconds) if seconds is not None else "-"


def bar(seconds: float, longest: float) -> str:
    filled = round(BAR_WIDTH * seconds / longest) if longest else 0
    return colour_for(seconds) + "█" * max(filled, 1 if seconds else 0) + RESET


def print_report(results: list[dict], show_answers: bool):
    timed = [r for r in results if r["total"] is not None]
    longest = max((r["total"] for r in timed), default=0)
    grand_total = sum(r["total"] for r in timed)

    header = f"{'Day':<8}{'Part 1':>10}{'Part 2':>10}{'Total':>10}{'Wall':>10}  "
    print(f"\n{BOLD}{header}{'Share of total'}{RESET}")
    print("─" * (len(header) + BAR_WIDTH))
    for r in results:
        if not r["ok"]:
            msg = r["error"][0] if r["error"] else "failed"
            print(f"{r['name']:<8}{RED}FAILED{RESET}  {DIM}{msg}{RESET}")
            continue
        p = r["parts"]
        line = (f"{r['name']:<8}{fmt(p.get(1)):>10}{fmt(p.get(2)):>10}"
                f"{fmt(r['total']):>10}{DIM}{fmt(r['wall']):>10}{RESET}  ")
        if r["total"] is not None:
            share = r["total"] / grand_total if grand_total else 0
            line += f"{bar(r['total'], longest)} {DIM}{share:.0%}{RESET}"
        print(line)
        if show_answers and r["answers"]:
            answers = "   ".join(f"p{k}: {v}" for k, v in sorted(r["answers"].items()))
            print(f"{'':<8}{DIM}{answers}{RESET}")

    print("─" * (len(header) + BAR_WIDTH))
    wall_total = sum(r["wall"] for r in results)
    print(f"{BOLD}{'Sum':<8}{'':>20}{fmt(grand_total):>10}{RESET}"
          f"{DIM}{fmt(wall_total):>10}{RESET}")

    slowest = sorted(timed, key=lambda r: r["total"], reverse=True)[:3]
    if slowest:
        print(f"\n{BOLD}Slowest{RESET}")
        for i, r in enumerate(slowest, 1):
            parts = r["parts"]
            worst = max(parts, key=parts.get) if parts else None
            detail = f" (mostly part {worst})" if worst and len(parts) > 1 else ""
            print(f"  {i}. {r['name']}  {colour_for(r['total'])}"
                  f"{fmt(r['total'])}{RESET}{detail}")

    failed = [r["name"] for r in results if not r["ok"]]
    if failed:
        print(f"\n{RED}{len(failed)} failed: {', '.join(failed)}{RESET}")
    print(f"\n{DIM}Total = time inside the solution (from importing utils.aoc). "
          f"Wall = whole process, including interpreter startup.{RESET}")


def main(argv: list[str]) -> int:
    show_answers = "--answers" in argv
    selected = {int(a) for a in argv if a.isdigit()}
    days = find_days(selected)
    if not days:
        print("No solutions found.")
        return 1

    results = []
    for path in days:
        print(f"{DIM}running {path.name}...{RESET}", end="\r", flush=True)
        results.append(run_day(path))
    print(" " * 30, end="\r")

    print_report(results, show_answers)
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
