#!/usr/bin/env python3
"""The autopsy: what a forecast gets wrong, case by case, then in groups written as rules, then only what is beyond luck.

usage: python3 tools/autopsy.py work/<study> run_NNN [--sims S] [--days D]
why: book chapter 40
The lab this book follows takes a model apart after every scored run, in a fixed order: a note for every case, read
against everything the table holds; then the cases grouped, each group written as a rule a person can read; then only the
groups whose error is beyond luck, with luck counted by day. This program does it for a forecast try of the market
question (market only):
  1. re-walks the try (results/run_NNN.cmd) through the working months and writes one row per case to
     results/run_NNN_cases.csv: subject, when, month, every reading, forecast, outcome, and the error (outcome minus
     forecast: positive when drops came back more often than the model said);
  2. groups the cases by every yes/no reading's yes and no (the question's six and any other yes/no reading the cases
     hold), every pair of readings, every subject, and ALL (the model as a whole), and for each group gives the average
     error in points, the cases, and how many months the error had the same sign;
  3. asks, for each group, whether its error is beyond luck: if the model were right on average in every group, how
     large would the largest group error be, among all the groups looked at? Luck is counted by day: each of S draws
     (default 500) keeps the model's own errors and turns every day's errors all one way or all the other (one random
     sign per day, a wild bootstrap by day), so drops of one day that move together count as one piece of luck, not
     many; the largest error is kept each time, and a group's corrected chance is the share of draws whose largest was
     at least as large. And a group must keep the sign of its error without its D best days (default 5).
Groups with a corrected chance under 0.05 that keep their sign are written as rules, largest first, with what to change
next: a reading (or pair) the model does not use well, or its level as a whole (ALL). With none, the answer is that no
group it looked at was wrong beyond luck on this sample: silence is not proof that the readings are spent.
Writes results/run_NNN_autopsy.md. Agents may run it; the owner's referee does not depend on it.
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
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)


def readings_of(cases):
    """The question's six readings, then every other reading the cases hold whose values are all yes or no, by name."""
    seen = {}
    for c in cases:
        for k, v in c["facts"].items():
            if k not in measures.MARKET_FACTS:
                seen.setdefault(k, set()).add(v)
    return measures.MARKET_FACTS + sorted(k for k, vs in seen.items() if (vs - {""}) and (vs - {""}) <= {"yes", "no"})


def groups_of(cases):
    """{name: [case index]}: every yes/no reading's yes and no, every pair, every subject, and ALL (every case)."""
    facts = readings_of(cases)
    out = {"ALL": list(range(len(cases)))}
    for f in facts:
        for v in ("yes", "no"):
            out[f"{f}={v}"] = [i for i, c in enumerate(cases) if c["facts"].get(f) == v]
    for a, b in itertools.combinations(facts, 2):
        for va, vb in itertools.product(("yes", "no"), repeat=2):
            out[f"{a}={va} & {b}={vb}"] = [i for i, c in enumerate(cases)
                                           if c["facts"].get(a) == va and c["facts"].get(b) == vb]
    for s in sorted({c["subject"] for c in cases}):
        out[f"subject={s}"] = [i for i, c in enumerate(cases) if c["subject"] == s]
    return {k: v for k, v in out.items() if len(v) >= 30}


def examine(cases, fc, sims=500, days=5, seed=1, line=0.05):
    """cases: measures.forecast_cases rows (with outcome); fc: {(subject, when): forecast}. Returns (rows, every group)."""
    cs = [c for c in cases if (c["subject"], c["when"]) in fc]
    f = [fc[(c["subject"], c["when"])] for c in cs]
    y = [c["outcome"] for c in cs]
    err = [yy - ff for yy, ff in zip(y, f)]
    groups = groups_of(cs)

    def z(e_list, idx):
        se = sum(f[i] * (1 - f[i]) for i in idx) ** 0.5
        return abs(sum(e_list[i] for i in idx)) / se if se > 0 else 0.0
    obs = {g: z(err, idx) for g, idx in groups.items()}
    rng = random.Random(seed)
    day = [c["when"][:10] for c in cs]
    days_all = sorted(set(day))
    largest = []
    for _ in range(sims):        # luck by day: the model's own errors, each day's all one way or all the other
        sign = {d: (1.0 if rng.random() < 0.5 else -1.0) for d in days_all}
        e2 = [sign[day[i]] * err[i] for i in range(len(err))]
        largest.append(max(z(e2, idx) for idx in groups.values()))
    out = []
    for g, idx in groups.items():
        mean = 100 * sum(err[i] for i in idx) / len(idx)
        by_day = {}
        for i in idx:
            by_day[cs[i]["when"][:10]] = by_day.get(cs[i]["when"][:10], 0.0) + err[i]
        sign = 1 if mean > 0 else -1
        best = sorted(by_day, key=lambda d: -sign * by_day[d])[:days]
        rest = [i for i in idx if cs[i]["when"][:10] not in best]
        without = 100 * sum(err[i] for i in rest) / len(rest) if rest else 0.0
        months = {}
        for i in idx:
            months.setdefault(cs[i]["month"], []).append(err[i])
        same = sum(1 for v in months.values() if (sum(v) > 0) == (mean > 0))
        corrected = (1 + sum(1 for m in largest if m >= obs[g])) / (1 + sims)
        out.append({"group": g, "n": len(idx), "error_pts": mean, "z": obs[g], "corrected": corrected,
                    "without_best_days": without, "months_same_sign": same, "months": len(months),
                    "beyond_luck": corrected < line and without * sign > 0})
    out.sort(key=lambda r: (-r["beyond_luck"], r["corrected"], -r["z"]))
    names = readings_of(cs)
    rows = [{"subject": c["subject"], "when": c["when"], "month": c["month"], **{k: c["facts"].get(k, "") for k in names},
             "forecast": f"{ff:.6f}", "outcome": f"{yy:.0f}", "error": f"{yy - ff:.6f}"} for c, ff, yy in zip(cs, f, y)]
    return rows, out


def write_report(path, study, run_id, groups, n_cases, sims):
    beyond = [g for g in groups if g["beyond_luck"]]
    lines = [f"# Autopsy of {run_id} ({study})", "",
             f"{n_cases} cases of the working months, each forecast by the model trained on the months before it. "
             f"{len(groups)} groups looked at; the luck line from {sims} draws by day of the model's own errors (one sign per day).", ""]
    if beyond:
        lines += ["## Rules: where the model is wrong beyond luck", ""]
        for g in beyond:
            word = "more" if g["error_pts"] > 0 else "less"
            lines.append(f"- When {g['group']}: drops came back {abs(g['error_pts']):.1f} points {word} often than the model said "
                         f"({g['n']} cases; {g['months_same_sign']} of {g['months']} months the same way; corrected chance "
                         f"{g['corrected']:.3f}; {g['without_best_days']:+.1f} points without its five best days).")
        top = beyond[0]["group"]
        lines += ["", "## What to change next", ""]
        if top == "ALL":
            lines.append("The model is wrong as a whole: its forecasts are off on average, the largest error beyond luck. Fix "
                         "its level first (for example, its base share from the training months), then run the autopsy again.")
        else:
            lines.append(f"Give the model {top.replace(' & ', ' together with ')}: it is the largest error beyond luck. Then run "
                         "the autopsy again: groups that share a reading with it often vanish once it is fixed.")
    else:
        lines += ["## Rules: where the model is wrong beyond luck", "", "None: no group it looked at was wrong beyond luck, on "
                  "this sample, once every group looked at is counted and luck is counted by day. Silence is not proof that "
                  "the readings are spent: a real error can stay under the luck line, the more often the fewer its cases (the "
                  "book's recount of 3 Dec 2026, with the autopsy as it was then, found it silent in 42 of 100 simulated "
                  "markets with a real effect at half size, and in 2 at full size). New information, or stopping, are the "
                  "honest next steps, chosen knowing that."]
    lines += ["", "## The ten largest group errors (all, for the record)", "",
              "| group | cases | error, points | corrected chance | without 5 best days | months same sign |", "|---|---|---|---|---|---|"]
    for g in sorted(groups, key=lambda r: -r["z"])[:10]:
        lines.append(f"| {g['group']} | {g['n']} | {g['error_pts']:+.1f} | {g['corrected']:.3f} | {g['without_best_days']:+.1f} | "
                     f"{g['months_same_sign']} of {g['months']} |")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return lines


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    if measures.world_kind(LAB) != "market":
        print("the autopsy here reads market forecasts (a shop's days are read against their usual, chapter 2)")
        return
    import walk_forward
    study_dir, run_id = os.path.realpath(a[0]), a[1]
    sims = int(a[a.index("--sims") + 1]) if "--sims" in a else 500
    days = int(a[a.index("--days") + 1]) if "--days" in a else 5
    cmd_p = os.path.join(study_dir, "results", run_id + ".cmd")
    if not os.path.isfile(cmd_p):
        sys.exit(f"REFUSED: {run_id} is not one of the study's tries")
    with open(cmd_p) as fh:
        saved = fh.read().split()
    if "--" not in saved:
        sys.exit(f"REFUSED: {run_id}.cmd is not a walk-forward try (no -- before the model's command)")
    tables = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
    months = walk_forward.months_in(tables)
    kind, settings, cases, fc = walk_forward.forecast_all(study_dir, saved[saved.index("--") + 1:], [tables], months[1:])
    rows, groups = examine(cases, fc, sims, days)
    cp = os.path.join(study_dir, "results", run_id + "_cases.csv")
    with open(cp, "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    rp = os.path.join(study_dir, "results", run_id + "_autopsy.md")
    print("\n".join(write_report(rp, os.path.basename(study_dir), run_id, groups, len(rows), sims)))
    print(f"\nwritten: {os.path.relpath(cp, LAB)}, {os.path.relpath(rp, LAB)}")


if __name__ == "__main__":
    main()
