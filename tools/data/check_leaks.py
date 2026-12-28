#!/usr/bin/env python3
"""Check that a program never uses the future: cut the tables after a moment, or plant other values after it, and nothing it
said about earlier cases may change.

usage: python3 tools/check_leaks.py --out-file <name> -- <the program's command, which reads data/tables>
why: book chapter 38; the real
     lab's prefix check and future plant check (its labcore.lookahead), which existed for days before the code that leaked
     was made to call them.
The program runs in scratch copies of the project: on the tables as they are; and, for every cut, on tables cut there
(every later row removed) and on tables planted after it. The cuts are at two moments in every month: the first case on or
after the 10th and on or after the 20th. The plant moves every price after the cut to the other side of the subject's
price at the cut (so what the next hour says about every case at the cut is turned round), flips every yes/no reading after
it, and moves other numbers at random. Each run must write <name> (columns subject, when, then any others), one row per
case, under the copy's folder. Every row with "when" at or before the cut must be the same in all three runs (a case whose
own definition needs the next step may vanish when the future is cut: it is compared in the planted run). A row that
changes used something it could not have known. Each cut's line says how many earlier rows were compared in the cut run
and in the planted run. A cut with no earlier row to compare proves nothing and FAILs, and so do tables with no case to cut
at. Prints PASS/FAIL per cut; exit 1 on any FAIL.
Tests a program that writes per-case rows; a program that writes only totals cannot be checked this way.
2026-12-03 (review of book Part 5, L-5.1): before this date the plant moved prices by a random factor from 0.5 to 1.5, which
can leave a case's direction unchanged, and there was one cut a month after the first: a program writing each case's own
outcome was caught at only some cuts.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import csv
import glob
import os
import random
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))


def copy_with(tables_fn, tmp, name):
    """A scratch copy of the project whose data/tables is tables_fn(dst folder)."""
    proj = os.path.join(tmp, name)
    import team; team.copy_project(LAB, proj, (".git", "__pycache__", ".keys", ".trash", "records"))
    os.remove(os.path.join(proj, "data"))
    os.makedirs(os.path.join(proj, "data", "tables"))
    tables_fn(os.path.join(proj, "data", "tables"))
    return proj


def run_in(proj, cmd, out_name):
    r = subprocess.run(cmd, cwd=proj, capture_output=True, text=True, timeout=1800)
    p = os.path.join(proj, out_name)
    if r.returncode != 0 or not os.path.isfile(p):
        sys.exit(f"REFUSED: the program did not run (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-200:]}")
    with open(p, newline="") as fh:
        rows = list(csv.DictReader(fh))
    if rows and not {"subject", "when"} <= set(rows[0]):
        sys.exit(f"REFUSED: {out_name} needs the columns subject and when")
    return {(r["subject"], r["when"]): r for r in rows}


def cut_moments(cases, months):
    """The cuts: in every month, the first case on or after the 10th and on or after the 20th (a cut right at a case, so that
    a program reading even one step past its case is caught: a case's own outcome is never needed to say what is known at its
    time)."""
    cuts = []
    for m in months:
        for day in ("10", "20"):
            later = [c["when"] for c in cases if c["month"] == m and c["when"][8:10] >= day]
            if later and min(later) not in cuts:
                cuts.append(min(later))
    return sorted(cuts)


NAME_COLS = ("coin", "shop", "subject")


def reflect(v, ref):
    """A price on the other side of the price at the cut (in proportion, so it stays positive); at the cut's price, above it."""
    return ref * ref / v if v > 0 and v != ref else ref * 1.05


def main():
    a = sys.argv[1:]
    if "--" not in a or "--out-file" not in a:
        sys.exit(__doc__)
    out_name = a[a.index("--out-file") + 1]
    cmd = a[a.index("--") + 1:]
    src = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
    files = sorted(glob.glob(os.path.join(src, "*.csv")))
    months = sorted({f[-11:-4] for f in files})
    sys.path.insert(0, os.path.join(LAB, "tools"))
    import measures
    kind = measures.world_kind(LAB)
    cases = measures.forecast_cases([src], kind, {"drop_pct": 2, "usual_weeks": 4})
    cuts = cut_moments(cases, months)
    tables = {}
    for f in files:
        with open(f, newline="") as fh:
            tables[f] = list(csv.reader(fh))
    tmp = tempfile.mkdtemp(prefix="leaks_")

    def one(i, cut):
        def cut_fn(d):
            for f, rows in tables.items():
                with open(os.path.join(d, os.path.basename(f)), "w", newline="") as fo:
                    w = csv.writer(fo, lineterminator="\n")
                    w.writerow(rows[0])
                    w.writerows(r for r in rows[1:] if r[0] <= cut)

        def plant_fn(d):
            rng = random.Random(i)
            ref = {}                  # every subject's last price at or before the cut
            for rows in tables.values():
                head = rows[0]
                if "price" not in head:
                    continue
                ni = next((head.index(h) for h in NAME_COLS if h in head), None)
                for r in rows[1:]:
                    key = r[ni] if ni is not None else ""
                    if r[0] <= cut and (key not in ref or r[0] >= ref[key][0]):
                        ref[key] = (r[0], float(r[head.index("price")]))
            for f, rows in tables.items():
                head = rows[0]
                ni = next((head.index(h) for h in NAME_COLS if h in head), None)
                with open(os.path.join(d, os.path.basename(f)), "w", newline="") as fo:
                    w = csv.writer(fo, lineterminator="\n")
                    w.writerow(head)
                    for r in rows[1:]:
                        if r[0] > cut:
                            key = r[ni] if ni is not None else ""
                            r = [(str(round(reflect(float(v), ref[key][1]), 6)) if h in ("price", "low") and key in ref else
                                  str(round(float(v) * rng.uniform(0.5, 1.5), 6)) if h in ("price", "low", "sold") else
                                  ("no" if v == "yes" else "yes" if v == "no" else v)) for h, v in zip(head, r)]
                        w.writerow(r)
        return run_in(copy_with(cut_fn, tmp, f"cut{i}"), cmd, out_name), run_in(copy_with(plant_fn, tmp, f"plant{i}"), cmd, out_name)

    changed = empty = 0
    try:
        full = run_in(copy_with(lambda d: [shutil.copy(f, d) for f in files], tmp, "full"), cmd, out_name)
        with ThreadPoolExecutor(max_workers=4) as ex:      # every run in its own copy: the cuts are independent
            got = list(ex.map(lambda x: one(*x), enumerate(cuts)))
        for cut, (got_cut, got_plant) in zip(cuts, got):
            before = [k for k in full if k[1] <= cut]
            in_cut = [k for k in before if k in got_cut]
            bad = [k for k in before if (k in got_cut and got_cut[k] != full[k]) or got_plant.get(k) != full[k]]
            ok = not bad and bool(before)
            changed += bool(bad)
            empty += not before
            print(("PASS  " if ok else "FAIL  ") + f"cut at {cut}: {len(before)} earlier rows; compared {len(in_cut)} in the cut run, "
                  f"{len(before)} in the planted run" +
                  (f"; {len(bad)} changed when the future was cut or planted, for example {bad[0]}" if bad else "") +
                  ("; no earlier row to compare: this cut proves nothing" if not before else ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not cuts:
        print("FAIL  no cut: the tables hold no case to cut at, so nothing was checked")
    if not cuts or changed or empty:
        print("; ".join(x for x in (f"{changed} cut(s) show the program used the future" if changed else "",
                                    f"{empty} cut(s) had no earlier row to compare" if empty else "",
                                    "no cut: nothing was checked" if not cuts else "") if x))
        sys.exit(1)
    print(f"no row used the future at any of the {len(cuts)} cuts")

if __name__ == "__main__":
    main()
