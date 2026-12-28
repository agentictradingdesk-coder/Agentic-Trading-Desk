"""metrics_complete_check: is every item of the build list there for every minute of each coin-day?

One command (L5). Refused input: exit 2, no table. Otherwise one COMPLETE parquet per coin; exit 1 when any row is
PARTIAL, MISSING or EMPTY_NO_REASON (one stdout line each), exit 0 when every row is PRESENT or NOT_IN_STORE.
"""
from __future__ import annotations

import ctypes
import json
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import pyarrow as pa

import mcc_args
import mcc_count
import mcc_read
import mcc_write

TABLE_KIND = "table line"
OK_STATES = ("PRESENT", "NOT_IN_STORE")
CHUNK_DAYS = 8
PROCESS_FROM_FILES = 200  # below this many files, starting worker processes costs more than it saves
SYSTEM_LIB = "/usr/lib/libSystem.B.dylib"
QOS_CLASS = 0x15  # ruling 9: the default class, 4 under its top: priority 27, live jobs run at 31 and up
QOS_OFFSET = -4


def stored_files(coin_dir: Path, day: tuple[int, int]) -> set[Path]:
    """Every parquet file under one asked day folder, one folder listing (a stat per file is slow on the store disk)."""
    dd = coin_dir / f"day={day[0]}"
    return {p for p in dd.iterdir() if p.suffix == ".parquet"} if dd.is_dir() else set()


def chunks_of(days: list[tuple[int, int]], workers: int) -> list[list[tuple[int, int]]]:
    """Runs of days, at most CHUNK_DAYS long and short enough that every worker gets one."""
    size = max(1, min(CHUNK_DAYS, -(-len(days) // workers)))
    return [days[i : i + size] for i in range(0, len(days), size)]


Job = tuple[list[Path], list[tuple[int, int]]]


def layer_paths(coin_dir: Path, layer: str, days: list[tuple[int, int]], stored: set[Path]) -> list[Path]:
    """The stored files of one layer over a run of days; an absent file is left out (its lines are MISSING)."""
    return [p for p in (coin_dir / f"day={d}" / f"{layer}.parquet" for d, _ in days) if p in stored]


def layer_counts(job: Job) -> mcc_count.Counts:
    """Counts of one layer over a run of days, one file in memory at a time (run in a worker process)."""
    paths, days = job
    d0_of = dict(days)
    out: mcc_count.Counts = {}
    for p in paths:
        day = mcc_read.day_of(p)
        for t in mcc_read.read_layer_each([p]):  # empty when the file is unreadable: its lines stay MISSING
            out.update(mcc_count.count_day(t, day, d0_of[day]))
    return out


def batch_priority() -> None:
    """Worker start (ruling 9): put the calling thread just under every live job, with normal disk reads.

    The call holds only for the thread that makes it, so it is the initializer of every pool, process or thread.
    """
    got = ctypes.CDLL(SYSTEM_LIB).pthread_set_qos_class_self_np(QOS_CLASS, QOS_OFFSET)
    if got != 0:
        raise RuntimeError(f"pthread_set_qos_class_self_np returned {got}, not 0")


def threaded(jobs: list[Job], workers: int) -> list[mcc_count.Counts]:
    """Every job's counts by `workers` threads, in job order."""
    with ThreadPoolExecutor(max_workers=workers, initializer=batch_priority) as pool:
        return list(pool.map(layer_counts, jobs))


class Pools:
    """The run's worker process pool, started at most once per run (ruling 7 b) and shut down at its end."""

    def __init__(self, workers: int) -> None:
        """No process is started until a big run needs one."""
        self.workers = max(1, workers)
        self._procs: Executor | None = None

    def procs(self) -> Executor:
        """The run's process pool, every worker under the live jobs; OSError or NotImplementedError where processes
        cannot start (a sandbox without semaphores)."""
        if self._procs is None:
            self._procs = ProcessPoolExecutor(max_workers=self.workers, initializer=batch_priority)
        return self._procs

    def close(self) -> None:
        """Shut the process pool down when one was started."""
        if self._procs is not None:
            self._procs.shutdown()
            self._procs = None


def all_counts(coin_dir: Path, layers: list[str], days: list[tuple[int, int]], workers: int, pools: Pools | None = None) -> dict[str, mcc_count.Counts]:
    """Counts of every layer over all days: day folders listed by threads, then each (layer, run of days) read and counted.

    On a big run (PROCESS_FROM_FILES files or more) the reads and counts run in the run's worker processes (`pools`,
    started once per run; a pool of its own when none is given), so the counting of one never waits for another's
    (threads share one interpreter lock); a small run uses threads, one worker runs here.
    """
    n = max(1, workers)
    if n == 1:
        stored: set[Path] = set().union(*(stored_files(coin_dir, d) for d in days))
    else:
        with ThreadPoolExecutor(max_workers=n, initializer=batch_priority) as lister:
            stored = set().union(*lister.map(lambda d: stored_files(coin_dir, d), days))
    keys = [(layer, chunk) for layer in layers for chunk in chunks_of(days, n)]
    jobs: list[Job] = [(layer_paths(coin_dir, layer, chunk, stored), chunk) for layer, chunk in keys]
    if n == 1:
        parts = [layer_counts(job) for job in jobs]
    elif sum(len(paths) for paths, _ in jobs) < PROCESS_FROM_FILES:
        parts = threaded(jobs, n)
    else:
        own = pools is None
        run_pools = Pools(n) if pools is None else pools
        try:
            parts = list(run_pools.procs().map(layer_counts, jobs))
        except (OSError, NotImplementedError):  # no process semaphores here (a sandbox): threads instead
            parts = threaded(jobs, n)
        finally:
            if own:
                run_pools.close()
    counts: dict[str, mcc_count.Counts] = {layer: {} for layer in layers}
    for (layer, _), part in zip(keys, parts, strict=True):
        counts[layer].update(part)
    return counts


def list_items(lst: pa.Table) -> list[tuple[object, object, object, object]]:
    """(kind, layer, name, window) of every list item, in list order, taken out of the table once."""
    return list(zip(*(lst.column(c).to_pylist() for c in ("kind", "layer", "name", "window")), strict=True))


def day_rows(items: list[tuple[object, object, object, object]], counts: dict[str, mcc_count.Counts], day: int) -> tuple[list[str], list[int]]:
    """State and minutes_present of every list item for one coin-day, in list order."""
    states: list[str] = []
    minutes: list[int] = []
    for kind, layer, name, window in items:
        if kind != TABLE_KIND:
            states.append("NOT_IN_STORE")
            minutes.append(0)
            continue
        present, bad = counts.get(str(layer), {}).get((day, name, window), (0, 0))
        states.append(mcc_count.state_of(present, bad))
        minutes.append(present)
    return states, minutes


def report(coin: str, day: int, ids: list[object], states: list[str], minutes: list[int]) -> bool:
    """Print one line per row not PRESENT or NOT_IN_STORE; True when every row is fine."""
    fine = True
    for lid, state, mins in zip(ids, states, minutes, strict=True):
        if state not in OK_STATES:
            fine = False
            print(json.dumps({"coin": coin, "day": day, "list_id": lid, "state": state, "minutes_present": mins}, default=str))
    return fine


def check_coin(root: Path, coin: str, days: list[tuple[int, int]], lst: pa.Table, out: Path, pools: Pools) -> bool:
    """Check one coin over its days with parallel reads (ruling 3) and write its COMPLETE parquet; True when every row is fine."""
    kinds = lst.column("kind").to_pylist()
    layers = sorted({str(lay) for k, lay in zip(kinds, lst.column("layer").to_pylist(), strict=True) if k == TABLE_KIND})
    ids = lst.column("list_id").to_pylist()
    states: list[str] = []
    minutes: list[int] = []
    fine = True
    counts = all_counts(root / f"coin={coin}", layers, days, pools.workers, pools)
    items = list_items(lst)
    for day, _ in days:
        s, m = day_rows(items, counts, day)
        fine = report(coin, day, ids, s, m) and fine
        states.extend(s)
        minutes.extend(m)
    mcc_write.write_complete(out, coin, [d for d, _ in days], lst.column("list_id"), states, minutes)
    return fine


def main(argv: list[str] | None = None) -> int:
    """Parse, refuse (exit 2 through argparse), check every coin with one set of pools, write, and return 0 or 1."""
    parser = mcc_args.build_parser()
    args = parser.parse_args(argv)
    try:
        root, coins, days = mcc_args.check_inputs(args)
        lst = mcc_read.read_list(args.list_path)
    except mcc_args.Refused as e:
        parser.error(str(e))
    pools = Pools(int(args.workers))
    try:
        fine = [check_coin(root, coin, days, lst, args.out, pools) for coin in coins]
    finally:
        pools.close()
    return 0 if all(fine) else 1


if __name__ == "__main__":
    raise SystemExit(main())
