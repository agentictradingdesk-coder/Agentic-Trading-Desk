"""build_fill_step V1.0: one build step for a UTC day D (ARCHITECTURE.md, DESIGN steps 1 and 2 in ASK.md).

run D: cache every coin's trades zip (cache_every_coin_zip check), fill D (feed_fill_before_build fill), check it
(feed_fill_before_build check), and print one end word OK / SHORT / WAIT / LATE / MISSING / FAILED with its exit code.
covers D: is the union of D made from the filled root R/fill_D/feed.

Writes no file: stdout lines only (at most 300 characters each), usage on stderr. Every path is an argument (R7); the two
child tools default to their homes beside this tool. Children run one after another, no shell, pipes closed on return
(L-258).
"""
import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2]
DEFAULT_CACHE = TOOLS / "cache_every_coin_zip" / "src" / "cache_every_coin_zip.py"
DEFAULT_FILL = TOOLS / "feed_fill_before_build" / "src" / "feed_fill_before_build.py"
MAX_LINE = 300
NOW_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
DAY_SECONDS = 86400
LATE_AFTER_SECONDS = 36000   # 10:00:00Z of D+1 (DESIGN Meanings decided, row LATE)
EXIT_OK, EXIT_FAILED, EXIT_USAGE, EXIT_WAIT, EXIT_LATE = 0, 1, 2, 3, 4


def day_start(day: str) -> int:
    """D 00:00:00Z in unix seconds."""
    return int(dt.datetime.strptime(day, "%Y%m%d").replace(tzinfo=dt.timezone.utc).timestamp())


def late_edge(day: str) -> int:
    """D+1 10:00:00Z in unix seconds: D0 + 86400 + 36000 (ARCHITECTURE 5.3)."""
    return day_start(day) + DAY_SECONDS + LATE_AFTER_SECONDS


def cap(line: str) -> str:
    """One line of at most 300 characters."""
    one = line.replace("\r", " ").replace("\n", " ")
    return one[:MAX_LINE]


def say(line: str) -> None:
    print(cap(line))


def last_line(text: str) -> str:
    """The last non-empty stdout line, as printed."""
    lines = [x for x in text.splitlines() if x.strip()]
    return lines[-1] if lines else ""


def run_child(tool: Path, args: list[str]) -> tuple[int, str]:
    """Run one child tool, wait for it, return (exit code, last stdout line). Pipes are closed on return."""
    cmd = [sys.executable, "-B", str(tool)] + args if tool.suffix == ".py" else [str(tool)] + args
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                       text=True, errors="replace", check=False)
    return p.returncode, last_line(p.stdout)


def first_line(path: Path) -> str:
    """The first line of a small text file, '' when it is empty."""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.readline().rstrip("\r\n")


def wait_or_late(head: str, day: str, detail: str, now_ts: int) -> int:
    """DESIGN step 1d: WAIT before D+1 10:00:00Z (exit 3), LATE at or after it (exit 4)."""
    if now_ts < late_edge(day):
        say(f"{head}WAIT FILL_WAITING {day} {detail}".rstrip(" "))
        return EXIT_WAIT
    say(f"{head}LATE DAY_LATE {day} {detail}".rstrip(" "))
    return EXIT_LATE


def end_word(head: str, check: str) -> int:
    """DESIGN step 1c: the check line carried word for word, never recomputed."""
    if check.startswith("B0 fill OK"):
        say(f"{head}OK {check}")
        return EXIT_OK
    if check.startswith("FILL_SHORT"):
        say(f"{head}SHORT {check}")
        return EXIT_OK
    if check.startswith("FILL_MISSING"):
        say(f"{head}MISSING {check}")
        return EXIT_FAILED
    say(f"{head}FAILED check said {check}")
    return EXIT_FAILED


def cmd_run(a: argparse.Namespace, now_ts: int, now_text: str) -> int:
    """DESIGN step 1: cache, fill, check, one end word."""
    day = a.day
    head = f"fill {day}: "
    rc, cache_last = run_child(Path(a.cache_tool), ["check", day, "--settings", a.settings])
    say(f"{head}CACHE {cache_last}")
    if rc == EXIT_WAIT:
        return wait_or_late(head, day, cache_last, now_ts)
    if rc != 0:
        say(f"{head}FAILED cache exit {rc}")
        return EXIT_FAILED
    fill = Path(a.fill_tool)
    rc, _ = run_child(fill, ["fill", day, "--out-root", a.out_root, "--feed", a.feed, "--refill-tool", a.refill_tool,
                             "--settings", a.settings, "--now", now_text])
    if rc == EXIT_WAIT:
        wait_file = Path(a.out_root) / f"fill_{day}" / f"WAIT_{day}.txt"
        detail = first_line(wait_file) if wait_file.is_file() else ""
        return wait_or_late(head, day, detail, now_ts)
    if rc != 0:
        say(f"{head}FAILED fill exit {rc}")
        return EXIT_FAILED
    _, check = run_child(fill, ["check", day, "--out-root", a.out_root, "--now", now_text])
    return end_word(head, check)


def covers_answer(fu: Path, out_root: Path, day: str) -> tuple[str, int]:
    """DESIGN step 2: COVERED only with UNION_D_D.tsv and its from.txt whose first line is R/fill_D/feed."""
    tsv = fu / f"UNION_{day}_{day}.tsv"
    frm = fu / f"UNION_{day}_{day}.from.txt"
    if not tsv.is_file():
        return f"NOT COVERED {day}: no union of {day}", EXIT_WAIT
    if not frm.is_file():
        return f"NOT COVERED {day}: union of {day} made from the recorder alone", EXIT_WAIT
    root = first_line(frm).strip()
    if root == str(out_root / f"fill_{day}" / "feed"):
        return f"COVERED {day}", EXIT_OK
    return f"NOT COVERED {day}: union of {day} made from {root}", EXIT_WAIT


def parse_day(text: str) -> str:
    if len(text) != 8 or not text.isdigit():
        raise argparse.ArgumentTypeError(f"day must be YYYYMMDD, got {text!r}")
    try:
        dt.datetime.strptime(text, "%Y%m%d")
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"day must be YYYYMMDD, got {text!r}") from e
    return text


def parse_now(text: str) -> str:
    try:
        dt.datetime.strptime(text, NOW_FORMAT)
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"--now must be YYYY-MM-DDTHH:MM:SSZ, got {text!r}") from e
    return text


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="build_fill_step", description="cache, fill and check one day; or say if its union covers it")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="cache, fill, check D and print one end word")
    r.add_argument("day", type=parse_day)
    r.add_argument("--out-root", required=True)
    r.add_argument("--feed", required=True)
    r.add_argument("--refill-tool", required=True)
    r.add_argument("--settings", required=True)
    r.add_argument("--now", type=parse_now, default=None)
    r.add_argument("--cache-tool", default=str(DEFAULT_CACHE))
    r.add_argument("--fill-tool", default=str(DEFAULT_FILL))
    c = sub.add_parser("covers", help="is the union of D made from R/fill_D/feed")
    c.add_argument("day", type=parse_day)
    c.add_argument("--fu", required=True)
    c.add_argument("--out-root", required=True)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = parse_args(sys.argv[1:] if argv is None else argv)
    if a.cmd == "covers":
        line, rc = covers_answer(Path(a.fu), Path(a.out_root), a.day)
        say(line)
        return rc
    if a.now is None:
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    else:
        now = dt.datetime.strptime(a.now, NOW_FORMAT).replace(tzinfo=dt.timezone.utc)
    return cmd_run(a, int(now.timestamp()), now.strftime(NOW_FORMAT))


if __name__ == "__main__":
    sys.exit(main())
