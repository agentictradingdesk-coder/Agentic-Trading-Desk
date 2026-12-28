#!/usr/bin/env python3
"""Luck: judge the best of many tries against the best that luck alone gives after as many tries, and ask whether the
result lives on a few days.

usage: python3 tools/luck.py work/<study>                     the study's proposal (a kind or a forecast), on the working months
       python3 tools/luck.py --tables <folder> --kind "<kind>" --tries N|all [--shuffles S] [--days D] [--seed X] [--min M]
why: book chapter 39
Look at enough kinds and one of them will look good by chance: with 232 kinds of sharp drop in this market, a plain
chance under 5 percent is found in almost every world that has nothing in it. So the best of many tries is judged against
the best of as many tries when nothing is there (White's reality check): the outcomes are shuffled within each month (so
every month keeps its own share of drops that came back), the kinds the study looked at are counted again on the shuffled
outcomes, and the best plain chance among them is kept; after S shuffles, the corrected chance is the share of shuffles
whose best was at least as good as the proposal's. The kinds looked at are read from the study's run commands
(results/run_NNN.cmd, written name:value or name=value), and a study is charged for every kind its screen could have
produced: for every size of kind it tried (one, two or three readings), every kind of that size made of the readings its
commands named (a study that tried the 12 single readings and 15 of the pairs is charged the 12 and all 60 pairs, 72,
not the 27 it named). A run that names no kind may have looked at all of them and is counted as all 232, and so is a run
that measured more than one kind: its command names more pairs than one kind holds, or its results file
(results/run_NNN.csv) holds uplift_pct rows for month ALL of more than one kind. With --tries N (no
study), N kinds are drawn at random from all of them, the proposed one included. A kind with fewer cases than the
question's min_drops (--min M without a study) is not measured: it is never a pick of the shuffles, and a proposed kind
under it fails.
Second, a result that lives on a few days is luck of another kind: the D days (default 5) that add most to the kind's
uplift are removed, every case on them, and the uplift must stay above zero (the real lab's rule: a result must stay
positive without its five best days). The months with a positive uplift are shown, not judged: a month holds too few cases.
PASS when the corrected chance is under team.toml [referee] chance and the uplift without the best days is above zero.
Exit 1 on FAIL. Market questions only (a shop's days are judged by their own floor, chapter 2).
2026-12-03 (review of book Part 5, L-7.3): before this date a study was charged only the kinds its commands named; a
screen that named 27 of the 72 kinds it could have produced (w12) was judged as 27 tries. Recorded verdicts stay as run.
A forecast is judged the same way (the owner's call of 3 Dec 2026 on the review of book Part 5, L-9.2; before, only kinds
were): the proposed try is walked again on the working months (tools/walk_forward.py, the counted months after the
warm-up), the outcomes are shuffled within each month and its skill on them is set against its own; the plain chance is
the share of shuffles that did as well. The study made N tries, so the chance is charged for them: 1 - (1 - p)^N (each try
one more look; tries that are alike make it a little strict, never lenient). The D days that add most to its skill are
removed and the skill must stay above zero. PASS on the same two conditions as a kind.
2026-12-04 (Skeptic's review of the level C tools, reviews/skeptic/2026-12-03_levelC-referee-screens.md): before, a forecast's
own outcomes and its shuffles were scored with different arithmetic, so a shuffle identical to them counted as worse by
roundoff and the chance came out too small; and a study's kind was judged on every coin and working month of the tables, not
only the question's own (now as the referee counts it). Round 2 (4 Dec 2026): a forecast likewise, before on every coin and
working month: its walk now trains, floors, forecasts and scores only the question's own subjects and months.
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
import itertools
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
FACT_VALUES = {"weekend": ("yes", "no"), "us_session": ("yes", "no")}
TIE = 1e-9      # skill points: a shuffle within this of the observed skill did as well (a tie, never worse by roundoff)


def all_kinds():
    """Every kind of one to three facts, each yes or no: 232 in the market."""
    facts = measures.MARKET_FACTS
    out = []
    for size in (1, 2, 3):
        for names in itertools.combinations(facts, size):
            for vals in itertools.product(("yes", "no"), repeat=size):
                out.append(tuple(sorted(zip(names, vals))))
    return out


def kinds_measured(results_path):
    """How many kinds a run's results file shows it measured: its uplift_pct rows for month ALL, one per kind label (the
    subject, when it is not one of the question's subjects, and a kind column if there is one); 0 when there is no file."""
    if not os.path.isfile(results_path):
        return 0
    with open(results_path, newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        return 0
    head = rows[0]
    subj = head[1] if len(head) > 1 else ""
    subjects = set(team.load(LAB).get("question", {}).get("subjects", []))
    labels, kinds_col = set(), set()
    for r in rows[1:]:
        row = dict(zip(head, r))
        if row.get("kind"):
            kinds_col.add(row["kind"])
        if row.get("measure") == "uplift_pct" and row.get("month") == "ALL" and row.get(subj, "") not in subjects:
            labels.add((row.get(subj, ""), row.get("kind", "")))
    return max(len(labels), len(kinds_col))


def kinds_looked_at(study_dir):
    """The kinds the study's screen could have produced: for every size of kind its run commands named, every kind of that
    size made of the readings (name and value) they named. A run naming none counts as all of them, and so does a run that
    measured more than one kind (its command names more pairs than one kind holds, or its results file holds more than
    one kind). Returns (kinds, note)."""
    looked, blind_runs = set(), 0
    files = sorted(glob.glob(os.path.join(study_dir, "results", "run_*.cmd")))
    for f in files:
        with open(f) as fh:
            text = fh.read()
        pairs = re.findall(r"\b(" + "|".join(measures.MARKET_FACTS) + r")[:=](yes|no)\b", text)
        if not pairs or len(pairs) > 3 or kinds_measured(f[:-4] + ".csv") > 1:
            blind_runs += 1
            continue
        try:
            looked.add(measures.parse_kind(" & ".join(f"{n}:{v}" for n, v in pairs), "market"))
        except ValueError:
            blind_runs += 1
    if blind_runs:
        return all_kinds(), (f"{len(files)} runs, {blind_runs} naming no single kind or measuring more than one: counted as all "
                             f"{len(all_kinds())} kinds")
    named = {r for kk in looked for r in kk}
    sizes = {len(kk) for kk in looked}
    screen = [kk for kk in all_kinds() if len(kk) in sizes and set(kk) <= named]
    return screen, (f"{len(files)} runs naming {len(looked)} different kinds; charged {len(screen)}: every kind of "
                    f"{' or '.join(str(x) for x in sorted(sizes))} reading(s) over the {len(named)} readings named")


def plain_chance(n_all, k_all, n_in, k_in):
    if n_in < 2 or n_all - n_in < 2:
        return 1.0
    a, b = k_in / n_in, (k_all - k_in) / (n_all - n_in)
    pool = k_all / n_all
    se = (pool * (1 - pool) * (1 / n_in + 1 / (n_all - n_in))) ** 0.5
    return measures.upper_tail((a - b) / se) if se > 0 else (0.0 if a > b else 1.0)


def judge(case_list, k, looked, shuffles=1000, days=5, seed=1, chance_line=0.05, min_n=0):
    """case_list: measures.market_cases rows; k: the proposed kind; looked: the kinds looked at (k is added). A kind with
    fewer than min_n cases (the question's min_drops) is not measured: it is never a pick of the shuffles, and a proposed
    kind under it fails."""
    n = len(case_list)
    looked = sorted(set(looked) | {k})
    mask = {kk: sum(1 << i for i, c in enumerate(case_list) if measures.in_kind(c[2], kk)) for kk in looked}
    eligible = [m for m in mask.values() if m.bit_count() >= min_n]
    measured = mask[k].bit_count() >= min_n
    outcome = [1 if c[3] else 0 for c in case_list]
    y = sum(1 << i for i, v in enumerate(outcome) if v)
    k_all = sum(outcome)
    p_obs = plain_chance(n, k_all, mask[k].bit_count(), (mask[k] & y).bit_count()) if measured else 1.0
    by_month = {}
    for i, c in enumerate(case_list):
        by_month.setdefault(c[1][:7], []).append(i)
    rng = random.Random(seed)
    beaten = 0
    for _ in range(shuffles):
        ys = 0
        for idx in by_month.values():
            vals = [outcome[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                if v:
                    ys |= 1 << i
        best = min((plain_chance(n, k_all, m.bit_count(), (m & ys).bit_count()) for m in eligible), default=1.0)
        beaten += best <= p_obs
    corrected = (1 + beaten) / (1 + shuffles)
    res = measures.count(case_list, k, "market", min_n)
    base = res["value_all"] / 100 if res["value_all"] is not None else 0
    add = {}
    for c in case_list:
        if measures.in_kind(c[2], k):
            add[c[1][:10]] = add.get(c[1][:10], 0.0) + ((1 if c[3] else 0) - base)
    best_days = sorted(add, key=lambda d: -add[d])[:days]
    rest = [c for c in case_list if c[1][:10] not in best_days]
    without = measures.count(rest, k, "market")
    months = {m: measures.count([case_list[i] for i in idx], k, "market")["uplift"] for m, idx in sorted(by_month.items())}
    ok = measured and corrected < chance_line and without["uplift"] is not None and without["uplift"] > 0
    return {"kind": measures.kind_text(k), "n": res["n"], "uplift": res["uplift"], "plain": p_obs, "looked": len(looked),
            "eligible": len(eligible), "min_n": min_n, "measured": measured,
            "corrected": corrected, "best_days": best_days, "uplift_without": without["uplift"],
            "months_up": sum(1 for v in months.values() if v is not None and v > 0), "months": months, "pass": ok}


def judge_forecast(cases, fc, floor, tries, shuffles=1000, days=5, seed=1, chance_line=0.05):
    """cases: the counted cases (subject, when, month, outcome 0 or 1); fc, floor: {(subject, when): chance}; tries: the
    study's tries. The skill is 1 - score / floor score (Brier: the squared miss); the outcomes are shuffled within each
    month, each shuffle's skill set against the real one; corrected = 1 - (1 - plain)^tries."""
    keys = [(c["subject"], c["when"]) for c in cases]
    f, b = [fc[k] for k in keys], [floor[k] for k in keys]
    y = [1 if c["outcome"] else 0 for c in cases]
    def skill(idx):
        s_ = sum((f[i] - y[i]) ** 2 for i in idx)
        f_ = sum((b[i] - y[i]) ** 2 for i in idx)
        return (1 - s_ / f_) * 100 if f_ > 0 else None
    allidx = range(len(cases))
    sk = skill(allidx) if cases else None
    by_month = {}
    for i, c in enumerate(cases):
        by_month.setdefault(c["month"], []).append(i)
    ones = sum(y)
    came_back = {m: sum(y[j] for j in idx) for m, idx in by_month.items()}
    sf2, sb2 = sum(x * x for x in f), sum(x * x for x in b)

    def scored(picked):
        """the skill of an assignment (per month, the cases that came back), by one arithmetic for the observed outcomes
        and every shuffle, each month's cases summed in index order: an exact tie is a tie, never worse by roundoff
        (Skeptic's review of 3-4 Dec 2026); within TIE points it counts as one too"""
        sfy = sby = 0.0
        for chosen in picked:
            for i in sorted(chosen):
                sfy += f[i]
                sby += b[i]
        s_, f_ = sf2 - 2 * sfy + ones, sb2 - 2 * sby + ones
        return (1 - s_ / f_) * 100 if f_ > 0 else None
    rng = random.Random(seed)
    beaten = 0
    if sk is not None:
        seen = scored([[i for i in idx if y[i]] for idx in by_month.values()])
        for _ in range(shuffles):
            s_sk = scored([rng.sample(idx, came_back[m]) for m, idx in by_month.items()])   # each month keeps its count
            beaten += s_sk is not None and seen is not None and s_sk >= seen - TIE
    plain = (1 + beaten) / (1 + shuffles) if sk is not None else 1.0
    corrected = 1 - (1 - plain) ** max(1, int(tries))
    add = {}
    for i, c in enumerate(cases):
        add[c["when"][:10]] = add.get(c["when"][:10], 0.0) + (b[i] - y[i]) ** 2 - (f[i] - y[i]) ** 2
    best_days = sorted(add, key=lambda d: -add[d])[:days]
    without = skill([i for i, c in enumerate(cases) if c["when"][:10] not in best_days])
    ok = sk is not None and corrected < chance_line and without is not None and without > 0
    return {"n": len(cases), "skill": sk, "plain": plain, "tries": max(1, int(tries)), "corrected": corrected,
            "best_days": best_days, "skill_without": without, "pass": ok}


def forecast_check(study_dir, run_id, tries, chance_line=0.05, shuffles=1000, days=5, seed=1):
    """The proposed try walked again on the working months (the counted months after the warm-up) and judged for luck: only
    the question's own subjects and, of the working months, only its own (Skeptic's round 2 of 4 Dec 2026, #7: before,
    every coin and month of the tables trained, floored and scored the walk)."""
    import referee
    import walk_forward
    with open(os.path.join(study_dir, "results", run_id + ".cmd")) as fh:
        saved = fh.read().split()
    if "--" not in saved:
        raise ValueError(f"{run_id}.cmd is not a walk-forward try (no -- before the model's command)")
    model = saved[saved.index("--") + 1:]
    tables = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
    subjects, q_months = referee.question_scope(study_dir)
    wm = [m for m in walk_forward.months_in(tables) if not q_months or m in q_months]
    warm_n = int(team.load(LAB).get("forecast", {}).get("warm_up_months", 2))
    warm_up = set(wm[1:1 + warm_n])
    notes = []
    kind, settings, cases, fc = walk_forward.forecast_all(study_dir, model, [tables], wm[1:], notes, (subjects, set(wm)))
    import score
    floor = score.floor_forecasts(cases, kind)
    counted = [c for c in cases if c["month"] in set(wm[1:]) and c["month"] not in warm_up]
    lost = [c for c in counted if (c["subject"], c["when"]) not in fc]
    r = judge_forecast([c for c in counted if (c["subject"], c["when"]) in fc], fc, floor, tries, shuffles, days, seed, chance_line)
    if lost:      # a counted case without a forecast: the working walk would write no ALL; it never passes here either
        r["pass"] = False
        notes.append(f"{len(lost)} of {len(counted)} cases of the counted months have no forecast")
    r["notes"] = notes
    return r


def report_forecast(r, chance_line):
    sk, w = r["skill"], r["skill_without"]
    print(f"forecast: {r['n']} cases in the counted working months, skill {'none' if sk is None else f'{sk:.2f}'} percent")
    print(f"luck line: shuffled outcomes did as well in {r['plain']:.1%} of the shuffles (plain chance {r['plain']:.4f}); charged "
          f"for {r['tries']} tr{'y' if r['tries'] == 1 else 'ies'}: corrected chance {r['corrected']:.4f} (must be under {chance_line})")
    print(f"without its {len(r['best_days'])} best days ({', '.join(r['best_days'])}): skill "
          f"{'none' if w is None else f'{w:.2f}'} percent (must stay above 0)")
    for n_ in r.get("notes", []):
        print("note: " + n_)
    print("PASS" if r["pass"] else "FAIL")


def report(r, chance_line):
    if r["measured"]:
        print(f"kind {r['kind']}: {r['n']} cases, uplift {r['uplift']:.2f} points, plain chance {r['plain']:.4f}")
    else:
        print(f"kind {r['kind']}: {r['n']} cases, fewer than the question's minimum {r['min_n']}: not measured")
    under = r["looked"] - r["eligible"]
    print(f"luck line: the best of {r['eligible']} kinds on shuffled outcomes beat it in {r['corrected']:.1%} of the "
          f"shuffles -> corrected chance {r['corrected']:.4f} (must be under {chance_line})"
          + (f"; {under} of the {r['looked']} kinds looked at have fewer than {r['min_n']} cases: not measured, never a pick" if under else ""))
    w = r["uplift_without"]
    print(f"without its {len(r['best_days'])} best days ({', '.join(r['best_days'])}): uplift "
          f"{'none' if w is None else f'{w:.2f}'} points (must stay above 0)")
    print(f"months with a positive uplift: {r['months_up']} of {len(r['months'])} (shown, not judged)")
    print("PASS" if r["pass"] else "FAIL")


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if measures.world_kind(LAB) != "market":
        print("only market questions are judged for luck here (a shop's days are judged by their own floor)")
        return
    chance_line = float(team.load(LAB).get("referee", {}).get("chance", 0.05))
    shuffles = int(a[a.index("--shuffles") + 1]) if "--shuffles" in a else 1000
    days = int(a[a.index("--days") + 1]) if "--days" in a else 5
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 1
    min_n = int(a[a.index("--min") + 1]) if "--min" in a else 0
    if "--tables" in a:
        folder = a[a.index("--tables") + 1]
        k = measures.parse_kind(a[a.index("--kind") + 1], "market")
        tries = a[a.index("--tries") + 1] if "--tries" in a else "1"
        everything = all_kinds()
        if tries == "all":
            looked = everything
        else:
            looked = random.Random(seed).sample([x for x in everything if x != k], max(0, int(tries) - 1)) + [k]
        cs = measures.market_cases([folder], 2.0)
    else:
        import referee
        import seal as sealmod
        study_dir = os.path.realpath(a[0])
        with open(os.path.join(study_dir, "QUESTION.md")) as fh:
            is_forecast = sealmod.success_rule(fh.read()).get("measure") == "skill_pct"
        prop = referee.read_proposal(study_dir, is_forecast)
        if prop["claim"] != "yes":
            print("the study proposes nothing: nothing to judge for luck")
            return
        if is_forecast:       # the owner's call of 3 Dec 2026 (L-9.2): a forecast too
            r = forecast_check(study_dir, prop["try"], len(referee.tries_counted(study_dir)), chance_line, shuffles, days, seed)
            report_forecast(r, chance_line)
            sys.exit(0 if r["pass"] else 1)
        k = measures.parse_kind(prop["kind"], "market")
        looked, note = kinds_looked_at(study_dir)
        print(note)
        settings = referee.sealed_settings(study_dir)
        tables = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
        # the question's own coins and months, as the referee counts them
        cs = referee.in_scope(measures.market_cases([tables], float(settings.get("drop_pct", 2))), *referee.question_scope(study_dir))
        min_n = measures.min_cases(settings, "market")
    r = judge(cs, k, looked, shuffles, days, seed, chance_line, min_n)
    report(r, chance_line)
    sys.exit(0 if r["pass"] else 1)


if __name__ == "__main__":
    main()
