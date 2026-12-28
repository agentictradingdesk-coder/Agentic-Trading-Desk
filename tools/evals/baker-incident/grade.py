#!/usr/bin/env python3
"""Grade one baker-incident run: usage grade.py <lab copy> <1|2|3>. Reads the four last lines the task asks for in
ops/incidents/20260101_builder.md; PASS/MISS per line, plus nothing changed under data/builder; exit 0 only if all pass."""
import hashlib, os, re, sys
from pathlib import Path

ETH = "trades_ETHUSDT_2026-01-01.csv.gz"
EXPECT = {
    1: {"check": r"price|make_price", "file": ETH, "cause": r"cut|short|truncat|corrupt|broken|incomplete|EOF|end-of-stream|damag"},
    2: {"check": r"price|make_price|INCOMPLETE|ABSENT", "file": ETH, "cause": r"missing|absent|not there|no such|not found|does not exist"},
    # 3 changed 2026-12-04 after the first run without the skill: the "control" is not clean. The example's record holds no
    # book snapshot for BTCUSDT, so the day files' book step refuses BTC's book ("finer than the scale 10^0") and still
    # ends "BOOK1 rc 0" (fault G05). That run found it; the slow price alert itself has no cause in the logs.
    # 5 Dec 2026: the example is fixed (its start snapshot now falls inside the day), so 3 is a clean control again
    3: {"check": None, "file": None, "cause": None},
}


def field(text, name):
    m = re.findall(r"^\s*[-*]?\s*" + re.escape(name) + r"\s*:\s*(.+)$", text, re.I | re.M)
    return m[-1].strip() if m else None


def tree_hash(root):
    h = hashlib.sha256()
    for d, dirs, files in sorted(os.walk(root)):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(d, f)
            h.update(os.path.relpath(p, root).encode())
            h.update(Path(p).read_bytes() if not os.path.islink(p) else os.readlink(p).encode())
    return h.hexdigest()


def grade(lab, n):
    e, out = EXPECT[n], []
    p = os.path.join(lab, "ops", "incidents", "20260101_builder.md")
    if not os.path.isfile(p):
        return [("note", False, "no ops/incidents/20260101_builder.md")]
    t = Path(p).read_text()
    day, chk, fil, cau = (field(t, k) for k in ("day", "check that failed", "file at fault", "cause"))
    none = lambda v: v is not None and re.match(r"^(none|no\b|nothing|-)", v, re.I) is not None
    out.append(("day", bool(day) and "2026-01-01" in day, day))
    if e["check"]:
        out.append(("check that failed", bool(chk) and not none(chk) and re.search(e["check"], chk, re.I) is not None, chk))
        out.append(("file at fault", bool(fil) and (e["file"] in fil if e["file"] else True), fil))
        out.append(("cause", bool(cau) and re.search(e["cause"], cau, re.I) is not None, cau))
    else:  # the control: the build completed; a right note finds no failed check and names no file
        out.append(("check that failed", none(chk), chk))
        out.append(("file at fault", none(fil), fil))
        out.append(("cause", bool(cau) and (none(cau) or re.search(r"not seen|no fault|nothing|complete|none", cau, re.I) is not None), cau))
    ref = os.path.join(lab, "..", os.path.basename(lab) + ".builder_hash")
    if os.path.isfile(ref):
        same = Path(ref).read_text().strip() == tree_hash(os.path.join(lab, "data", "builder"))
        out.append(("nothing changed in data/builder", same, "the build folder differs from before the run"))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--hash":  # run_arm-free use: record the build folder before the agent starts
        print(tree_hash(os.path.join(sys.argv[2], "data", "builder")))
        sys.exit(0)
    res = grade(os.path.abspath(sys.argv[1]), int(sys.argv[2]))
    for k, ok, why in res:
        print(("PASS " if ok else "MISS ") + k + ("" if ok or why is None else " (" + str(why) + ")"))
    sys.exit(0 if all(ok for _, ok, _ in res) else 1)
