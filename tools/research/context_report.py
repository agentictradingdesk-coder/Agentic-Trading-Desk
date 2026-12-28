#!/usr/bin/env python3
"""What filled each agent's context, request by request, read from the session records.

usage: python3 tools/context_report.py <record file or folder> [...] [--window N]
why: book chapter 3
Every request an agent makes sends its whole context again: the standing instructions, the tool list, every file read
and every result so far. The records hold, for each request, how many tokens it carried (fresh, written to the cache,
read from the cache). Per record this prints:
  requests   model requests in the session
  start      the context of the first request: what the agent carries before it has done anything
  peak       the largest context of any request (and its share of the window, --window, default 200,000)
  processed  the sum of every request's context: what the session actually read, again and again
  cached     the share of that read from the cache (cheaper, and faster)
  output     tokens the model wrote
  compacted  times the session was summarised to make room
  rules      whether the project's rules (AGENTS.md) were in the agent's context from the start, and how many times the
             agent opened the file itself (a fresh copy nobody trusted does not load them: tools/session_rules.py)
  largest    the three biggest tool results, by characters, with the tool that returned them
It reads records only; it never runs anything.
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
import glob
import json
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)


MARK = "## Every session"   # a heading of AGENTS.md: present in the context only if the rules were loaded or passed


def analyse(path):
    seen, ctxs, cached, out, compacts = set(), [], 0, 0, 0
    rules_loaded, rules_reads = False, 0
    calls, results = {}, []
    for line in open(path):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get("type") == "system" and o.get("subtype") in ("compact_boundary", "compaction") or o.get("isCompactSummary"):
            compacts += 1
        if o.get("type") in ("attachment", "api-request-shape") and MARK in line:
            rules_loaded = True
        m = o.get("message")
        if not isinstance(m, dict):
            continue
        if o.get("type") == "assistant" and m.get("usage") and m.get("id") not in seen:
            seen.add(m.get("id"))
            u = m["usage"]
            fresh, cr, cw = (u.get("input_tokens") or 0), (u.get("cache_read_input_tokens") or 0), (u.get("cache_creation_input_tokens") or 0)
            ctxs.append(fresh + cr + cw)
            cached += cr
            out += u.get("output_tokens") or 0
        c = m.get("content")
        if isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    calls[x.get("id")] = x
                elif isinstance(x, dict) and x.get("type") == "tool_result":
                    cc = x.get("content")
                    text = cc if isinstance(cc, str) else json.dumps(cc)
                    results.append((x.get("tool_use_id"), len(text)))
    rules_reads = sum(1 for x in calls.values() if "AGENTS.md" in json.dumps(x.get("input", {})))
    big = []
    for tid, n in sorted(results, key=lambda r: -r[1])[:3]:
        call = calls.get(tid, {})
        name = call.get("name", "?")
        if name == "Bash":
            cmd = " ".join(str(call.get("input", {}).get("command", "")).split())
            name = "Bash: " + cmd[:50]
        elif name == "Read":
            name = "Read: " + str(call.get("input", {}).get("file_path", ""))[-50:]
        big.append((n, name))
    processed = sum(ctxs)
    return {"requests": len(ctxs), "start": ctxs[0] if ctxs else 0, "peak": max(ctxs) if ctxs else 0, "processed": processed,
            "cached": (cached / processed) if processed else 0.0, "output": out, "compacted": compacts, "largest": big,
            "rules": ("in context" if rules_loaded else "NOT in context") + f", opened by the agent {rules_reads} time(s)"}


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    window = 200_000
    if "--window" in args:
        i = args.index("--window")
        window = int(args[i + 1])
        del args[i:i + 2]
    recs = []
    for p in args:
        recs += sorted(glob.glob(os.path.join(p, "**", "*.jsonl"), recursive=True)) if os.path.isdir(p) else [p]
    if not recs:
        sys.exit("no records found (night runs keep them in work/<study>/records/ or ops/records/)")
    tot = {"processed": 0, "output": 0, "cached_tokens": 0}
    for r in recs:
        a = analyse(r)
        name = os.path.basename(r)
        m = re.match(r"(\d{8}T\d{6}Z)_([a-z]+)_", name)
        label = f"{m.group(1)} {m.group(2)}" if m else name[:40]
        print(f"{label}: {a['requests']} requests, start {a['start']:,}, peak {a['peak']:,} ({100 * a['peak'] / window:.0f}% of {window:,}), "
              f"processed {a['processed']:,} ({100 * a['cached']:.0f}% from cache), output {a['output']:,}, compacted {a['compacted']}")
        print(f"    rules: {a['rules']}")
        for n, what in a["largest"]:
            print(f"    largest result: {n:,} characters  {what}")
        tot["processed"] += a["processed"]
        tot["output"] += a["output"]
        tot["cached_tokens"] += a["cached"] * a["processed"]
    if len(recs) > 1:
        share = 100 * tot["cached_tokens"] / tot["processed"] if tot["processed"] else 0
        print(f"\n{len(recs)} records: processed {tot['processed']:,} tokens ({share:.0f}% from cache), output {tot['output']:,}")


if __name__ == "__main__":
    main()
