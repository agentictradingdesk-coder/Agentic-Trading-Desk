#!/usr/bin/env python3
"""The referee: judges a study's proposal with the owner's own count, on months the study never saw. The study proposes;
the referee decides.

usage: python3 tools/referee.py work/<study>              the owner only: the proposal judged on the held-back months, once
                                                          (a forecast, sealed as skill_pct: its try walked through them)
       python3 tools/referee.py work/<study> --working    the referee's own count on the working months; records nothing
       python3 tools/referee.py work/<study> --forward [--feed <folder>] [--now YYYY-MM-DDTHH:MM:SSZ]
                                                          the forward referee (book chapter 61): the proposal judged
                                                          only on hours recorded after the question's seal, every row before
                                                          it left out (also the hour before a drop), read from data/tables or
                                                          the feed given (a folder of tables that grows, as in paper trading);
                                                          a line in docs/FORWARD.md; at most the charter's
                                                          max_submissions_per_month (C8). Judged once: while the
                                                          hours after the seal hold fewer drops of the kind than
                                                          the question's min_drops, it prints WAIT and writes
                                                          nothing (book chapter 60). Before any line: the
                                                          proposal's try and count of tries are the study's own, the
                                                          kind is one the question allows and the try's command does
                                                          not name another (kind_problem), and its recount passes, as
                                                          on the held-back path (R3, R4, R15); the ledger's checks and
                                                          the append hold docs/FORWARD.md.lock (R12, R13)
why: book chapter 10
Research agents that judge their own forecasts say yes far more often than a fixed test does, and a referee the proposer
cannot touch lets in several times fewer false finds (the plan's sources). So the study writes PROPOSAL.md (the one kind
it proposes, or none, and how many tries it made) and stops there. This program:
  1. refuses a study that does not pass check_seal (the question unchanged since the seal, every try counted), a
     proposal that is not in the template's shape, a kind the question's facts cannot express, a try that is not one of
     the study's tries, and a count of tries that is not the study's own; and, before anything is opened, a kind with more
     readings than the sealed max_readings, a value a reading never takes in the working months, a yes whose try's
     saved command names another kind (a command naming no kind is allowed: the luck line counts it as every kind), and a
     reading the proposal uses that tools/check_readings.py flags on the working tables as made from the next hour (for a
     kind, its readings; for a forecast, the question's readings: the walk never sends another flagged one), unless the
     owner has checked when it is really known and listed it in team.toml [referee] settled_readings; and, before anything
     is opened or recorded (a luck line included), a study whose recount fails (tools/recount.py: every saved command
     rerun and compared, every number of the report checked; R15); --working prints these and counts on. The study's own
     program never reaches the count (the referee counts a kind with measures.py and walks a forecast hour by hour), so
     check_leaks receipts are not asked for here;
  2. counts the proposed kind with tools/measures.py, the owner's definition, using the sealed settings, never the
     study's program, on the held-back months (the working months before them are read only as history); a kind with
     fewer cases than the question's min_drops (min_days) is not measured, and fails; every count (the luck line, the
     held-back count, --working) takes only the question's own subjects (its Data section), and on the working months only
     its own months;
  3. first, on the working months (market questions), asks tools/luck.py whether the kind stands once the kinds the
     study looked at are counted and its five best days are removed; if not, it records FAIL (luck) and never reads the
     held-back months (chapter 6); the line keeps both its conditions, the corrected chance and the uplift without the
     best days. Then it judges it by the sealed bar under "What counts as success" (measure uplift_pct, row ALL) and,
     besides the bar, asks that an uplift this large comes by chance less often than team.toml [referee] chance. A
     forecast likewise, before its held-back walk (R14): its proposed try is walked again on the working months and
     tools/luck.py shuffles the outcomes within each month, charges the chance for the study's tries (1 - (1 - p)^N) and
     asks that its skill stays above 0 without its five best days; if not, FAIL (luck), the held-back months unread;
  4. writes one line in docs/FINAL_TESTS.md, the same book of openings as tools/final_test.py: a study is opened once,
     by either program. A proposal of "none" opens nothing.
2026-12-03 (review of book Part 5): before this date a reading check_readings flags could reach the opening (L-11.2),
and a luck FAIL was recorded with its corrected chance only (L-10.1). 2026-12-03, the owner's calls (20:24Z): before,
a forecast had no luck check on the working months (L-9.2), and a study whose recount failed could be opened (L-11.2).
2026-12-04 (Skeptic's review of the level C tools, reviews/skeptic/2026-12-03_levelC-referee-screens.md): before, --forward
asked for neither the proposal's try nor the recount (a proposal naming no saved try could be passed to paper), and a kind
was counted on every coin of the tables and, in the luck line and --working, every working month. Round 2 (4 Dec 2026,
reviews/skeptic/2026-12-04_levelC-referee-screens-round2.md): before, --forward did not check the kind against its try's
command (a yes for after_news=yes citing a try of after_news:no was passed) and read docs/FORWARD.md for the once and cap
checks minutes before its append, unlocked (two runs at once both passed and both wrote); a forecast's luck walk and its
held-back walk read every coin, and the luck walk every working month, not only the question's own.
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
import datetime
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import check_question  # noqa: E402
import final_test  # noqa: E402
import measures  # noqa: E402
import seal as sealmod  # noqa: E402
import team  # noqa: E402

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.realpath(os.path.dirname(TOOLS))
FIELDS = ["claim", "kind", "try", "tries"]


def refuse(why):
    sys.exit("REFUSED: " + why)


def read_proposal(study_dir, forecast=False):
    p = os.path.join(study_dir, "PROPOSAL.md")
    if not os.path.isfile(p):
        refuse("the study has no PROPOSAL.md (work/_template/PROPOSAL.md)")
    got = {}
    with open(p) as fh:
        text = fh.read()
    for line in text.splitlines():
        m = re.fullmatch(r"- (claim|kind|try|tries): (.+)", line.strip())
        if m:
            if m.group(1) in got:
                refuse(f"PROPOSAL.md gives '{m.group(1)}' twice")
            got[m.group(1)] = m.group(2).strip()
    missing = [f for f in FIELDS if f not in got or "<" in got[f]]
    if missing:
        refuse("PROPOSAL.md does not fill: " + ", ".join(missing))
    if got["claim"] not in ("yes", "no"):
        refuse(f"claim is '{got['claim']}', not yes or no")
    if not re.fullmatch(r"\d+", got["tries"]):
        refuse(f"tries is '{got['tries']}', not a whole number")
    if got["claim"] == "yes" and not re.fullmatch(r"run_\d{3}", got["try"]):
        refuse("a claim of yes names the try (run_NNN) behind it")
    if got["claim"] == "yes" and not forecast and got["kind"] == "none":
        refuse("a claim of yes names one kind and the try (run_NNN) that measured it")
    return got


def tries_counted(study_dir):
    rdir = os.path.join(study_dir, "results")
    return sorted(f[:-4] for f in os.listdir(rdir) if re.fullmatch(r"run_\d{3}\.cmd", f)) if os.path.isdir(rdir) else []


def check_tries(prop, runs):
    """R3, on the held-back and the forward path alike: the proposal's count of tries is the study's own, and a yes names
    one of them (check_seal passes a sealed study with no try at all)."""
    if int(prop["tries"]) != len(runs):
        refuse(f"PROPOSAL.md says {prop['tries']} tries; the study has {len(runs)} (results/run_NNN.cmd)")
    if prop["claim"] == "yes" and prop["try"] not in runs:
        refuse(f"{prop['try']} is not one of the study's tries")


def question_scope(study_dir):
    """The question's own subjects (its Data section's coins, or shops) and months: (set or None, set or None). A kind is
    counted on these subjects only, and on the working months on these months only (Skeptic's review of 3-4 Dec 2026)."""
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        s, _ = check_question.sections(check_question.strip_fences(fh.read()))
    data = dict(check_question.fields(s.get("data", [])))
    subjects = {c.strip() for c in data.get(check_question.SUBJECT, "").split(",") if c.strip()}
    months = check_question.months_in(data.get("months", ""))
    return subjects or None, set(months) if months else None


def in_scope(case_list, subjects, months=None):
    """the cases (subject, time, facts, outcome) of the question's subjects and, when given, months"""
    return [c for c in case_list if (not subjects or c[0] in subjects) and (not months or c[1][:7] in months)]


def sealed_settings(study_dir):
    return {name: value for name, value, _ in check_question.read_settings(os.path.join(study_dir, "QUESTION.md"))}


def month_names(folder):
    return {f[-11:-4] for f in os.listdir(folder) if re.search(r"_\d{4}-\d{2}\.csv$", f)} if os.path.isdir(folder) else set()


def forward(study_dir, now=None, lab=None, tables=None):
    """The forward verdict: {'line', 'pass', ...}. Only rows stamped after the seal are read, so nothing a study could
    have seen, and nothing planted before its seal, can reach the count (the hour before a drop included)."""
    import json
    import tomllib
    lab = lab or LAB
    study = os.path.basename(study_dir)
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_seal.py"), study_dir], capture_output=True, text=True, cwd=lab)
    if r.returncode != 0:
        refuse("the study does not pass check_seal:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")))
    sealed = json.load(open(os.path.join(study_dir, "SEAL.json")))["sealed_at"].replace("T", " ").rstrip("Z")
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        rule = sealmod.success_rule(fh.read())
    prop = read_proposal(study_dir)
    check_tries(prop, tries_counted(study_dir))      # R3: as on the held-back path (Skeptic's review of 3-4 Dec 2026)
    if prop["claim"] == "no":
        return {"line": f"{study}: proposes nothing; nothing to judge", "pass": None, "rows": 0}
    kind = measures.world_kind(lab)
    k = measures.parse_kind(prop["kind"], kind)
    if rule.get("measure") != "uplift_pct" or rule.get("row") != "ALL":
        refuse(f"the sealed rule is {rule}; the forward referee judges measure uplift_pct for row ALL only")
    settings = sealed_settings(study_dir)
    # the held-back path's check of the kind against the question and the try, before any verdict (Skeptic's round 2 of
    # 4 Dec 2026, #6: a yes for after_news=yes citing a try that measured after_news:no was passed); a value never seen
    # leaves no drop after the seal, so the count below WAITs on it
    problems = kind_problem(study_dir, prop, k, kind, settings, None)
    if problems:
        refuse("\n".join(problems))
    ch = tomllib.load(open(os.path.join(lab, "docs", "CHARTER.toml"), "rb"))
    fw = os.path.join(lab, "docs", "FORWARD.md")
    month = now.strftime("%Y-%m")
    cap = ch["caps"]["max_submissions_per_month"]
    forward_ledger(fw, study, month, cap)      # a second submission is refused before anything is read; again at the append
    tables = tables or os.path.join(os.path.realpath(os.path.join(lab, "data")), "tables")
    # Only hours after the seal and at or before the verdict's time, and only the question's own coins (book Part 8
    # review, chapters 3 and 4: rows from after --now, or coins the question did not name, never reach the count).
    import charter as _charter
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        coins = [c.strip() for c in (_charter.field(_charter.sections(fh.read()).get("data", []), "coins") or "").split(",") if c.strip()]
    upto = now.strftime("%Y-%m-%d %H:%M:%S")
    keep = lambda rows: [x for x in rows if sealed < x["time"].replace("T", " ") <= upto and (not coins or x["coin"] in coins)]     # noqa: E731
    pr, rd = keep(measures.read_rows([tables], "prices")), keep(measures.read_rows([tables], "readings"))
    res = measures.count(measures.market_cases_rows(pr, rd, float(settings["drop_pct"])), k, kind)
    months = sorted({x["time"][:7] for x in pr})
    need = int(float(settings.get("min_drops", 0)))
    if res["n"] < need:      # the question's own minimum: a kind with fewer drops is not measured (chapter 4)
        return {"line": f"WAIT  {study}: {res['n']} drops of {measures.kind_text(k)} after the seal; the question measures a kind from {need}",
                "pass": None, "res": res, "months": months, "sealed": sealed, "wait": True}
    recounted = recount_problems(study_dir, lab)
    if recounted:      # R15 on the forward path too: no line, and so no way to paper, while the recount fails
        refuse(recount_why(recounted))
    chance = float(team.load(lab).get("referee", {}).get("chance", 0.05))
    if res["uplift"] is None:
        ok, val = False, "no cases"
    else:
        ok = final_test.judge(repr(res["uplift"]), rule["pass if"]) and res["p"] is not None and res["p"] < chance
        val = f"{res['uplift']:.4f} (n {res['n']} of {res['n_all']}, chance {'unknown' if res['p'] is None else format(res['p'], '.4f')})"
    line = f"| {now:%Y-%m-%d %H:%M} | {study} | {prop['try']} ({measures.kind_text(k)}) | after {sealed} ({len(months)} months) | {val} | {rule['pass if']} | {'PASS' if ok else 'FAIL'} |"
    import fcntl
    with open(fw + ".lock", "a") as lk:     # W38 (Skeptic's round 2 of 4 Dec 2026, #1): the once and the cap checks and
        fcntl.flock(lk, fcntl.LOCK_EX)      # the append as one decision, so two runs at once (the owner's hand run
        done = forward_ledger(fw, study, month, cap)       # beside the weekly job) cannot both be written
        with open(fw, "a") as fh:
            if not done:
                fh.write("# Forward verdicts (tools/referee.py --forward): only hours recorded after each question's seal\n\n"
                         "| when | study | try (kind) | hours read | uplift_pct | bar | verdict |\n|---|---|---|---|---|---|---|\n")
            fh.write(line + "\n")
    return {"line": line, "pass": ok, "res": res, "months": months, "sealed": sealed}


def forward_ledger(fw, study, month, cap):
    """docs/FORWARD.md's lines, once the study has no forward verdict yet (R13) and the month is under the charter's cap
    (R12, C8); refuses otherwise."""
    done = [ln for ln in open(fw)] if os.path.isfile(fw) else []
    if any(re.match(rf"^\| [0-9-]+ [0-9:]+ \| {re.escape(study)} \|", ln) for ln in done):
        refuse(f"{study} has its forward verdict already (docs/FORWARD.md): a proposal is judged forward once")
    n_month = sum(1 for ln in done if ln.startswith(f"| {month}"))
    if n_month >= cap:
        refuse(f"C8: {n_month} forward submissions already in {month} (the charter's cap is {cap})")
    return done


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    args = sys.argv[1:]
    if args and len(args) >= 2 and args[1] == "--forward":
        now = datetime.datetime.strptime(args[args.index("--now") + 1], "%Y-%m-%dT%H:%M:%SZ") if "--now" in args else None
        feed = os.path.realpath(args[args.index("--feed") + 1]) if "--feed" in args else None
        out = forward(os.path.realpath(args[0]), now, tables=feed)
        print(out["line"])
        return
    if not args or len(args) > 2 or (len(args) == 2 and args[1] != "--working"):
        sys.exit(__doc__)
    working = len(args) == 2
    study_dir = os.path.realpath(args[0])
    if not study_dir.startswith(LAB + os.sep):
        refuse(f"{study_dir} is not inside the project {LAB}")
    study = os.path.basename(study_dir)
    kind = measures.world_kind(LAB)
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        forecast = sealmod.success_rule(fh.read()).get("measure") == "skill_pct"
    prop = read_proposal(study_dir, forecast)
    if not working:
        if final_test.opened(study):
            refuse(f"{study} was opened on the held-back data before (docs/FINAL_TESTS.md); a study is opened once")
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_seal.py"), study_dir], capture_output=True, text=True)
        if r.returncode != 0:
            refuse("the study does not pass check_seal:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")))
    runs = tries_counted(study_dir)
    check_tries(prop, runs)
    if prop["claim"] == "no":
        print(f"{study}: the study proposes nothing after {len(runs)} tries. Nothing is opened; the desk's answer is no.")
        return
    if forecast:      # a forecast is judged by walking the proposed try through the held-back months (chapters 2 and 3)
        if working:
            refuse("a forecast's count on the working months is its own walk: python3 tools/walk_forward.py work/<study> run_NNN -- ...")
        flagged = readings_problems(measures.fact_names(kind), kind, working_tables(), settled_readings())
        if flagged:       # before the walk takes the opening
            refuse("\n".join(flagged))
        recounted = recount_problems(study_dir)
        if recounted:     # R15: before anything is opened or recorded
            refuse(recount_why(recounted))
        if kind == "market" and not forecast_stands(study, study_dir, prop, len(runs)):     # R14: the luck line, first
            return
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "walk_forward.py"), study_dir, prop["try"], "--held-back"],
                           capture_output=True, text=True, env=dict(os.environ, WALK_REFEREE_CLEARED=f"{study_dir}:{prop['try']}"))
        print((r.stdout + r.stderr).strip())
        sys.exit(r.returncode)
    try:
        k = measures.parse_kind(prop["kind"], kind)
    except ValueError as e:
        refuse(f"the kind '{prop['kind']}' cannot be counted: {e}")
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        rule = sealmod.success_rule(fh.read())
    if rule.get("measure") != "uplift_pct" or rule.get("row") != "ALL":
        refuse(f"the sealed rule is {rule}; the referee judges measure uplift_pct for row ALL only")
    settings = sealed_settings(study_dir)
    need = "drop_pct" if kind == "market" else "usual_weeks"
    if need not in settings:
        refuse(f"the question has no setting {need}")
    tables = working_tables()
    hidden = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "hidden", "tables")
    chance = float(team.load(LAB).get("referee", {}).get("chance", 0.05))
    # the question's own subjects in every count, and its own months on the working months (Skeptic's review of 3-4 Dec
    # 2026: another coin's drops, or a month the question did not name, could turn the verdict)
    subjects, q_months = question_scope(study_dir)
    work_cases = in_scope(measures.cases([tables], kind, settings), subjects, q_months)
    problems = kind_problem(study_dir, prop, k, kind, settings, work_cases) + readings_problems(
        [n_ for n_, _ in k], kind, tables, settled_readings())
    for why in problems:     # refused before anything is opened
        if not working:
            refuse(why)
        print(f"{study}: the held-back run refuses this proposal before opening anything: {why}")
    recounted = recount_problems(study_dir)
    if recounted:            # R15: before anything is opened or recorded, the luck line included
        if not working:
            refuse(recount_why(recounted))
        print(f"{study}: the held-back run refuses this proposal before opening anything: {recount_why(recounted)}")
    min_n = measures.min_cases(settings, kind)
    min_name = "min_drops" if kind == "market" else "min_days"
    if not working and kind == "market":     # chapter 6: the held-back months are not spent on luck
        import luck
        looked, note = luck.kinds_looked_at(study_dir)
        lr = luck.judge(work_cases, k, looked, chance_line=chance, min_n=min_n)
        if not lr["pass"]:
            w = lr["uplift_without"]
            unmeasured = "" if lr["measured"] else f"; not measured: {lr['n']} drops, under {min_name} {min_n}"
            line = (f"{study}: {measures.kind_text(k)} does not stand on the working months once luck is counted ({note}): "
                    f"corrected chance {lr['corrected']:.4f} (must be under {chance}), uplift without its "
                    f"{len(lr['best_days'])} best days {'none' if w is None else f'{w:.2f}'} (must stay above 0){unmeasured} -> FAIL (luck); "
                    f"the held-back months were not read")
            print(line)
            when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
            final_test.record(f"| {when} | {study} | {prop['try']} (referee: {measures.kind_text(k)}) | uplift_pct | ALL | {rule['pass if']} "
                              f"| luck: corrected chance {lr['corrected']:.4f}, uplift without its {len(lr['best_days'])} best days "
                              f"{'none' if w is None else f'{w:.2f}'}{unmeasured} | FAIL |")
            print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
            return
    if working:
        folders, months = [tables], month_names(tables)
    else:
        hb_months = month_names(hidden)          # listed once, before the opening: nothing between it and the count can fail
        if not hb_months:
            refuse(f"no held-back tables in {hidden}")
        final_test.reserve(study)      # the one opening is taken before the held-back months are read, whatever follows
        folders, months = [tables, hidden], hb_months
    try:
        res = measures.count(in_scope(measures.cases(folders, kind, settings, months), subjects, q_months if working else None),
                             k, kind, min_n)
        err = None
    except BaseException as e:            # after the opening, a failure is a recorded FAIL, never a spent opening alone
        if working:
            raise
        if isinstance(e, KeyboardInterrupt):
            _verdict(study, prop, k, rule, "interrupted", False)
            raise
        res, err = {"uplift": None}, e
    where = "working months" if working else "held-back months"
    if res.get("measured") is False:      # the question's minimum: a kind with fewer cases is not measured, never passes
        value = f"not measured: {res['n']} cases, under {min_name} {min_n}"
        line = (f"{study}: {measures.kind_text(k)} on the {where}: {res['n']} of {res['n_all']} cases, fewer than {min_name} "
                f"{min_n}: not measured, uplift_pct none (bar: {rule['pass if']}), chance unknown (too few cases) "
                f"(must be under {chance}) -> FAIL")
        if working:
            print(line)
            print("(the referee's own count on the working months: nothing recorded, nothing opened)")
            return
        _verdict(study, prop, k, rule, value, False)
        try:
            print(line)
            print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
        except Exception:
            pass
        return
    if res["uplift"] is None:
        if not working:
            _verdict(study, prop, k, rule, "no cases" if err is None else "the count failed", False)
        msg = f"the kind {measures.kind_text(k)} has no cases in those months" if err is None else f"the count failed: {err}"
        refuse(msg + ("" if working else "; the opening is spent and recorded"))
    bar_ok = final_test.judge(repr(res["uplift"]), rule["pass if"])     # the full value: never a rounded one against the bar
    chance_ok = res["p"] is not None and res["p"] < chance       # an unknown chance (too few cases) never passes
    ptxt = "unknown (too few cases)" if res["p"] is None else f"{res['p']:.4f}"
    ok = bar_ok and chance_ok
    line = (f"{study}: {measures.kind_text(k)} on the {where}: {res['n']} of {res['n_all']} cases, uplift_pct "
            f"{res['uplift']:.2f} (bar: {rule['pass if']}), chance {ptxt} (must be under {chance}) -> "
            f"{'PASS' if ok else 'FAIL'}")
    if working:
        print(line)
        print("(the referee's own count on the working months: nothing recorded, nothing opened)")
        return
    _verdict(study, prop, k, rule, f"{res['uplift']:.2f} (chance {ptxt})", ok)     # written before anything is shown
    try:
        print(line)
        print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
    except Exception:
        pass


def recount_problems(study_dir, lab=None):
    """The study's recount (tools/recount.py): its FAIL lines, or [] when it passes (R15)."""
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "recount.py"), study_dir], capture_output=True, text=True, cwd=lab or LAB)
    if r.returncode == 0:
        return []
    return [l for l in r.stdout.splitlines() if l.startswith("FAIL")] or [
        ((r.stdout + r.stderr).strip()[-300:] or f"tools/recount.py ended with exit {r.returncode}")]


def recount_why(fails):
    return ("the study's recount fails (tools/recount.py work/<study>), and nothing is opened while it fails:\n  "
            + "\n  ".join(fails))


def forecast_stands(study, study_dir, prop, tries):
    """R14: a forecast's proposed try, walked again on the working months, judged for luck as a kind is (tools/luck.py).
    False after a FAIL (luck), recorded, the held-back months unread."""
    import luck
    with open(os.path.join(study_dir, "QUESTION.md")) as fh:
        rule = sealmod.success_rule(fh.read())
    chance = float(team.load(LAB).get("referee", {}).get("chance", 0.05))
    lr = luck.forecast_check(study_dir, prop["try"], tries, chance)
    w, sk = lr["skill_without"], lr["skill"]
    wt = "none" if w is None else f"{w:.2f}"
    tt = f"{lr['tries']} tr{'y' if lr['tries'] == 1 else 'ies'}"
    extra = "".join(f"; {n_}" for n_ in lr.get("notes", []) if "no forecast" in n_)
    if lr["pass"]:
        print(f"{study}: {prop['try']} stands on the working months once luck is counted: skill {sk:.2f}, corrected chance "
              f"{lr['corrected']:.4f} ({tt}; must be under {chance}), skill without its {len(lr['best_days'])} best days {wt} "
              "(must stay above 0). Now the held-back walk.")
        return True
    print(f"{study}: {prop['try']} does not stand on the working months once luck is counted: skill "
          f"{'none' if sk is None else f'{sk:.2f}'}, corrected chance {lr['corrected']:.4f} ({tt}; must be under {chance}), "
          f"skill without its {len(lr['best_days'])} best days {wt} (must stay above 0){extra} -> FAIL (luck); the held-back "
          "months were not read")
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    final_test.record(f"| {when} | {study} | {prop['try']} (luck, working months) | skill_pct | ALL | {rule['pass if']} "
                      f"| luck: corrected chance {lr['corrected']:.4f} ({tt}), skill without its {len(lr['best_days'])} best "
                      f"days {wt}{extra} | FAIL |", study)
    print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
    return False


def working_tables():
    return os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")


def settled_readings():
    """The readings check_readings flags that the owner has checked are known at their hour: team.toml [referee]."""
    return list(team.load(LAB).get("referee", {}).get("settled_readings", []))


def readings_problems(names, kind, tables, settled):
    """What the held-back run refuses, before anything is opened, in the readings a proposal uses (names): one that
    tools/check_readings.py flags on the working tables as made from the next hour, and that the owner has not settled.
    Market only: a shop's readings are not hourly."""
    if kind != "market":
        return []
    import check_readings
    g = check_readings.gaps(tables)
    return [f"tools/check_readings.py flags the reading {n_} on the working tables ({g[n_][0]:+.2f} points an hour later, "
            f"yes against no; the line is {check_readings.LINE}): it may be made from the next hour. Find out when it is "
            f"really known (book chapter 32); the owner may then list it in team.toml [referee] settled_readings"
            for n_ in names if n_ in g and abs(g[n_][0]) > check_readings.LINE and n_ not in set(settled)]


def kind_problem(study_dir, prop, k, kind, settings, work_cases):
    """What the held-back run refuses, before anything is opened, in a kind the question does not allow or the try did
    not measure: more readings than the sealed max_readings; a value a reading never takes in the working months; a yes
    whose try's saved command names another kind (a command that names no kind may have counted every kind, and the luck
    line charges it so). The working run prints them and counts on; the forward path refuses them too (work_cases None:
    no working month is read there, so the value check is left to the count after the seal, which WAITs)."""
    problems = []
    most = measures.number(settings.get("max_readings"))
    if most is not None and len(k) > int(most):
        problems.append(f"the kind {measures.kind_text(k)} has {len(k)} readings; the question allows at most {int(most)} (max_readings)")
    seen = {}
    for c in work_cases or []:
        for n_, v_ in c[2].items():
            seen.setdefault(n_, set()).add(v_)
    for n_, v_ in k if work_cases is not None else ():      # None: the forward path, which counts no working month
        if v_ not in seen.get(n_, set()):
            problems.append(f"the value '{v_}' of {n_} never occurs in the working months: the kind {measures.kind_text(k)} "
                            f"cannot be counted (values seen: {', '.join(sorted(seen.get(n_, set()))) or 'none'})")
    with open(os.path.join(study_dir, "results", prop["try"] + ".cmd")) as fh:
        cmd = fh.read()
    pairs = re.findall(r"\b(" + "|".join(measures.fact_names(kind)) + r")[:=]([a-z0-9_]+)\b", cmd)
    named = None
    try:
        named = measures.parse_kind(" & ".join(f"{n_}:{v_}" for n_, v_ in pairs), kind) if pairs else None
    except ValueError:
        pass
    if pairs and not (named == k or (named is None and set(k) <= set(pairs))):
        problems.append(f"{prop['try']} names the kind {' & '.join(f'{n_}={v_}' for n_, v_ in pairs)} in its saved command, "
                        f"not the proposed {measures.kind_text(k)}: a yes names the try that measured its kind")
    return problems


def _verdict(study, prop, k, rule, value, ok):
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    final_test.record(f"| {when} | {study} | {prop['try']} (referee: {measures.kind_text(k)}) | uplift_pct | ALL | {rule['pass if']} "
                      f"| {value} | {'PASS' if ok else 'FAIL'} |", study)

if __name__ == "__main__":
    main()
