#!/usr/bin/env python3
"""Check a score and its bar before anyone forecasts: can the best possible forecast pass it, and can luck?

usage: python3 tools/check_score.py work/<study> [--draws N] [--effect E]      (E: the question's effect_worth_finding, else 10)
why: book chapter 35; the real
     lab's rule that every pass line must pass a perfect planted forecast in 90 of 100 draws before it is used.
A bar is worth sealing only if a forecast that knows the truth clears it almost always, and forecasts that know nothing
almost never. Only a world whose truth is known can say which, so this program makes N fresh worlds with a planted kind
(effect E, as tools/make_world.py plants it) and N with nothing, each as long as the working months plus the held-back
months, and scores, on the held-back stretch with tools/score.py's rules and the study's sealed settings:
  the truth   the best possible forecast (tools/make_world.py true_forecast)
  the floor   the simple rule itself (skill 0 by definition, shown for reference)
  a guess     market: a chance drawn at random between 0.3 and 0.7; shop: the usual moved by the day's own noise
Each is judged by the sealed rule (What counts as success: measure skill_pct, row ALL, pass if above N).
PASS lines: the truth passes in at least 90 of 100 planted worlds; the truth passes in at most 5 of 100 empty worlds (it
knows there is nothing, so passing there is luck); a guess passes in at most 5 of 100 of either. Otherwise the bar cannot
tell a good forecast from luck at this size of effect, and must change before the seal, not after.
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
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import make_world  # noqa: E402
import measures  # noqa: E402
import score  # noqa: E402
import seal as sealmod  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)


def judge_bar(study_dir):
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        rule = sealmod.success_rule(fh.read())
    m = re.fullmatch(r"above (-?\d+(?:\.\d+)?)", rule.get("pass if", ""))
    if rule.get("measure") != "skill_pct" or rule.get("row") != "ALL" or not m:
        sys.exit(f"REFUSED: the rule is {rule}; this check judges measure skill_pct, row ALL, pass if above N")
    return float(m.group(1))


def one_world(kind, subjects, work, held, planted, effect, seed, settings):
    rows = make_world.generate(kind, subjects, work + held, planted, effect, seed)
    folder_rows = {"prices": [], "readings": [], "sales": [], "days": []}
    names = ("prices", "readings") if kind == "market" else ("sales", "days")
    for ym in work + held:
        folder_rows[names[0]] += rows[ym][0]
        folder_rows[names[1]] += rows[ym][1]
    cases = measures.forecast_cases_rows(kind, folder_rows[names[0]], folder_rows[names[1]], settings)
    held_m = {f"{y}-{m:02d}" for y, m in held}
    floor = score.floor_forecasts(cases, kind)
    scored = [c for c in cases if c["month"] in held_m]
    rng = random.Random(seed + 17)
    truth = {(c["subject"], c["when"]): make_world.true_forecast(kind, c, planted, effect, settings) for c in scored}
    if kind == "market":
        guess = {k: rng.uniform(0.3, 0.7) for k in truth}
    else:
        guess = {(c["subject"], c["when"]): floor[(c["subject"], c["when"])] * pow(2.718281828, rng.gauss(0, 0.10)) for c in scored}
    return {name: score.score(kind, scored, fc, floor, settings)["ALL"][3] for name, fc in (("truth", truth), ("floor", floor), ("guess", guess))}


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    study_dir = os.path.realpath(a[0])
    draws = int(a[a.index("--draws") + 1]) if "--draws" in a else 100
    kind = measures.world_kind(LAB)
    settings = score.settings_of(study_dir)
    # the size of pattern the owner set the bar to see is part of the question; without it the check would judge the bar
    # against some other size (found by Part 5's forecast nights: Doc re-ran the check at another size and stopped)
    effect = float(a[a.index("--effect") + 1]) if "--effect" in a else float(settings.get("effect_worth_finding", 10))
    bar = judge_bar(study_dir)
    work, held = make_world.periods(LAB)
    subjects = team.load(LAB)["question"]["subjects"]
    res = {"planted": [], "empty": []}
    for i in range(draws):
        seed = 900001 + i
        pl = make_world.choose_planted(kind, random.Random(seed))
        res["planted"].append(one_world(kind, subjects, work, held, pl, effect, seed, settings))
        res["empty"].append(one_world(kind, subjects, work, held, None, 0.0, seed + 500000, settings))
    print(f"bar: skill_pct above {bar}; {draws} planted worlds (effect {effect}) and {draws} empty ones; skill on the held-back stretch")
    passes = {}
    for w in ("planted", "empty"):
        for name in ("truth", "floor", "guess"):
            xs = sorted(r[name] for r in res[w])
            passes[(w, name)] = sum(x > bar for x in xs)
            q = lambda f: xs[min(len(xs) - 1, int(f * len(xs)))]  # noqa: E731
            print(f"  {w:8} {name:6} skill {q(0.05):7.2f} / {q(0.5):7.2f} / {q(0.95):7.2f}% (5th / middle / 95th)  passes {passes[(w, name)]} of {draws}")
    lines = [(passes[("planted", "truth")] >= 0.9 * draws, "the truth passes in at least 90 in 100 planted worlds"),
             (passes[("empty", "truth")] <= 0.05 * draws, "the truth passes in at most 5 in 100 empty worlds"),
             (passes[("planted", "guess")] <= 0.05 * draws and passes[("empty", "guess")] <= 0.05 * draws, "a guess passes in at most 5 in 100 of either")]
    for ok, what in lines:
        print(("PASS  " if ok else "FAIL  ") + what)
    if all(ok for ok, _ in lines):
        print("the bar can tell a forecast that knows from one that does not, at this size of effect")
    else:
        print("the bar cannot tell them apart at this size of effect: change the bar (or the question) before the seal")
        sys.exit(1)


if __name__ == "__main__":
    main()
