"""data_layouts V0.1 (Builder 4, 12 Dec 2026): which parts hold the readings of every store and run of days, which reader
reads them, whether those days are open, and the proof that a layout change kept the same reading codes. Names only.

    data_layouts.py build --index-dir INDEX_DIR --out OUT [--extra-root NAME=PATH ...] [--proof-days D1,D2 --proof-coin C]
    data_layouts.py layout STORE [DAY] --index-dir INDEX_DIR --out OUT

Inputs: INDEX_DIR/DATA_STORES.tsv (store, root, reader), INDEX_DIR/SETTINGS.json (reader, first_open_day_reader,
last_open_day), the folder names of each store root. Outputs (build): OUT/DATA_LAYOUTS.tsv, DATA_COVERAGE.tsv,
DATA_GAPS.tsv, LAYOUT_CODES_PROOF.tsv and OUT/receipts/run.json. layout prints the store's rows (or the one row holding DAY)
as tsv on stdout; layout_rows(store, day=None, out_dir=..., index_dir=...) returns them for data.py and the data page.
Refusals: --values or any unknown flag, a store not in DATA_STORES.tsv nor an --extra-root, a missing or bad
DATA_STORES.tsv: REFUSED on stderr, exit 2, nothing on stdout. A failed guard child or a day count mismatch: exit 3,
nothing written.
"""
import argparse
import os
import sys

import dl_compute as C
import dl_read as R
import dl_settings as S
import dl_write as W

NOT_IN_INDEX = "NONE (not in the index)"
SRC_CLOSED = "index names, day closed"
SRC_OPEN = "guard codes, day open"


class Parser(argparse.ArgumentParser):
    """argparse that refuses with exit 2 and prints nothing on stdout."""

    def error(self, message: str):  # type: ignore[override]
        sys.stderr.write(f"REFUSED: {message}\n")
        raise SystemExit(2)


def parse(argv: list[str]) -> argparse.Namespace:
    p = Parser(prog="data_layouts.py", add_help=False)
    sub = p.add_subparsers(dest="verb", required=True)
    b = sub.add_parser("build", add_help=False)
    b.add_argument("--index-dir", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--extra-root", action="append", default=[])
    b.add_argument("--proof-days", default="")
    b.add_argument("--proof-coin", default="")
    lay = sub.add_parser("layout", add_help=False)
    lay.add_argument("store")
    lay.add_argument("day", nargs="?")
    lay.add_argument("--index-dir", required=True)
    lay.add_argument("--out", required=True)
    lay.add_argument("--extra-root", action="append", default=[])
    return p.parse_args(argv)


def _stem(path: str) -> str:
    base = os.path.basename(path)
    return base[:-3] if base.endswith(".py") else base


def _guarded(reader_text: str, stem: str) -> bool:
    """True when a store's reader text names the SETTINGS reader module (its first word is the module or module.x)."""
    word = reader_text.split(" ")[0] if reader_text else ""
    return bool(stem) and (word == stem or word.startswith(stem + "."))


def _proof_days(text: str) -> list[int]:
    days = [t.strip() for t in text.split(",") if t.strip()]
    if not all(len(t) == 8 and t.isdigit() for t in days):
        raise S.Refused(f"--proof-days wants YYYYMMDD,YYYYMMDD, got {text!r}")
    return sorted({int(t) for t in days})


def build(a: argparse.Namespace, clock0: float) -> int:
    """The build verb: list every store, compute rows, write the tables and run.json; returns the exit code."""
    stores = S.load_stores(a.index_dir)
    settings = S.load_settings(a.index_dir)
    extra = S.extra_roots(a.extra_root)
    proof_days = _proof_days(a.proof_days)
    if proof_days and not a.proof_coin:
        raise S.Refused("--proof-days needs --proof-coin")
    reader = str(settings.get("reader", "") or "")
    stem = _stem(reader) if reader else ""
    rule = S.day_rule(settings)
    guarded = [s for s in stores if _guarded(s[2], stem)]
    bounds = R.guard_bounds(reader) if guarded and os.path.isfile(reader) else None
    own_reader = [s for s in guarded if s[2].split(" ")[0] == stem]
    proof_store = (own_reader or guarded)[0][0] if guarded and proof_days else ""
    if proof_days and not proof_store:
        raise S.Refused("--proof-days: no store is read through the SETTINGS reader")
    everything = [(s, root, rdr) for s, root, rdr in stores] + [(n, p, NOT_IN_INDEX) for n, p in extra]
    layouts: list[dict[str, object]] = []
    cover: list[dict[str, object]] = []
    gap_rows: list[dict[str, object]] = []
    folders: dict[str, object] = {}
    in_rows: dict[str, object] = {}
    proof_src: list = []
    for store, root, rdr in everything:
        status, days = R.list_root(root, set(proof_days) if store == proof_store else set())
        if rdr == NOT_IN_INDEX:
            gap_rows.append({"store": store, "root": root, "first_day": 0, "last_day": 0, "days": len(days),
                             "note": "root not in DATA_STORES.tsv" + (f", {status}" if status else "")})
        if status:
            if rdr != NOT_IN_INDEX:
                gap_rows.append({"store": store, "root": root, "first_day": 0, "last_day": 0, "days": 0, "note": status})
            folders[store] = in_rows[store] = "unknown"
            continue
        own = _guarded(rdr, stem) and bounds is not None
        srule = bounds if own else rule
        note = f"own guard FIRST-LAST {bounds[0]}-{bounds[1]}" if own and bounds else ""
        for first, last, n in C.gaps([d.day for d in days]):
            gap_rows.append({"store": store, "root": root, "first_day": first, "last_day": last, "days": n,
                             "note": "no day folder"})
        for run in C.runs(days):
            layouts.append(C.layout_row(store, run, rdr, srule, note))
            cover.extend(C.coverage(store, run))
        folders[store] = len(days)
        in_rows[store] = sum(int(str(r["days"])) for r in layouts if r["store"] == store)
        if store == proof_store:
            proof_src = [root, days]
    for store in folders:
        if folders[store] != in_rows[store]:
            sys.stderr.write(f"days in DATA_LAYOUTS {in_rows[store]} differ from day folders {folders[store]}: {store}\n")
            return 3
    proof = _proof(proof_days, proof_src, a.proof_coin, reader, bounds or rule)
    layouts.sort(key=lambda r: (str(r["store"]), int(str(r["first_day"]))))
    cover.sort(key=lambda r: (str(r["store"]), str(r["coin"]), int(str(r["first_day"]))))
    gap_rows.sort(key=lambda r: (str(r["store"]), int(str(r["first_day"]))))
    t1 = W.write_all(a.out, {"DATA_LAYOUTS.parquet": (W.LAYOUTS, layouts),
                             "DATA_COVERAGE.parquet": (W.COVERAGE, cover), "DATA_GAPS.parquet": (W.GAPS, gap_rows),
                             "LAYOUT_CODES_PROOF.parquet": (W.PROOF, proof)})
    W.write_receipt(os.path.join(a.out, "receipts", "run.parquet"), {
        "utc": W.utc_text(t1), "index_dir": a.index_dir, "stores": [s for s, _, _ in everything],
        "day_folders": folders, "days_in_layouts": in_rows, "proof_days": proof_days, "reader_path": reader,
        "guard_first": bounds[0] if bounds else None, "guard_last": bounds[1] if bounds else None,
        "seconds": round(os.times().elapsed - clock0, 3), "exit": 0})
    return 0


def _proof(proof_days: list[int], src: list, coin: str, reader: str,
           rule: tuple[int, int] | None) -> list[dict[str, object]]:
    """LAYOUT_CODES_PROOF rows: closed days from index names, the open day from the guard's codes(day)."""
    if not proof_days:
        return []
    root, days = src
    by_day = {d.day: d for d in days}
    missing = [d for d in proof_days if d not in by_day]
    if missing:
        raise S.Refused(f"--proof-days: no day folder for {missing} in {root}")
    rows = [coin, "MARKET"] if coin != "MARKET" else ["MARKET"]
    found: dict[int, tuple[str, str, dict[str, list[str]]]] = {}
    for d in proof_days:
        day = by_day[d]
        lid = C.layout_id(day.parts)
        if rule is not None and rule[0] <= d <= rule[1]:
            found[d] = (lid, SRC_OPEN, R.guard_codes(reader, d, rows))
        else:
            found[d] = (lid, SRC_CLOSED, R.index_codes(os.path.join(root, f"day={d}"), day, rows))
    return C.proof_rows(found)


def layout_rows(store: str, day: int | None = None, *, out_dir: str, index_dir: str = "",
                extra: tuple[str, ...] = ()) -> list[dict[str, str]]:
    """The DATA_LAYOUTS.parquet rows of store (or the one row holding day). Refused: a store not in DATA_STORES.tsv, not
    an extra root and not in the table; a missing table."""
    known = {s for s, _, _ in S.load_stores(index_dir)} if index_dir else set()
    known |= {n for n, _ in S.extra_roots(list(extra))}
    path = os.path.join(out_dir, "DATA_LAYOUTS.parquet")
    if not os.path.isfile(path):
        raise S.Refused(f"no DATA_LAYOUTS.parquet in {out_dir}: run build first")
    rows = [r for r in W.read_rows(path, W.LAYOUTS) if r["store"] == store]
    if store not in known and not rows:
        raise S.Refused(f"store {store!r} is not in DATA_STORES.tsv nor an --extra-root")
    if day is not None:
        rows = [r for r in rows if int(r["first_day"]) <= day <= int(r["last_day"])]
    return rows


def main(argv: list[str]) -> int:
    clock0 = os.times().elapsed
    a = parse(argv)
    try:
        if a.verb == "build":
            return build(a, clock0)
        if a.day is not None and not (len(a.day) == 8 and a.day.isdigit()):
            raise S.Refused(f"DAY wants YYYYMMDD, got {a.day!r}")
        rows = layout_rows(a.store, int(a.day) if a.day else None, out_dir=a.out, index_dir=a.index_dir,
                           extra=tuple(a.extra_root))
    except S.Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        return 2
    except R.GuardFailed as exc:
        sys.stderr.write(f"STOPPED: {exc}\n")
        return 3
    if a.day is not None and not rows:
        sys.stderr.write(f"no row of {a.store} holds day {a.day}\n")
    sys.stdout.write("\t".join(W.LAYOUTS) + "\n")
    for r in rows:
        sys.stdout.write("\t".join(r.get(c, "") for c in W.LAYOUTS) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
