"""yday_high_fix V0.1: the fixed register C11 levels (yesterday's and today's high and low) per coin and minute.

Yesterday is the full previous UTC day (d0 - 86400, d0], last minute included; today is (d0, t]. Highs and lows come from the
guard's 3-second prices, the close from MID_<COIN> at t, and C11.S06/S07/S01/S02 = (level - close) / close * 100.
Reads only through guard_v9g; writes only OUT/<COIN>.parquet and OUT/<COIN>_receipt.parquet, never the REG files.
Exit codes: 0 done, 2 refused before any output, 3 a failed step.
"""

import argparse
import calendar
import importlib.util
import json
import os
import sys
import time
from types import ModuleType

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))  # src/settings.json holds the guard folder (lab owner rulings 5 and 6)
DAY = 86400
OUT_COLS = ["t", "coin", "close", "yday_high", "yday_low", "today_high", "today_low",
            "C11.S06", "C11.S07", "C11.S01", "C11.S02", "why"]
WHY_PREV = "previous day not allowed"
WHY_MID = "no mid at t"
WHY_TODAY = "no price today yet"
CAUSE = ("old C11 from the register producer (register_store_v0_2.py C11 block): yesterday's levels from minute bins of a day "
         "that leaves out its last minute; fixed here from the guard's 3-second prices over (d0-86400, d0]")


class Refused(Exception):
    """a refusal before any output (exit 2)"""


def load_guard() -> ModuleType:
    """the day guard guard_v9g: the one already loaded, else loaded once from its file (its hook guards this process)"""
    if "guard_v9g" in sys.modules:
        return sys.modules["guard_v9g"]
    with open(os.path.join(HERE, "settings.json")) as fh:
        folder = json.load(fh).get("guard", "")
    path = os.path.join(folder, "guard_v9g.py")
    spec = importlib.util.spec_from_file_location("guard_v9g", path)
    if not folder or spec is None or spec.loader is None:
        raise ImportError(f"the guard cannot be loaded from {path} (src/settings.json key guard, lab owner ruling 5)")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guard_v9g"] = mod
    spec.loader.exec_module(mod)
    return mod


def d0_of(day: str) -> int:
    """unix second of 00:00 UTC opening the day YYYY-MM-DD"""
    return calendar.timegm(time.strptime(day, "%Y-%m-%d"))


def day_text(sec: int) -> str:
    """YYYY-MM-DD of the day opened by the unix second sec"""
    return time.strftime("%Y-%m-%d", time.gmtime(sec))


def parse_args(argv: list[str]) -> argparse.Namespace:
    """--coin, --days (optional comma list), --out"""
    ap = argparse.ArgumentParser(prog="yday_high_fix")
    ap.add_argument("--coin", required=True)
    ap.add_argument("--days", default="")
    ap.add_argument("--out", required=True)
    return ap.parse_args(argv)


def pick_days(g: ModuleType, coin: str, days_arg: str) -> list[str]:
    """the days to do: the asked ones (each allowed for the coin) or every allowed day of the coin"""
    if coin not in g.COINS:
        raise Refused(f"coin {coin} is not one of the guard's coins")
    if not days_arg.strip():
        return sorted(str(d) for c, d in g.ALLOWED_CD if c == coin)
    days = []
    for raw in days_arg.split(","):
        d = raw.strip()
        try:
            d0_of(d)
        except ValueError as err:
            raise Refused(f"day {d!r} is not YYYY-MM-DD") from err
        if (coin, d) not in g.ALLOWED_CD:
            raise Refused("a day that is not one of the allowed days for the coin")
        days.append(d)
    return sorted(set(days))


def read_minutes(g: ModuleType, coin: str, day: str) -> np.ndarray:
    """minute ends t of the REG file on the day, sorted (t alone: some coins' REG files hold no C11 column at all)"""
    df = g.open_numbers(f"{g.NUM}/REG_{coin}.parquet", coin, day, ["t"])
    return np.sort(np.asarray(df["t"], dtype=np.int64))


def read_mid(g: ModuleType, coin: str, day: str) -> dict[int, float]:
    """MID_<COIN> mid at each minute end of the day (NaN mids left out)"""
    df = g.open_numbers(f"{g.NUM}/MID_{coin}.parquet", coin, day, ["mid"])
    ts = np.asarray(df["t"], dtype=np.int64).tolist()
    ms = np.asarray(df["mid"], dtype=np.float64).tolist()
    return {int(t): float(m) for t, m in zip(ts, ms, strict=True) if not np.isnan(m)}


def read_prices(g: ModuleType, coin: str, t_from: int, t_to: int) -> tuple[np.ndarray, np.ndarray]:
    """3-second bin ends in (t_from, t_to] and their USD prices"""
    ends, logp = g.prices(coin, t_from, t_to)
    return np.asarray(ends, dtype=np.int64), np.exp(np.asarray(logp, dtype=np.float64))


def day_levels(usd: np.ndarray) -> tuple[float, float]:
    """high and low of a whole day's prices (NaN bins skipped; NaN when none)"""
    ok = usd[~np.isnan(usd)]
    if ok.size == 0:
        return float("nan"), float("nan")
    return float(ok.max()), float(ok.min())


def today_levels(ends: np.ndarray, usd: np.ndarray, ts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """running high and low of the prices ending in (d0, t] for each minute end t"""
    hi = np.fmax.accumulate(usd) if usd.size else usd
    lo = np.fmin.accumulate(usd) if usd.size else usd
    k = np.searchsorted(ends, ts, side="right") - 1
    th = np.full(ts.size, np.nan)
    tl = np.full(ts.size, np.nan)
    has = k >= 0
    th[has] = hi[k[has]]
    tl[has] = lo[k[has]]
    return th, tl


def distance(level: np.ndarray, close: np.ndarray) -> np.ndarray:
    """% = (level - close) / close * 100, + = level above the close"""
    return (level - close) / close * 100


def one_day(g: ModuleType, coin: str, day: str) -> tuple[dict[str, list], int]:
    """the output columns for one day, and the count of 3-second prices read"""
    d0 = d0_of(day)
    ts = read_minutes(g, coin, day)
    mid = read_mid(g, coin, day)
    n_read = 0
    if (coin, day_text(d0 - DAY)) in g.ALLOWED_CD:
        _, yusd = read_prices(g, coin, d0 - DAY, d0)
        n_read += yusd.size
        yh, yl = day_levels(yusd)
        prev_ok = True
    else:
        yh = yl = float("nan")
        prev_ok = False
    ends, usd = read_prices(g, coin, d0, d0 + DAY)
    n_read += usd.size
    th, tl = today_levels(ends, usd, ts)
    close = np.array([mid.get(int(t), np.nan) for t in ts.tolist()], dtype=np.float64)
    yha = np.full(ts.size, yh)
    yla = np.full(ts.size, yl)
    cols: dict[str, list] = {
        "t": ts.tolist(), "coin": [coin] * ts.size, "close": close.tolist(),
        "yday_high": yha.tolist(), "yday_low": yla.tolist(), "today_high": th.tolist(), "today_low": tl.tolist(),
        "C11.S06": distance(yha, close).tolist(), "C11.S07": distance(yla, close).tolist(),
        "C11.S01": distance(th, close).tolist(), "C11.S02": distance(tl, close).tolist(),
    }
    cols["why"] = [why_of(prev_ok, bool(np.isnan(c)), bool(np.isnan(h))) for c, h in zip(close, th, strict=True)]
    return cols, n_read


def why_of(prev_ok: bool, no_mid: bool, no_today: bool) -> str:
    """the reason a value is NaN, empty when every value is known"""
    parts = []
    if no_mid:
        parts.append(WHY_MID)
    if not prev_ok:
        parts.append(WHY_PREV)
    if no_today:
        parts.append(WHY_TODAY)
    return "; ".join(parts)


def build(g: ModuleType, coin: str, days: list[str]) -> tuple[pa.Table, int]:
    """all days into one table sorted by t, and the count of prices read"""
    acc: dict[str, list] = {c: [] for c in OUT_COLS}
    n_read = 0
    for day in days:
        cols, n = one_day(g, coin, day)
        n_read += n
        for c in OUT_COLS:
            acc[c].extend(cols[c])
    order = np.argsort(np.asarray(acc["t"], dtype=np.int64), kind="stable").tolist()
    types = {"t": pa.int64(), "coin": pa.string(), "why": pa.string()}
    arrays = [pa.array([acc[c][i] for i in order], types.get(c, pa.float64())) for c in OUT_COLS]
    return pa.Table.from_arrays(arrays, names=OUT_COLS), n_read


def write_out(tbl: pa.Table, out: str, coin: str) -> str:
    """write OUT/<COIN>.parquet (through a temporary name, then renamed)"""
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"{coin}.parquet")
    tmp = path + ".part"
    pq.write_table(tbl, tmp)
    os.replace(tmp, path)
    return path


def write_receipt(out: str, coin: str, days: list[str], tbl: pa.Table, n_read: int, path: str, secs: float) -> None:
    """one receipt row beside the output"""
    whys = [w for w in tbl.column("why").to_pylist() if w]
    reasons = sorted(set(whys))
    row = {
        "coin": [coin], "days_in": [len(days)], "days_out": [len({(int(t) - 1) // DAY for t in tbl.column("t").to_pylist()})],
        "rows": [tbl.num_rows], "nan_rows": [len(whys)], "nan_reasons": [", ".join(reasons)],
        "prices_read": [n_read], "cause": [CAUSE], "out_path": [path], "secs": [round(secs, 3)],
    }
    rpath = os.path.join(out, f"{coin}_receipt.parquet")
    pq.write_table(pa.table(row), rpath + ".part")
    os.replace(rpath + ".part", rpath)


def main(argv: list[str] | None = None) -> int:
    """the one command: refuse (2) before any output, else build, write and return 0 (3 on a failed step)"""
    start = time.perf_counter()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        g = load_guard()
    except ImportError as err:
        sys.stderr.write(f"REFUSED: the day guard cannot be loaded: {err}\n")
        return 2
    try:
        days = pick_days(g, args.coin, args.days)
        if not days:
            raise Refused("no allowed day for the coin")
        tbl, n_read = build(g, args.coin, days)
    except (Refused, FileNotFoundError, g.NotAllowedDay, g.Superseded, g.RawAllDays) as err:
        sys.stderr.write(f"REFUSED: {err}\n")
        return 2
    try:
        path = write_out(tbl, args.out, args.coin)
        write_receipt(args.out, args.coin, days, tbl, n_read, path, time.perf_counter() - start)
    except OSError as err:
        sys.stderr.write(f"FAILED at write: {err}\n")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
