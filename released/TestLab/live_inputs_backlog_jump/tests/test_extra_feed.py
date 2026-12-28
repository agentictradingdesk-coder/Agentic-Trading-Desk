"""Extra tests asked by ruling 3 (testlab/rulings/live_inputs_backlog_jump_3.md, tester7 a, b, c), written at T3, 2026-12-12.

The runner text is the one build_runner makes from the released ll_inputs_run_v5.py. Its start and loop part, from
"FIRSTT = [True]" to "warm.stop()", runs whole, feed_skipped and tick_lines included, between stand-ins for everything
defined above it, on a clock moved by hand. So this shows which minutes are ticked, fed and written, never their values."""
import ast
import contextlib
import io
import time
import types
from pathlib import Path
from typing import Any

import build_runner
import live_inputs_backlog_jump as J
import numpy as np
import pytest
import test_live_inputs_backlog_jump as T

MIN, NOON, MID12, N = T.MIN, T.NOON, T.MID12, T.N
SEC = 1_000_000
DAY = 1440 * MIN
ROW = ("MARKET", 0, "7.5", 0, False, "")


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> str:
    new = tmp_path_factory.mktemp("built") / "runner_new.py"
    assert build_runner.main([str(T.RUNNER), str(new)]) == 0
    return new.read_text(encoding="utf-8")


def calls_of(text: str) -> list[str]:
    return [ast.unparse(n.func) for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)]


def test_x_feed_tick_lines_are_in_the_new_runner_once(built):
    """Ruling 3 a: one copy of the tick lines, as in the released file."""
    new, old = calls_of(built), calls_of(T.RUNNER.read_text(encoding="utf-8"))
    for name in ("E3._run", "c1_tick", "d3_tick", "e1_tick", "ctx_put"):
        assert (name, new.count(name), old.count(name)) == (name, 1, 1)


def run_loop(text: str, root: Path, start: int, end: int, published: int, lastu: int | None, hl: int) -> dict[str, Any]:
    """lastu: the minute of the loaded slot (None after a COLD start); hl: the newest minute the start itself read."""
    clock = [start]
    seen: dict[str, Any] = {"ticks": [], "trims": [], "files": [], "steps": [], "c4": [], "said": [], "gaps": []}

    def nothing(*_: Any, **__: Any) -> list[Any]:
        return []

    def zero(*_: Any, **__: Any) -> int:
        return 0

    def e3_run(day: str, minutes: list[int], *_: Any) -> tuple[None, list[Any]]:
        seen["ticks"].append((minutes[0], day, ns["LASTU"][0]))
        clock[0] += SEC // 2
        return None, []

    def day_step(u: int) -> None:
        while u >= ns["d0"] + DAY:
            ns["d0"] += DAY
            ns["D"] = T.day_of(ns["d0"])

    def feed() -> int:
        clock[0] += SEC // 10
        return 1

    def wait_a_little(*_: Any) -> None:
        clock[0] += SEC // 5

    @contextlib.contextmanager
    def fh(u: int, kind: str):
        sink = io.StringIO()
        yield sink
        seen["files"].append((u, kind, sink.getvalue()))

    class Tops:
        def __init__(self, *_: Any) -> None:
            pass

        def get(self, moments: list[int]) -> dict[int, int]:
            return {t: t for t in moments}

    def minute_index(k: int) -> list[Any]:
        seen.setdefault("index", []).append(k)
        return []

    book = types.SimpleNamespace(trim=lambda day, u: seen["trims"].append((u, day)))
    ns: dict[str, Any] = dict.fromkeys(("tl_tick", "c1_fine", "c2_lines", "c5_lines", "d3_tick", "e1_tick", "retx_tick",
                                        "c4_lines", "ctx_put"), nothing)
    ns |= dict.fromkeys(("feed_hl", "feed_book", "feed_tl", "feed_depth", "tl_flush", "sizes", "counts", "subprocess_fp",
                         "RSS", "make_state"), zero)
    ns |= {
        "J": types.SimpleNamespace(**(vars(J) | {"newest_published": lambda *_: published})), "JN": N, "MIN": MIN,
        "wait": 2 * SEC, "GW": SEC, "READ_S": 1, "DEPTH_S": 0, "TR": False, "NTK": [0], "now": lambda: clock[0],
        "out": str(root), "end": end / 1e6, "T_START": start / 1e6, "WINFO": {"kind": "WARM"}, "lastf": 0.0, "fed": 0,
        "fedms": [], "seals": {}, "np": np, "os": types.SimpleNamespace(environ={}), "forensics": None,
        "time": types.SimpleNamespace(time=lambda: clock[0] / 1e6, time_ns=lambda: clock[0] * 1000,
                                      perf_counter=lambda: clock[0] / 1e6, strftime=time.strftime, gmtime=time.gmtime),
        "select": types.SimpleNamespace(select=wait_a_little), "nextm": (start // MIN + 1) * MIN,
        "gnext": (start // (5 * SEC) + 1) * 5 * SEC, "LASTU": [lastu], "FIRST": [True], "hl": [hl],
        "d0": published // DAY * DAY, "D": T.day_of(published), "live": {"A": book}, "hll": {}, "books": {"A": book},
        "ro": (0, 0, [("A", 1)]), "recent": {"A": {}}, "held": types.SimpleNamespace(cur=None),
        "retx": types.SimpleNamespace(coins=["A"], val=np.full((1, 5760 + 1440), np.nan)), "s25_at": lambda _, t: t / MIN,
        "warm": types.SimpleNamespace(step=lambda *_: seen["steps"].append(ns["LASTU"][0])),
        "dslots": types.SimpleNamespace(reap=zero), "feed": feed, "day_step": day_step, "fh": fh,
        "c4_to": lambda t, _: seen["c4"].append(t), "gap_record": seen["gaps"].append, "book_tick": lambda _: ([], None),
        "c1_tick": lambda _: ([], None), "C1": types.SimpleNamespace(Tops=Tops),
        "E3": types.SimpleNamespace(_run=e3_run, WIN=()), "ctx": types.SimpleNamespace(ms=0, step=minute_index),
        "E2": types.SimpleNamespace(_run=lambda *_: ([],), market_row=lambda *_: (ROW,)),
        "print": lambda *a, **_: seen["said"].append(" ".join(map(str, a)))}
    part = text[text.index("FIRSTT = [True]"):text.index("warm.stop(); dslots.reap(")]
    exec(compile(part, "RUNNER", "exec"), ns)  # noqa: S102
    seen["ns"] = ns
    return seen


def written(seen: dict[str, Any], kind: str) -> list[int]:
    """The whole minutes written to one kind of file; the 5 s moments (C1_fine) are looked at on their own."""
    if kind == "export":
        return [u for u, k, text in seen["files"] if k == kind and text]
    return [u for u, k, text in seen["files"] if k == kind and "\tC1_fine\t" not in text]


def fine(seen: dict[str, Any]) -> list[int]:
    return [u for u, k, text in seen["files"] if k == "TICKS" and "\tC1_fine\t" in text]


def marked(root: Path) -> list[str]:
    rows = [r for p in sorted(root.glob("day=*/SKIPPED_*.parquet")) for r in T.pq.ParquetFile(p).read().to_pylist()]
    return [r["minute"] for r in rows]


@pytest.mark.parametrize("before", [False, True], ids=["marked_now", "marked_by_an_earlier_run"])
@pytest.mark.parametrize(("last", "late_s"), [(NOON, 5), (MID12 - 2 * MIN, 5), (MID12 - 3 * MIN, 5), (MID12 - 2 * MIN, -20)],
                         ids=["noon", "midnight", "midnight_one_more", "before_the_minute_ends"])
def test_x_feed_three_skipped_minutes_are_ticked_in_order_and_only_the_last_is_written(tmp_path, built, last, late_s, before):
    """Ruling 3 b and c: the slot holds `last`, the three minutes after it are skipped, the fourth is published."""
    skipped, u = [last + k * MIN for k in (1, 2, 3)], last + 4 * MIN
    if late_s < 0 and not before:  # the fourth has not ended yet, so the rule picks the third
        skipped, u = skipped[:2], last + 3 * MIN
    if before:
        J.write_skipped(str(tmp_path), skipped, u, "behind at start")
    seen = run_loop(built, tmp_path, last + 4 * MIN + late_s * SEC, u + 100 * SEC, last, last, last)
    ns, all_ = seen["ns"], [*skipped, u, u + MIN]
    assert [t for t, _, _ in seen["ticks"]] == all_                                   # in order, each once
    assert [d for _, d, _ in seen["ticks"]] == [T.day_of(t) for t in all_]            # each in its own day
    assert seen["index"] == [t % DAY // MIN for t in all_]
    assert [held for _, _, held in seen["ticks"]] == [last, *all_[:-1]]               # LASTU moves with each
    assert [s for k, s in enumerate(seen["steps"]) if not k or s != seen["steps"][k - 1]] == [last, *all_]
    assert {(t, d) for t, d in seen["trims"]} == {(t, T.day_of(t)) for t in all_} and len(seen["trims"]) == 2 * len(all_)
    assert written(seen, "export") == written(seen, "TICKS") == [u, u + MIN]          # only the published ones
    assert fine(seen) and min(fine(seen)) > u                                         # no 5 s line of a skipped minute
    assert marked(tmp_path) == [T.name(t) for t in skipped]
    assert sum(s.startswith("JUMP main: ") for s in seen["said"]) == (0 if before else 1)
    assert seen["c4"] == [last] and seen["gaps"] == [u]
    assert set(range(u - 40 * SEC, u, 5 * SEC)) <= set(ns["recent"]["A"])


@pytest.mark.parametrize(("old", "new"), [
    ("day_step(t_); tick_lines(t_); LASTU[0] = t_;", "day_step(t_); tick_lines(t_);"),   # LASTU does not move
    ("for t_ in range(lo, hi, MIN):", "for t_ in range(hi - MIN, lo - MIN, -MIN):"),     # newest first
    ("if lo_ < new_ <= u:", "if False:"),                                                # no split at midnight
    ("    if first_ or lo_ < u:\n", "    if first_ or gone_:\n"),                        # minutes marked before are not fed
])
def test_x_feed_a_fault_planted_in_the_runner_is_seen(tmp_path, built, old, new):
    """The checks above can fail: each fault changes what is ticked, in which day or on which state."""
    last, u = MID12 - 2 * MIN, MID12 + 2 * MIN
    J.write_skipped(str(tmp_path), [u - k * MIN for k in (3, 2, 1)], u, "behind at start")
    assert built.count(old) == 1

    def facts(text: str) -> tuple[Any, ...]:
        seen = run_loop(text, tmp_path, u + 5 * SEC, u + 100 * SEC, last, last, last)
        return seen["ticks"], seen["c4"], sorted(seen["ns"]["recent"]["A"])
    assert facts(built) != facts(built.replace(old, new))


def test_x_feed_after_a_cold_start_only_the_minutes_it_did_not_read(tmp_path, built):
    """Ruling 3 point 2: after a COLD start the minutes up to the newest one it read are marked but not fed."""
    u = NOON + 4 * MIN
    seen = run_loop(built, tmp_path, u + 5 * SEC, u + 30 * SEC, NOON, None, NOON + 2 * MIN)
    assert [t for t, _, _ in seen["ticks"]] == [NOON + 3 * MIN, u]
    assert written(seen, "export") == written(seen, "TICKS") == [u]
    assert marked(tmp_path) == [T.name(NOON + k * MIN) for k in (1, 2, 3)]
    assert seen["c4"] == [NOON + 2 * MIN]
    minutes = seen["ns"]["retx"].val[0, 5760:]  # RETX's open minutes before the first one fed, and no later one
    assert list(minutes[:723]) == [MID12 // MIN + k for k in range(723)] and np.isnan(minutes[723:]).all()


def test_x_feed_a_start_with_nothing_missed_feeds_nothing(tmp_path, built):
    seen = run_loop(built, tmp_path, NOON + MIN + 5 * SEC, NOON + MIN + 30 * SEC, NOON, NOON, NOON)
    assert [t for t, _, _ in seen["ticks"]] == written(seen, "export") == written(seen, "TICKS") == [NOON + MIN]
    assert marked(tmp_path) == [] and seen["gaps"] == [NOON + MIN]
