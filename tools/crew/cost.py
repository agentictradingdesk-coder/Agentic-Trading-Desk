#!/usr/bin/env python3
"""What the crew costs: tokens and minutes per agent, per study and per week, from the night runs' records.

usage: python3 tools/cost.py                 every study's records (work/*/records/*.jsonl)
       python3 tools/cost.py work/<study>    one study
why: book chapter 51
Counts what the model provider reports in each response (input, cache writes, cache reads, output), each response once,
and the minutes from the record's first to its last line. If team.toml has a [cost] table with prices in money per
million tokens (input, cache_write, cache_read, output), it also prints money; the owner keeps those prices current.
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
import glob
import json
import os
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import team  # noqa: E402


def read(path):
    usage, ts = {}, []
    for line in open(path):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("timestamp"):
            ts.append(j["timestamp"])
        m = j.get("message") if isinstance(j.get("message"), dict) else {}
        u = m.get("usage")
        if m.get("id") and isinstance(u, dict):
            usage[m["id"]] = (u.get("input_tokens", 0) or 0, u.get("cache_creation_input_tokens", 0) or 0,
                              u.get("cache_read_input_tokens", 0) or 0, u.get("output_tokens", 0) or 0)
    t = sorted(ts)
    mins = ((datetime.datetime.fromisoformat(t[-1].replace("Z", "+00:00")) - datetime.datetime.fromisoformat(t[0].replace("Z", "+00:00"))).total_seconds() / 60) if len(t) > 1 else 0.0
    return [sum(v[i] for v in usage.values()) for i in range(4)], mins


def main():
    a = sys.argv[1:]
    if len(a) > 1:
        sys.exit(__doc__)
    pattern = os.path.join(os.path.realpath(a[0]), "records", "*.jsonl") if a else os.path.join(LAB, "work", "*", "records", "*.jsonl")
    recs = sorted(glob.glob(pattern))
    if not recs:
        sys.exit("no records (night runs keep them in work/<study>/records/)")
    prices = team.load().get("cost", {})
    rows, tot = [], [0, 0, 0, 0, 0.0]
    print(f"{'record':<48} {'agent':<7} {'input':>9} {'cache w':>9} {'cache r':>11} {'output':>8} {'min':>6}")
    for r in recs:
        (i, cw, cr, o), mins = read(r)
        name = os.path.basename(r); study = os.path.basename(os.path.dirname(os.path.dirname(r)))
        agent = name.split("_")[1] if name.count("_") >= 2 else "?"
        print(f"{study + '/' + name[:24]:<48} {agent:<7} {i:>9,} {cw:>9,} {cr:>11,} {o:>8,} {mins:>6.1f}")
        for k, v in enumerate((i, cw, cr, o, mins)):
            tot[k] += v
    print(f"{'total, ' + str(len(recs)) + ' runs':<48} {'':<7} {tot[0]:>9,} {tot[1]:>9,} {tot[2]:>11,} {tot[3]:>8,} {tot[4]:>6.1f}")
    if all(k in prices for k in ("input", "cache_write", "cache_read", "output")):
        money = (tot[0] * prices["input"] + tot[1] * prices["cache_write"] + tot[2] * prices["cache_read"] + tot[3] * prices["output"]) / 1e6
        print(f"at the owner's prices in team.toml [cost]: {money:.2f} in all, {money / len(recs):.2f} per run")
    else:
        print("no prices in team.toml [cost] (input, cache_write, cache_read, output per million tokens): tokens only")


if __name__ == "__main__":
    main()
