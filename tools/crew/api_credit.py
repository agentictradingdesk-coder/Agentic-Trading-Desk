#!/usr/bin/env python3
"""The crew's runs on the owner's free API credit (card tools/cards/api_credit.md).

usage: python3 tools/api_credit.py spent [--month YYYY-MM]      this month's spending on the key, from the run records
       python3 tools/api_credit.py use [--month YYYY-MM]        "key" or "login <why>": does the next night run go on the key
       python3 tools/api_credit.py settings <file>              add apiKeyHelper to a settings file (tools/start_agent.sh)
       python3 tools/api_credit.py helper                       print the key from the Keychain (Claude Code's apiKeyHelper)
       --security <program> stands in for /usr/bin/security in the tests only.
The owner's step, once: security add-generic-password -a crew -s <team.toml [usage] api_key_keychain> -w
(it asks for the key twice and shows nothing). Nothing in the lab holds the key.
why: the agents use the monthly API credit, so not all usage comes from the account.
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
import re
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import team  # noqa: E402

SECURITY = "/usr/bin/security"
STAMP = re.compile(r"(\d{4})(\d{2})\d{2}T\d{6}Z_")


def usage():
    u = team.load(LAB).get("usage", {})
    return (str(u.get("api_key_keychain", "")).strip(), float(u.get("api_credit_usd", 0) or 0),
            float(u.get("api_credit_stop_usd", 0) or 0))


CACHE = os.path.join(LAB, "ops", "api_credit", "records.json")   # per record: size, mtime, on the key, cost (kept records never change)


def read_record(p):
    """(on_key, cost) of one run record. A line that is not JSON raises ValueError."""
    on_key, cost = False, None
    with open(p, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"{os.path.relpath(p, LAB)} line {n} is not JSON: {e}") from e
            if r.get("type") == "api-request-route" and r.get("credential") not in (None, "login"):
                on_key = True
            elif r.get("type") == "cost-state" and r.get("totalCostUSD") is not None:
                cost = float(r["totalCostUSD"])
    return on_key, cost


def spent(month):
    """(dollars, runs) on the key in month YYYY-MM (card R1). A record that cannot be read raises ValueError."""
    try:
        with open(CACHE, encoding="utf-8") as fh:
            cache = json.load(fh)
    except (OSError, ValueError):
        cache = {}
    total, runs, changed = 0.0, 0, False
    for p in sorted(glob.glob(os.path.join(LAB, "work", "*", "records", "*.jsonl"))
                    + glob.glob(os.path.join(LAB, "ops", "records", "*.jsonl"))):   # a run with no study keeps it there
        m = STAMP.match(os.path.basename(p))
        if not m or f"{m.group(1)}-{m.group(2)}" != month:
            continue
        st, rel = os.stat(p), os.path.relpath(p, LAB)
        hit = cache.get(rel)
        if hit and hit[0] == st.st_size and hit[1] == st.st_mtime:
            on_key, cost = hit[2], hit[3]
        else:
            on_key, cost = read_record(p)
            cache[rel], changed = [st.st_size, st.st_mtime, on_key, cost], True
        if on_key and cost is not None:
            total, runs = total + cost, runs + 1
    if changed:
        try:
            os.makedirs(os.path.dirname(CACHE), exist_ok=True)
            tmp = f"{CACHE}.{os.getpid()}"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(cache, fh)
            os.replace(tmp, CACHE)
        except OSError:
            pass                          # the count stands; the next call reads the records again
    return total, runs


def key(security, name):
    """The key from the Keychain item, or None."""
    if not name:
        return None
    try:
        p = subprocess.run([security, "find-generic-password", "-s", name, "-w"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    k = p.stdout.strip()
    return k if p.returncode == 0 and k else None


def use(security, month):
    """("key", "") or ("login", why) (card R2)."""
    name, credit, stop = usage()
    if not name:
        return "login", "team.toml [usage] api_key_keychain is not set: the key is off"
    if key(security, name) is None:
        return "login", f"no key in the Keychain item {name!r} (the owner's step: security add-generic-password -a crew -s {name} -w)"
    try:
        dollars, _ = spent(month)
    except (OSError, ValueError) as e:
        return "login", f"the month's spending cannot be counted: {e}"
    if dollars >= stop:
        return "login", f"{dollars:.2f} dollars spent on the key in {month}: the stop line {stop:.0f} of {credit:.0f} is reached"
    return "key", f"{dollars:.2f} of {credit:.0f} dollars spent on the key in {month} (stop line {stop:.0f})"


def settings(path):
    """Add apiKeyHelper to the settings file (card R3)."""
    d = {}
    if os.path.isfile(path) and os.path.getsize(path):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
    d["apiKeyHelper"] = f"{sys.executable} {os.path.join(TOOLS, 'api_credit.py')} helper"   # the Python with tomllib
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh)


def main(a):
    security, month, rest = SECURITY, datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m"), []
    k = 0
    while k < len(a):
        if a[k] == "--security" and k + 1 < len(a):
            security, k = a[k + 1], k + 2
        elif a[k] == "--month" and k + 1 < len(a):
            month, k = a[k + 1], k + 2
        else:
            rest.append(a[k])
            k += 1
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        print(f"api_credit: --month must be YYYY-MM, got {month!r}", file=sys.stderr)
        return 2
    if rest == ["spent"]:
        dollars, runs = spent(month)
        _, credit, stop = usage()
        print(f"{dollars:.2f} dollars on the key in {month}, {runs} runs; credit {credit:.0f}, stop line {stop:.0f}")
        return 0
    if rest == ["use"]:
        word, why = use(security, month)
        print(f"{word} {why}")
        return 0
    if len(rest) == 2 and rest[0] == "settings":
        settings(rest[1])
        return 0
    if rest == ["helper"]:
        k = key(security, usage()[0])
        if k is None:
            return 1
        print(k)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
