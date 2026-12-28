#!/usr/bin/env python3
"""Paper trading: the decision rule run on hours as they arrive, every decision written before its outcome exists, in a
ledger no one can rewrite.

usage: python3 tools/paper.py work/<study> run_NNN --feed <folder>     one step: decide the newest hour, settle what is due
       python3 tools/paper.py work/<study> --check                       the ledger's chain and order, PASS/FAIL
       python3 tools/paper.py work/<study> --report                      the paper months' bars (tools/trade.py's)
       python3 tools/paper.py <feed folder> --admit                      the owner's word that a feed, as it stands, was published
The feed grows only through paper.publish(feed, table, text) (or a writer that takes the feed's .LOCK exclusively and
updates its manifest the same way): a step refuses a feed changed any other way, and voids itself if one changes under it.
why: book chapter 45
When 888 trading programs on one platform were followed after their backtests, the backtest's quality told almost
nothing about how they did next, and the more backtest days a developer had run on a program (all its backtests
counted), the wider the gap (Wiecki and others). So a rule is run on paper before any money moves: on hours that did not
exist when it was written. The feed is a folder of hourly tables (prices_<month>.csv, readings_<month>.csv, and
venueb_<month>.csv for a second exchange) that grows an hour at a time through publish(). Its writers in this lab:
tools/gameday.py, which publishes the made-up outages of book Part 8 hour by hour, and the tests. No live feed exists
yet: the Part 4 recorder writes Arrow and Parquet files, and no program turns them into this feed; tools/simulator.py's
fresh months are whole months for measuring a try's true skill, not a feed that grows (review B2, item 5). Each step:
  1. every sharp drop at the newest hour in the feed is decided now: the try's model (results/run_NNN.cmd), trained on
     the complete months before, forecasts it; tools/trade.py's rule takes it or not; the reason is written;
  2. a drop at an older hour that was never decided is written as MISSED, never decided late;
  3. every taken trade whose exit hour is now in the feed is settled with tools/trade.py's costs and stop.
Each line of paper/LEDGER.jsonl carries the fingerprint of the line before it; --check walks the chain and the order
(a decision at its own hour, a settlement after its decision and not before its exit hour). Nothing is ever rewritten.
A ledger is one try at one set of trading settings: every decision records the settings it was made with (drop_pct,
min_expected_pct, fee_pct, half_spread_pct, stop_slip_pct, stop_sigmas, and on a research ledger trade_usd); a step
given settings other than the ledger's first decision's decides nothing: each drop of its hour (found with the ledger's own
drop_pct, its readings come or not) is written missed, with the settings that differ as the reason, what is due is settled with what each decision recorded, and the command exits
1; --check fails a decision whose settings differ (review B2, item 4: before, a later step decided with whatever
settings it was given). New settings are a new paper try, in a new ledger.
Two guards of book chapter 57 (book Part 8):
  HALT  while the file ops/HALT exists (the owner's switch; no agent may write or delete it), a step makes no decision:
        it writes a halt line once, the hour's drops as missed (reason: halted), its tick, and keeps settling what is
        due; a resume line when the file is gone. Every step reads the file anew, so a restart does not lift it, and reads it
        again at each decision, so a HALT set while a forecast runs stops that decision.
  trust a feed with a second exchange's table (venueb_*.csv: time, coin, price; even before its first row) is checked
        before any decision: a drop is decided only when the price at its hour and at the hour before each carry a source
        time (the prices' src_time column) no later than their hour and no older than fresh_minutes, not below their own low, and confirmed by the second exchange within venue_gap_pct
        (ops/running/settings.toml [paper], or the trade settings given); otherwise the drop gets an untrusted line
        with the reason, never a decision. A trade whose exit value fails the same check is written unsettled. A gap
        stays a gap: no price is ever filled.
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
import fcntl
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(_TOOLFILE))
if __name__ == "__main__":      # run as a script: limits.py's `import paper` must reach this module, not a second copy whose
    sys.modules["paper"] = sys.modules[__name__]    # own _DEFER is empty and would certify an account order mid-step (review C #1)
import limits  # noqa: E402
import measures  # noqa: E402
import team  # noqa: E402
import trade  # noqa: E402

LAB = os.path.realpath(team.ROOT)
HALT = os.path.join(LAB, "ops", "HALT")          # the owner's switch (book chapter 57)


def trust_limits(st):
    """{fresh_minutes, venue_gap_pct}: the trade settings' when given, else the running system's settings
    (ops/running/settings.toml [paper]), else 90 and 1.0."""
    run = {}
    try:
        import tomllib
        with open(os.path.join(LAB, "ops", "running", "settings.toml"), "rb") as fh:
            run = tomllib.load(fh).get("paper", {})
    except (OSError, ValueError):
        run = {}
    return {k: float(st.get(k, run.get(k, d))) for k, d in (("fresh_minutes", 90.0), ("venue_gap_pct", 1.0))}


def value_ok(pa, vb, coin, t, lim):
    """(trusted?, why not, age in minutes, gap to the second exchange in %) of the price of `coin` at hour t."""
    row = pa.get((coin, t))
    price = measures.number(row.get("price")) if row else None
    if price is None:
        return False, "no price", None, None
    low = measures.number(row.get("low"))
    if low is not None and low > price:
        return False, f"contradicted: price {price} below its own low {low}", None, None
    src = (row.get("src_time") or "").strip()
    if not src:          # a value of unknown age is not trusted (review C #10: a blank time passed)
        return False, "the value's time is not known (no src_time)", None, None
    try:
        age = (dt.datetime.fromisoformat(t) - dt.datetime.fromisoformat(src)).total_seconds() / 60
    except (ValueError, TypeError):
        return False, f"the value's time cannot be read ({src})", None, None
    if age < 0:          # seen after the hour it stands for: the future, never read as fresh (review C #10)
        return False, f"the value's time {src} is after its hour {t}", None, None
    if age > lim["fresh_minutes"]:
        return False, f"value {age:.0f} minutes old (limit {lim['fresh_minutes']:.0f})", age, None
    b = vb.get((coin, t))
    if b is None or b <= 0:
        return False, "not confirmed: no price on the second exchange", age, None
    gap = abs(price / b - 1) * 100
    if gap > lim["venue_gap_pct"]:
        return False, f"second exchange {gap:.2f}% away (limit {lim['venue_gap_pct']:.2f}%)", age, gap
    return True, "", age, gap


RULE_KEYS = ("min_expected_pct", "fee_pct", "half_spread_pct", "stop_slip_pct", "stop_sigmas")


def rule_settings(st, drop_pct, account):
    """The trading settings a decision is made with, recorded on its line. trade_usd is every trade's size on a research
    ledger; an account sizes each order by the owner's limits instead, so it is left out there."""
    out = {"drop_pct": float(drop_pct), **{k: float(st[k]) for k in RULE_KEYS}}
    if not account:
        out["trade_usd"] = float(st["trade_usd"])
    return out


def first_settings(lines):
    """The settings of the ledger's first decision that records them, or None (no decision yet, or a ledger begun before
    decisions recorded their settings: it is bound from its first decision that does)."""
    return next((l["settings"] for l in lines if l.get("type") == "decide" and "settings" in l), None)


def ledger_path(study):
    return os.path.join(study, "paper", "LEDGER.jsonl")


def read_ledger(study):
    """The ledger's lines; a line that cannot be read (a write cut short) is kept as an unreadable line, which breaks the
    chain at that point: the check fails there, and the next step removes it if it lies past the certified heads."""
    p = ledger_path(study)
    out = []
    if os.path.isfile(p):
        for raw in open(p):
            try:
                out.append(json.loads(raw))
            except ValueError:
                out.append({"type": "unreadable", "at": "", "raw": raw[:80]})
    return out


_DEFER = []      # set during a step: lines are written, the heads only when the step is complete and its feed checked


def _atomic(path, text):
    """Write a file whole or not at all: a temporary beside it, then one rename."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_heads(study, n, sha):
    """The inside head first, then the outside one, each whole or not at all: a commit cut short leaves the inside head
    ahead of the outside one, never behind it."""
    for hp in (head_path(study), outside_head(study)):
        _atomic(hp, json.dumps({"n": n, "sha": sha}))


def _head(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


def drop_uncommitted(study):
    """Bring the ledger back to its certified state before a step. A commit cut short leaves the inside head ahead of the
    outside one (they are written in that order): the outside head is brought forward to it. Lines past both heads were
    written by a step that never completed (or whose feed changed): never certified, they are removed. Nothing is done
    when a head cannot be read, when the inside head is behind the outside one, or when the ledger does not reach a head
    line for line: those are a restored copy or an edit, which the check refuses and which are never repaired."""
    lines = read_ledger(study)
    hin, hout = _head(head_path(study)), _head(outside_head(study))
    if hin == {"n": 0, "sha": "start"} and not os.path.exists(outside_head(study)) and not lines:
        _atomic(outside_head(study), json.dumps(hin))      # a new ledger's first commit cut short: nothing was certified yet
        return
    if hin is None or hout is None or hin["n"] < hout["n"]:
        return
    if not all(len(lines) >= h["n"] and (h["n"] == 0 or lines[h["n"] - 1].get("sha") == h["sha"]) for h in (hin, hout)):
        return
    if hin != hout:
        _atomic(outside_head(study), json.dumps(hin))
        print("note: a commit cut short between the two heads was completed", file=sys.stderr)
    if len(lines) > hin["n"]:
        _atomic(ledger_path(study), "".join(json.dumps(l, sort_keys=True) + "\n" for l in lines[:hin["n"]]))
        print(f"note: {len(lines) - hin['n']} line(s) of a step that did not complete were removed (never certified)", file=sys.stderr)


def append(study, body):
    lines = read_ledger(study)
    prev = lines[-1]["sha"] if lines else "start"
    body = dict(body, n=len(lines) + 1, prev=prev)
    body["sha"] = hashlib.sha256((prev + json.dumps({k: v for k, v in body.items() if k != "sha"}, sort_keys=True)).encode()).hexdigest()
    os.makedirs(os.path.dirname(ledger_path(study)), exist_ok=True)
    with open(ledger_path(study), "a") as fh:
        fh.write(json.dumps(body, sort_keys=True) + "\n")
    if not _DEFER:          # outside a step (and in tests that build a ledger by hand), each line is its own commit
        write_heads(study, body["n"], body["sha"])
    return body


def head_path(study):
    return os.path.join(study, "paper", "HEAD.json")


def outside_head(study):
    """A copy of the head outside the study's folder (the project's docs/paper_heads/): restoring an old copy of the
    study's paper folder, ledger and head together, shows against it."""
    real = os.path.realpath(study)
    key = hashlib.sha256(real.encode()).hexdigest()[:16]
    home = os.path.join(LAB, "docs", "paper_heads") if real.startswith(LAB + os.sep) else os.path.join(os.path.dirname(real), ".paper_heads")
    return os.path.join(home, key + ".json")


def verify_head(study):
    """Refuse to extend or report a ledger that fails any check: its chain, its kept head, its order."""
    snap = read_ledger(study)          # one read: what is checked is what is returned
    hs = [_head(h) for h in (head_path(study), outside_head(study)) if os.path.isfile(h)]
    if not snap and (not hs or (len(hs) == 2 and all(h and h.get("n") == 0 for h in hs))):
        return
    lines, fails = problems(study, snap)
    if fails:
        sys.exit("REFUSED: the ledger fails its check (" + fails[0] + "): nothing is added to it or reported from it")
    return lines


def problems(study, snap=None):
    """Every way the ledger fails: its chain, its kept head, the order of decisions and settlements."""
    lines, prev, fails, decided, settled, ticked, runs = (read_ledger(study) if snap is None else snap), "start", [], {}, set(), set(), set()
    bound_try = (None, None)
    bound_rule = None          # the trading settings of the ledger's first decision that records them
    halted = False
    account = bool(lines) and lines[0].get("account") is True     # an account ledger (book Part 8): every take passed limits.py
    if not lines:
        fails.append("the ledger is empty or missing")
    head = _head(head_path(study))
    for i, l in enumerate(lines, 1):
        body = {k: v for k, v in l.items() if k != "sha"}
        sha = hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()
        if l.get("prev") != prev or l.get("sha") != sha or l.get("n") != i:
            fails.append(f"line {i}: the chain is broken (a line was edited, removed or added out of turn)")
            break
        key = (l.get("subject"), l.get("when"))
        if i > 1 and l["at"] < lines[i - 2]["at"]:
            fails.append(f"line {i}: written at {l['at']}, before the line before it ({lines[i - 2]['at']}): the ledger only moves forward")
        if l["type"] == "decide" and l["at"] != l["when"]:
            fails.append(f"line {i}: {key} was decided at {l['at']}, not at its own hour")
        if i == 1 and (l["type"] != "start" or not isinstance(l.get("run"), str) or not re.fullmatch(r"run_\d{3}", l.get("run", ""))
                       or not re.fullmatch(r"[0-9a-f]{16}", str(l.get("cmd_sha")))):
            fails.append("line 1: the ledger does not name its try (a start line with its run and command fingerprint): it cannot be one try's paper record")
        if i == 1 and l["type"] == "start":
            bound_try = (l.get("run"), l.get("cmd_sha"))
        if l["type"] == "decide" and (l.get("run"), l.get("cmd_sha")) != bound_try:
            fails.append(f"line {i}: a decision that does not name the ledger's try ({bound_try[0]})")
        if l["type"] == "decide" and bound_rule is None and "settings" in l:
            bound_rule = l["settings"]
        elif l["type"] == "decide" and bound_rule is not None and l.get("settings") != bound_rule:
            fails.append(f"line {i}: {key} decided with other trading settings than the ledger's first decision "
                         f"({l.get('settings')}, not {bound_rule}): one ledger is one try at one set of settings")
        if l["type"] == "void":
            fails.append(f"line {i}: void: {l.get('reason')}")
        if l["type"] == "start" and i != 1:
            fails.append(f"line {i}: a second start: the ledger names its try once, on its first line")
        if l["type"] in ("start", "decide") and l.get("run") is not None:
            runs.add((l.get("run"), l.get("cmd_sha")))
            if len(runs) > 1:
                fails.append(f"line {i}: a second try ({l.get('run')}) in a ledger that is one try's paper record")
        if l["type"] in ("halt", "resume"):
            halted = l["type"] == "halt"
        if l["type"] == "decide" and halted:
            fails.append(f"line {i}: {key} decided while the desk was halted")
        if l["type"] == "decide" and l["at"] in ticked:
            fails.append(f"line {i}: {key} decided at {l['at']}, an hour already processed (ticked)")
        if l["type"] == "tick":
            if l["at"] in ticked:
                fails.append(f"line {i}: the hour {l['at']} processed twice")
            ticked.add(l["at"])
        if l["type"] == "decide":
            decided[key] = l
        if l["type"] == "decide" and l.get("take") == "yes" and account and not (isinstance(l.get("order"), dict) and l["order"]):
            fails.append(f"line {i}: {key} taken for the account without the limits' check (no order record): not a pre-trade check")
        if l["type"] in ("settle", "unsettled"):
            if key not in decided or decided[key].get("take") != "yes":
                fails.append(f"line {i}: {key} settled without a decision to take it")
            elif key in settled:
                fails.append(f"line {i}: {key} settled twice")
            elif l["type"] == "settle" and l.get("exit") != measures.hour_after(l["when"]):
                fails.append(f"line {i}: {key} settled at an exit that is not exactly the next hour ({l.get('exit')})")
            elif l["at"] < measures.hour_after(l["when"]):
                fails.append(f"line {i}: {key} settled at {l['at']}, before its exit hour")
            settled.add(key)
        prev = l["sha"]
    if lines and (head is None or head.get("n") != len(lines) or head.get("sha") != lines[-1].get("sha")):
        fails.append("the ledger does not end where its head says: lines were lost or the head was changed")
    out = _head(outside_head(study))
    if lines and (out is None or out.get("n") != len(lines) or out.get("sha") != lines[-1].get("sha")):
        fails.append("the ledger does not end where the head kept outside the study says: an older copy was restored")
    return lines, fails


def check(study):
    lines, fails = problems(study)
    for f in fails:
        print("FAIL  " + f)
    print(f"{len(lines)} ledger lines; " + ("PASS  the chain holds, every decision at its own hour" if not fails else f"{len(fails)} problem(s)"))
    return not fails


def forecast_replay(model, feed, hour_cases, drop_pct, study=None):
    """The saved model, run exactly as the walk runs it: fitted once on the cases whose outcome was known before the
    month, then sent the month's drops one hour at a time up to and including this hour; its answers for this hour's
    cases, all from one fit (tools/walk_forward.py serve_model; the walk refuses a model whose fit is not repeatable)."""
    import shutil
    import walk_forward
    prices, readings = measures.read_rows([feed], "prices"), measures.read_rows([feed], "readings")
    t, month = hour_cases[0]["when"], hour_cases[0]["month"]
    start = month + "-01T00:00:00"
    cases = measures.forecast_cases_rows("market", prices, readings, {"drop_pct": drop_pct})
    train = [c for c in cases if c["month"] < month and c["known"] < start]
    upto = [c for c in measures.entry_cases(prices, readings, drop_pct, {month}) if c["when"] <= t]
    # the readings the walk leaves out of this month as made from the next hour, by the walk's own function: paper and the
    # walk send the same columns for the same month (review C round 2 #9)
    held = walk_forward.held_back_readings("market", cases, start)
    hours = {}
    for r in walk_forward.case_rows(upto, "market", walk_forward.schema(train, "market", held)):
        hours.setdefault(r["when"], []).append(r)
    d = tempfile.mkdtemp(prefix="paper_")
    try:
        os.makedirs(os.path.join(d, "in"))
        tp = os.path.join(d, "in", "train.csv")
        walk_forward.write_cases(tp, train, "market", True, held)
        got, problem = walk_forward.serve_model(model, tp, [hours[h] for h in sorted(hours)], "market", study_dir=study, blocked=[feed])
        if problem:
            sys.exit(f"REFUSED: the model failed: {problem}")
        return {(c["subject"], c["when"]): got[(c["subject"], c["when"])] for c in hour_cases}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def step(study, run_id, feed, forecaster=None, st=None, drop_pct=None):
    """One step, with the study's lock held from its first read to its last write: two steps never interleave."""
    os.makedirs(os.path.join(study, "paper"), exist_ok=True)
    with open(os.path.join(study, "paper", "LOCK"), "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:      # the feed's own lock, shared, from the first read to the last write: publish() waits for the step
            fl = open(os.path.join(feed, ".LOCK"), "a")
        except OSError:
            sys.exit(f"REFUSED: the feed's lock ({os.path.join(feed, '.LOCK')}) cannot be taken: without it an hour could be "
                     "published while a decision is written, so no step runs")
        with fl:
            fcntl.flock(fl, fcntl.LOCK_SH)
            if not published(feed):
                sys.exit("REFUSED: the feed is not as paper.publish last left it (no manifest, or a table changed around the "
                         "lock): paper runs only on a feed published through publish() (or admitted by the owner: --admit)")
            if not read_ledger(study) and not any(os.path.isfile(h) for h in (head_path(study), outside_head(study))):
                write_heads(study, 0, "start")      # a new ledger: its heads first, at nothing, so an unfinished first step is seen
            drop_uncommitted(study)
            _DEFER.append(1)
            try:
                out = _step(study, run_id, feed, forecaster, st, drop_pct)
            finally:
                _DEFER.clear()
            if not published(feed):     # checked after the step's last line: its lines are never certified
                sys.exit("REFUSED: the feed changed outside publish() during the step: its lines are left uncertified "
                         "(the check fails until the next step removes them)")
            lines = read_ledger(study)
            if lines:
                write_heads(study, len(lines), lines[-1]["sha"])     # the step's commit
            return out


MANIFEST = ".MANIFEST.json"


def feed_state(feed):
    """{file: sha256} of the feed's tables as they are now."""
    out = {}
    for f in sorted(os.listdir(feed)):
        if f.endswith(".csv"):
            with open(os.path.join(feed, f), "rb") as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


def feed_seen(feed):
    """What a step saw of the feed, so that it can be checked again years later from the grown tables: the number of data
    rows of each table as they stand now (tables only grow, through publish()) and the fingerprint of those rows. Written
    into each decide line (found by the book's review: the manifest vouches only for the tables as they stand at the end)."""
    rows = {}
    for f in sorted(os.listdir(feed)):
        if f.endswith(".csv"):
            with open(os.path.join(feed, f), "rb") as fh:
                rows[f] = max(0, sum(1 for _ in fh) - 1)
    return {"sha": seen_sha({f: os.path.join(feed, f) for f in rows}, rows), "rows": rows}


def seen_sha(paths, rows):
    """sha256 (16 hex) of the first rows[f] data rows of each table, header included, in the order of their names."""
    h = hashlib.sha256()
    for f in sorted(rows):
        with open(paths[f], "rb") as fh:
            data = fh.read().split(b"\n")
        h.update(f.encode() + b"\n" + b"\n".join(data[:1 + rows[f]]) + b"\n")
    return h.hexdigest()[:16]


def published(feed):
    """True when the feed is exactly as paper.publish (or admit) last left it: nothing written around the lock."""
    p = os.path.join(feed, MANIFEST)
    return os.path.isfile(p) and json.load(open(p)).get("files") == feed_state(feed)


def _locked_ex(feed):
    try:
        fl = open(os.path.join(feed, ".LOCK"), "a")
    except OSError:
        sys.exit(f"REFUSED: the feed's lock ({os.path.join(feed, '.LOCK')}) cannot be taken")
    fcntl.flock(fl, fcntl.LOCK_EX)
    return fl


def admit(feed):
    """The owner's word that the feed's tables as they stand were published: their fingerprints are written to the
    manifest, under the feed's lock. Every later change goes through publish()."""
    with _locked_ex(feed):
        json.dump({"files": feed_state(feed)}, open(os.path.join(feed, MANIFEST), "w"))


def publish(feed, name, text):
    """The feed's one way in: append text to a table under the feed's lock, exclusive, and record the tables' new
    fingerprints, so a table changed any other way is seen (paper refuses the feed, or voids the step it changed under)."""
    with _locked_ex(feed):
        if not published(feed):
            sys.exit("REFUSED: the feed was changed outside publish() since it was last published: nothing is added")
        with open(os.path.join(feed, name), "a") as fh:
            fh.write(text)
        json.dump({"files": feed_state(feed)}, open(os.path.join(feed, MANIFEST), "w"))


def still(feed, newest):
    """Refuse to write a decision if the feed has moved past its hour (a writer that did not wait for the lock)."""
    if not published(feed) or max(r["time"] for r in measures.read_rows([feed], "prices")) > newest:
        sys.exit(f"REFUSED: the feed moved past {newest} while the step ran: nothing more is decided; the next step "
                 "writes the hour's drops as missed")


def _step(study, run_id, feed, forecaster=None, st=None, drop_pct=None):
    """One step of paper trading on the feed as it is now. forecaster(case, earlier cases) -> forecast, or the try's model.
    The rule is the backtest's (tools/trade.py): the study's drop_pct, the configured min_expected_pct, U and D only from
    drops whose outcome was known before the month began. Every decision records what its settlement will use."""
    st = st or trade.settings()
    verify_head(study)
    if drop_pct is None:
        import score
        drop_pct = float(score.settings_of(study).get("drop_pct", 2))
    prices = measures.read_rows([feed], "prices")
    if not prices:
        return
    newest = max(r["time"] for r in prices)
    led0 = read_ledger(study)
    if led0 and newest < max(l["at"] for l in led0):
        sys.exit(f"REFUSED: the feed ends at {newest}, before the ledger's last step ({max(l['at'] for l in led0)}): "
                 "an older feed cannot add decisions")
    cmd_p = os.path.join(study, "results", run_id + ".cmd")
    cmd_raw = open(cmd_p, "rb").read() if os.path.isfile(cmd_p) else None     # one snapshot: checked, fingerprinted and run
    if cmd_raw is None:
        sys.exit(f"REFUSED: {run_id}.cmd is missing: a paper ledger is the record of a saved try, named by its command's fingerprint")
    if forecaster is None:
        saved = cmd_raw.decode().split() if cmd_raw is not None else []
        rel = os.path.relpath(study, LAB)
        if saved[:4] != ["python3", "tools/walk_forward.py", rel, run_id] or len(saved) < 6 or saved[4] != "--":
            sys.exit(f"REFUSED: {run_id}.cmd is missing or is not this study's walk-forward try (python3 tools/walk_forward.py {rel} {run_id} -- ...)")
        # the model the try's walk scored, and no other: with the walk's record (results/run_NNN_model.sha256, written
        # since 4 Dec 2026), a model file changed since the walk stops every step (review C, as trade.py, finding 5)
        if os.path.isfile(os.path.join(study, "results", run_id + "_model.sha256")):
            import walk_forward
            why = walk_forward.model_changed(study, run_id, saved[5:])
            if why:
                sys.exit(f"REFUSED: {why}")
    tried = {"run": run_id, "cmd_sha": hashlib.sha256(cmd_raw).hexdigest()[:16] if cmd_raw is not None else "none"}
    bound = [l for l in led0 if l["type"] == "start"]
    acct = limits.account_ops(study)          # the account this study trades for (book Part 8), or None (research)
    lconf = limits.load(acct)[0] if acct else None
    rule = rule_settings(st, drop_pct, acct)  # what this step would decide with, held to the ledger's first decision
    bound_rule = first_settings(led0)
    other_rule, refused = None, None
    if bound_rule is not None and rule != bound_rule:
        other_rule = ("other trading settings than the ledger's first decision (" + ", ".join(
            f"{k} {bound_rule.get(k)} -> {rule.get(k)}" for k in sorted(set(rule) | set(bound_rule)) if rule.get(k) != bound_rule.get(k))
            + "): one ledger is one try at one set of settings; new settings are a new paper try, in a new ledger")
    # the drops are the ledger's own: on other settings they are found with its drop_pct, so a changed threshold never
    # hides one from the missed lines and the refusal (review C #12)
    cand_pct = float(bound_rule.get("drop_pct", drop_pct)) if other_rule else drop_pct
    if not led0:
        append(study, {"type": "start", "at": newest, **tried, **({"account": True} if acct else {})})     # one saved try, for good
    elif acct and led0[0].get("account") is not True:
        sys.exit("REFUSED: this ledger lies in the account's folder but was not started as an account ledger: its takes were "
                 "never checked by the owner's limits, so it cannot continue as one")
    elif not bound or {k: bound[0].get(k) for k in tried} != tried:
        sys.exit(f"REFUSED: this ledger is the paper record of {bound[0].get('run') if bound else 'an unnamed try'} "
                 f"(command {bound[0].get('cmd_sha') if bound else '?'}), not of {run_id} as saved now: one ledger, one try")
    done_hour = max((l["at"] for l in led0 if l["type"] == "tick"), default="")
    deciding = newest > done_hour        # an hour already processed is never decided again (late readings make misses)
    readings = measures.read_rows([feed], "readings")
    cases = measures.forecast_cases_rows("market", prices, readings, {"drop_pct": drop_pct})
    led = read_ledger(study)
    done = {(l["subject"], l["when"]) for l in led if l["type"] in ("decide", "missed", "untrusted", "refused")}
    settled = {(l["subject"], l["when"]) for l in led if l["type"] in ("settle", "unsettled")}
    pidx = trade.price_index(prices)
    sig = trade.usual_moves(pidx)
    newest_cases = drops_at(prices, readings, newest, cand_pct)
    if other_rule:      # nothing is decided: every drop of the hour, its readings come or not, is written missed with the
        # reason and the command exits 1 (review C round 2 #7: a drop whose readings were missing got no line and no failure)
        newest_cases = [{"subject": c, "when": t} for c, t in all_drops(prices, cand_pct) if t == newest]
    vb_rows = measures.read_rows([feed], "venueb")
    # a feed with a second exchange's table is checked before any decision, even while the table has no rows (review C #10)
    gate = trust_limits(st) if glob.glob(os.path.join(feed, "venueb_*.csv")) else None
    pa = {(r["coin"], r["time"]): r for r in prices}
    vb = {(r["coin"], r["time"]): measures.number(r.get("price")) for r in vb_rows}
    if forecaster is None:
        model = saved[5:]
        batch = {}

        def forecaster(c, earlier):           # one fit answers the whole hour, as in the walk
            if (c["subject"], c["when"]) not in batch:
                todo = [x for x in newest_cases if (x["subject"], x["when"]) not in done]
                batch.update(forecast_replay(model, feed, todo or [c], drop_pct, study))
            return batch[(c["subject"], c["when"])]
    def settle_due():
        # 3. settle trades whose exit hour has arrived, with what the decision recorded (never recomputed from today's feed)
        for l in read_ledger(study):
            if l["type"] != "decide":
                continue
            key = (l["subject"], l["when"])
            if l.get("take") == "yes" and key not in settled:
                t1 = measures.hour_after(l["when"])
                d = pidx[l["subject"]][1] if l["subject"] in pidx else {}    # a feed without the coin: its exit is missing
                if t1 > newest:
                    continue
                p1, low1 = d.get(t1, (None, None))
                if gate is not None and p1 is not None:
                    okx, whyx, _, _ = value_ok(pa, vb, l["subject"], t1, gate)
                    if not okx and newest == t1 and (l["subject"], t1) not in vb:
                        continue        # the second exchange's row for the exit hour may still be coming
                    if not okx:
                        append(study, {"type": "unsettled", "at": newest, "subject": l["subject"], "when": l["when"],
                                       "reason": f"the exit value is not trusted: {whyx}"})
                        settled.add(key)
                        continue
                if (p1 is None or low1 is None) and newest == t1:
                    continue        # the exit hour's row may still be completing: wait, never settle on part of it
                if p1 is None or low1 is None or not (math.isfinite(p1) and math.isfinite(low1)):   # never settled at a later price or a missing low
                    append(study, {"type": "unsettled", "at": newest, "subject": l["subject"], "when": l["when"],
                                   "reason": "no price at exactly the next hour, or no low for it"})
                else:
                    net, dist, hit = trade.fill(l["entry_price"], l["sigma"], p1, low1, l["costs"])
                    append(study, {"type": "settle", "at": newest, "exit": t1, "subject": l["subject"], "when": l["when"],
                                   "stopped": "yes" if hit else "no", "net_pct": round(100 * net, 4),
                                   "net_usd": round(net * l["costs"]["trade_usd"], 2), "trade_usd": l["costs"]["trade_usd"],
                                   "worst_known_pct": trade.bound_pct(dist, l["costs"])})
                settled.add(key)

    if acct:
        settle_due()       # the account settles what is due first: its positions and equity are as of this hour
        # a fall of max_fall_pct from the peak sets the account's HALT, after every settlement: a late one written on a
        # retry of an hour already processed included (review C round 2 #6)
        limits.peak_guard(acct, lconf, newest)

    def halt_now():
        return next((h for h in ([HALT] + ([os.path.join(acct, "HALT")] if acct else [])) if os.path.exists(h)), None)

    def write_halt(hf):
        try:
            with open(hf) as fh:
                why = fh.read().strip()[:200]
        except OSError:
            why = ""
        append(study, {"type": "halt", "at": newest, "reason": why or "ops/HALT is set"})
    halt_file = halt_now()
    halted = halt_file is not None
    was = next((l["type"] for l in reversed(led) if l["type"] in ("halt", "resume")), "resume")
    if halted and was != "halt":
        write_halt(halt_file)
    elif not halted and was == "halt":
        append(study, {"type": "resume", "at": newest})

    def halted_at_decision(c):
        """The owner's switch read again at the moment of a decision: HALT set while the step ran (a long forecast) stops
        this decision and the rest of the hour's (review C #9). True when the drop was written missed (halted)."""
        nonlocal halted
        if not halted and (hf := halt_now()):
            write_halt(hf)
            halted = True
        if halted:
            append(study, {"type": "missed", "at": newest, "subject": c["subject"], "when": c["when"], "reason": "halted"})
            done.add((c["subject"], c["when"]))
        return halted
    # 2. older drops never decided are missed, never decided late
    for c in all_drops(prices, cand_pct):          # every drop as it was known at its own hour, outcome or not
        if c not in done and c[1] < newest:
            append(study, {"type": "missed", "at": newest, "subject": c[0], "when": c[1]})
            done.add(c)
    # 1. decide the newest hour's drops, once: an hour already processed is not decided again
    feed_saw = None      # what this step saw of the feed, written into each decision it takes or declines on a forecast
    #                      (not `seen`, which holds what the trust gate measured for one decision: test JR12)
    for c in (newest_cases if deciding else []):
        if (c["subject"], c["when"]) in done:
            continue
        if halted_at_decision(c):
            continue
        if other_rule:          # never decided with other settings: missed, with the reason (review B2, item 4)
            append(study, {"type": "missed", "at": newest, "subject": c["subject"], "when": c["when"], "reason": other_rule})
            done.add((c["subject"], c["when"]))
            refused = other_rule
            continue
        seen = {}
        if gate is not None:
            checks = [value_ok(pa, vb, c["subject"], h, gate) for h in (measures.hour_before(c["when"]), c["when"])]
            bad = [w for ok_, w, _, _ in checks if not ok_]
            if bad:
                append(study, {"type": "untrusted", "at": newest, "subject": c["subject"], "when": c["when"],
                               "reason": "; ".join(bad)})
                done.add((c["subject"], c["when"]))
                continue
            seen = {"value_age_min": None if checks[1][2] is None else round(checks[1][2], 1),
                    "venue_gap_pct": round(max(x[3] for x in checks), 3)}
        start = c["month"] + "-01T00:00:00"
        earlier = [x for x in cases if x["month"] < c["month"] and x["known"] < start]
        ud = rule_inputs(earlier, pidx, sig, st, start)
        sigma = sig.get((c["subject"], c["month"]))
        if ud is None or not earlier or sigma is None:
            still(feed, newest)
            append(study, {"type": "decide", "at": newest, "subject": c["subject"], "when": c["when"], "take": "no",
                           "reason": "not enough earlier months to learn from", "settings": rule, **tried, **seen})
            continue
        f = forecaster(c, earlier)
        import walk_forward
        if not walk_forward.valid_forecast("market", f):
            sys.exit(f"REFUSED: the forecast for {(c['subject'], c['when'])} is {f!r}: a chance must be a number from 0 to 1")
        still(feed, newest)
        if halted_at_decision(c):          # HALT set while the forecast ran: no decision (review C #9)
            continue
        u, dn = ud
        exp_ = f * u + (1 - f) * dn
        facts = ", ".join(f"{k}={v}" for k, v in sorted(c["facts"].items()) if k in measures.MARKET_FACTS)
        take = exp_ > st.get("min_expected_pct", 0.0) / 100
        feed_saw = feed_saw or feed_seen(feed)
        body = {"forecast": round(f, 6), "feed_seen": feed_saw, "reason": f"forecast {f:.3f}; expected {100 * exp_:+.3f}% after costs; {facts}",
                "entry_price": pidx[c["subject"]][1][c["when"]][0], "sigma": sigma,
                "costs": {k: st[k] for k in ("fee_pct", "half_spread_pct", "stop_slip_pct", "stop_sigmas", "trade_usd")},
                "settings": rule, **seen}
        if acct and take:      # an order of the account: checked by the owner's limits before its line is written
            wk = trade.bound_pct(1 - math.exp(-st["stop_sigmas"] * sigma), st)
            strategy = os.path.basename(os.path.realpath(study))
            z = limits.sizing(acct, lconf, strategy, newest) if lconf else None      # what the account holds now, the ladder's risk
            size = limits.size_for(lconf, wk, z["equity_usd"], z["risk_pct"]) if lconf else 0.0
            body["costs"]["trade_usd"] = size
            limits.submit(acct, study, {"strategy": strategy, "coin": c["subject"],
                                        "when": c["when"], "side": "buy", "price": body["entry_price"],
                                        "last_price": pidx[c["subject"]][1][newest][0], "stop_sigmas": st["stop_sigmas"],
                                        "sigma": sigma, "worst_known_pct": wk, "size_usd": size, "decision": body}, tried, newest)
            continue
        append(study, {"type": "decide", "at": newest, "subject": c["subject"], "when": c["when"], **tried,
                       "take": "yes" if take else "no", **body})
    if not acct:
        settle_due()       # research ledgers settle after deciding, as in Part 6
    if deciding:
        append(study, {"type": "tick", "at": newest})      # the hour processed, kept even when nothing happened in it
    return refused         # a drop written missed for other settings: the command exits 1 with it (main)


def all_drops(prices, drop_pct):
    """[(coin, time)] of every sharp drop in the feed, each known at its own hour (the move from exactly the hour before)."""
    by = {}
    for r in prices:
        v = measures.number(r["price"])
        if v is not None:                      # the walk's rule: a blank or non-number price is no price
            by.setdefault(r["coin"], {})[r["time"]] = v
    out = []
    for c, d in sorted(by.items()):
        for t in sorted(d):
            b = measures.hour_before(t)
            if b in d and d[t] < d[b] * (1 - drop_pct / 100):
                out.append((c, t))
    return out


def drops_at(prices, readings, t, drop_pct=2.0):
    """The sharp drops at hour t, known at t: the move from exactly the hour before."""
    by = {}
    for r in prices:
        v = measures.number(r["price"])
        if v is not None:                      # the walk's rule: a blank or non-number price is no price
            by.setdefault(r["coin"], {})[r["time"]] = v
    facts = {(r["time"], r["coin"]): r for r in readings}
    out = []
    before_t = measures.hour_before(t)
    for c, d in sorted(by.items()):
        if t in d and before_t in d and d[t] < d[before_t] * (1 - drop_pct / 100) and (t, c) in facts:
            out.append({"subject": c, "when": t, "month": t[:7], "facts": facts[(t, c)], "outcome": None, "usual": None})
    return out


def rule_inputs(earlier, pidx, sig, st, start):
    """U and D from earlier drops whose exit was known before `start` (the month's first hour), as tools/trade.py."""
    ups, downs = [], []
    for x in earlier:
        r = trade.one_trade(x, pidx, sig.get((x["subject"], x["month"])), st)
        if r is not None and r[3] < start:
            (ups if x["outcome"] == 1 else downs).append(r[0])
    return (sum(ups) / len(ups), sum(downs) / len(downs)) if ups and downs else None


def report(study, st=None):
    st = st or trade.settings()
    led = verify_head(study) or []        # the one snapshot that was verified, never a second read
    rows = [{"subject": l["subject"], "when": l["when"], "month": l["when"][:7], "net_pct": l["net_pct"], "net_usd": l["net_usd"],
             "stopped": l["stopped"], "worst_known_pct": l["worst_known_pct"]} for l in led if l["type"] == "settle"]
    sizes = {l.get("trade_usd") for l in led if l["type"] == "settle"}
    pending = sum(1 for l in led if l["type"] == "decide" and l.get("take") == "yes") - sum(1 for l in led if l["type"] in ("settle", "unsettled"))
    shown = dict(st, trade_usd=sizes.pop() if len(sizes) == 1 else None)     # the size the settled trades were made at, or none
    missed = sum(1 for l in led if l["type"] == "missed")
    unsettled = sum(1 for l in led if l["type"] == "unsettled")
    print(f"settled trades: {len(rows)}; waiting for their exit hour: {pending}; never settled (no exit price or low): "
          f"{unsettled}; missed drops (never decided late): {missed}; the rival is not measured on paper")
    if not rows:
        print("no settled trade yet: nothing to count")
        return {"trades": 0}
    b = trade.bars(rows, None, shown)    # the rival is not measured on paper: shown as such, never as zero
    trade.print_bars(b, shown)
    if shown["trade_usd"] is None and rows:
        print("the trades were made at different sizes: dollars are each trade's own, not on one common size")
    print(f"missed drops (never decided late): {missed}")
    return b


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    study = os.path.realpath(a[0])
    if "--admit" in a:          # the owner's word that a feed folder, as it stands, was published
        admit(a[0])
        print(f"admitted: {a[0]}")
        return
    if "--check" in a:
        sys.exit(0 if check(study) else 1)
    if "--report" in a:
        report(study)
        return
    if len(a) < 4 or "--feed" not in a:
        sys.exit(__doc__)
    why = step(study, a[1], a[a.index("--feed") + 1])
    if why:          # the step is kept (its drops written missed, what was due settled); the job is seen to fail
        sys.exit("REFUSED: a drop was not decided: " + why)


if __name__ == "__main__":
    main()
