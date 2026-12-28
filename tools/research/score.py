#!/usr/bin/env python3
"""Score a forecast with the owner's count, always beside the floor: the simple rule it has to beat.

usage: python3 tools/score.py work/<study> <forecasts.csv> [--out <results/run_NNN.csv>] [--tables <folder> ...]
                              [--months YYYY-MM,YYYY-MM,...]
why: book chapter 35
The score is fixed before any forecast is made (a proper scoring rule, the way weather forecasts have been scored since
1950), and every score is shown against a floor, a forecast anyone could make without a model:
  market  the forecast is a chance, from 0 to 1, that a sharp drop comes back (tools/measures.py). The score is the Brier
          score: the average of (chance - outcome) squared, lower is better. The floor gives every drop of a month the share
          of drops that came back in all the months before it (0.5 when there are none).
  shop    the forecast is the croissants a shop will sell on a day. The score is what a wrong guess costs: short_cost for
          every croissant short and over_cost for every croissant left over (settings in the study's QUESTION.md), on
          average per shop-day. The floor is the usual: the same weekday over the usual_weeks weeks before.
Skill = 1 - score / floor score, in percent: 0 is the floor, above 0 beats it, below 0 is worse than doing nothing clever.
When the floor's score is 0 (it was perfect), skill is undefined: it is recorded as nan, and nan never clears a bar.
The forecasts file has the columns subject, when, forecast: one row for every case in the months it covers (the subject
and the hour, or the shop and the date, as tools/measures.py lists them), and no other rows. A case without a forecast,
a forecast for something that is not a case, or a chance outside 0 to 1 is refused: a score over the cases a forecast
chose to answer is not a score.
The months scored are the months the forecasts cover; every month of the tables from the first to the last of them must be
there, so a file that leaves out a whole month inside its span is refused (a month left out is never scored as if it did
not exist). --months names the months to score and refuses one that has no forecast. The months scored are printed.
The tables are data/tables unless --tables names others (oldest first); the floor may use every month before the one
scored. --out writes the lines in the team's results shape (tools/check_results.py): skill_pct, score and floor_score for
every month and for ALL, subject ALL.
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
import math
import os
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import check_question  # noqa: E402
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)


def refuse(why):
    sys.exit("REFUSED: " + why)


def settings_of(study_dir):
    return {n: v for n, v, _ in check_question.read_settings(os.path.join(study_dir, "QUESTION.md"))}


def read_forecasts(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or set(rows[0]) != {"subject", "when", "forecast"}:
        refuse(f"{path} must have exactly the columns subject, when, forecast")
    out = {}
    for r in rows:
        key = (r["subject"], r["when"])
        if key in out:
            refuse(f"{path} gives {key} twice")
        try:
            v = float(r["forecast"])
        except ValueError:
            refuse(f"{path}: the forecast for {key} is not a number")
        if not math.isfinite(v):
            refuse(f"{path}: the forecast for {key} is not a finite number")
        out[key] = v
    return out


def floor_forecasts(all_cases, kind):
    """{(subject, when): floor forecast} for every case: the base share of the earlier months' cases whose outcome was
    known before the month began (market), or the usual (shop)."""
    out = {}
    if kind == "shop":
        for c in all_cases:
            out[(c["subject"], c["when"])] = c["usual"]
        return out
    base = {}
    for m in sorted({c["month"] for c in all_cases}):      # only outcomes known before the month began, as the walk
        start = m + "-01T00:00:00"
        seen = [c["outcome"] for c in all_cases if c["month"] < m and c.get("known", "") < start]
        base[m] = sum(seen) / len(seen) if seen else 0.5
    for c in all_cases:
        out[(c["subject"], c["when"])] = base[c["month"]]
    return out


def loss(kind, forecast, outcome, settings):
    if kind == "market":
        return (forecast - outcome) ** 2
    short, over = float(settings["short_cost"]), float(settings["over_cost"])
    return short * max(outcome - forecast, 0.0) + over * max(forecast - outcome, 0.0)


def score(kind, cases_scored, fc, floor, settings):
    """{month or 'ALL': (n, score, floor score, skill %)}."""
    groups = {}
    for c in cases_scored:
        k = (c["subject"], c["when"])
        groups.setdefault(c["month"], []).append((loss(kind, fc[k], c["outcome"], settings), loss(kind, floor[k], c["outcome"], settings)))
    groups["ALL"] = [x for m in sorted(groups) for x in groups[m]]
    out = {}
    for m, xs in groups.items():
        if not xs:
            out[m] = (0, math.nan, math.nan, math.nan)
            continue
        s = sum(a for a, _ in xs) / len(xs)
        f = sum(b for _, b in xs) / len(xs)
        out[m] = (len(xs), s, f, (1 - s / f) * 100 if f > 0 else math.nan)   # undefined against a perfect floor: never passes
    return out


def run(study_dir, forecasts_path, tables=None, months=None):
    kind = measures.world_kind(LAB)
    settings = settings_of(study_dir)
    need = ["drop_pct"] if kind == "market" else ["usual_weeks", "short_cost", "over_cost"]
    missing = [n for n in need if n not in settings]
    if missing:
        refuse("the question has no setting " + ", ".join(missing))
    folders = tables or [os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")]
    fc = read_forecasts(forecasts_path)
    have = sorted({w[:7] for _, w in fc})
    all_cases = measures.forecast_cases(folders, kind, settings)
    if months:          # the months named: each must have its forecasts
        missing = [m for m in months if m not in have]
        if missing:
            refuse(f"--months names {', '.join(missing)}, which {forecasts_path} gives no forecast for")
        months = set(months)
    else:               # the months the forecasts cover: no month of the tables inside their span may be left out
        gap = sorted({c["month"] for c in all_cases if have[0] <= c["month"] <= have[-1]} - set(have))
        if gap:
            refuse(f"the forecasts cover {have[0]} to {have[-1]} but give no forecast for {', '.join(gap)}: a month left "
                   "out is never scored as if it were not there (forecast it, or name the months with --months)")
        months = set(have)
    scored = [c for c in all_cases if c["month"] in months]
    keys = {(c["subject"], c["when"]) for c in scored}
    lacking = keys - set(fc)
    extra = set(fc) - keys
    if lacking:
        refuse(f"{len(lacking)} cases in the months forecast have no forecast, for example {sorted(lacking)[0]}")
    if extra:
        refuse(f"{len(extra)} forecasts are not cases, for example {sorted(extra)[0]}")
    if kind == "market" and any(not 0 <= v <= 1 for v in fc.values()):
        refuse("a chance must be between 0 and 1")
    return score(kind, scored, fc, floor_forecasts(all_cases, kind), settings), kind


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    study_dir, fpath = os.path.realpath(a[0]), a[1]
    out = a[a.index("--out") + 1] if "--out" in a else None
    tables = None
    if "--tables" in a:          # the folders after --tables, up to the next option
        rest = a[a.index("--tables") + 1:]
        tables = rest[:next((i for i, x in enumerate(rest) if x.startswith("--")), len(rest))]
    months = [m.strip() for m in a[a.index("--months") + 1].split(",") if m.strip()] if "--months" in a else None
    res, kind = run(study_dir, fpath, tables, months)
    unit = "ratio" if kind == "market" else "money"
    print(f"{'month':8} {'cases':>6} {'score':>10} {'floor':>10} {'skill %':>8}")
    for m in sorted(k for k in res if k != "ALL") + ["ALL"]:
        n, s, f, sk = res[m]
        print(f"{m:8} {n:6d} {s:10.5f} {f:10.5f} {sk:8.2f}")
    print("months scored: " + ", ".join(sorted(k for k in res if k != "ALL")))
    if out:
        subj = team.load(LAB)["results"]["subject_column"]
        study = os.path.basename(study_dir)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["study", subj, "month", "measure", "value", "unit", "n_events", "source"])
            for m in sorted(k for k in res if k != "ALL") + ["ALL"]:
                n, s, f, sk = res[m]
                w.writerow([study, "ALL", m, "skill_pct", f"{sk:.4f}", "pct", n, fpath])
                w.writerow([study, "ALL", m, "score", f"{s:.6f}", unit, n, fpath])
                w.writerow([study, "ALL", m, "floor_score", f"{f:.6f}", unit, n, fpath])
        print(f"written: {out}")


if __name__ == "__main__":
    main()
