#!/usr/bin/env python3
"""Stage a clean rewrite of every published file of the crew folder that has a hit (rewrite_file.py, one at a time, one retry).
usage: rewrite_all.py <crew folder> <stage folder> [--list]   writes <stage>/<rel> and <stage>/RESULTS.tsv (rel, sha_before, result)"""
import hashlib, os, subprocess, sys, time
sys.path.insert(0, "${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github"); import desk_export as X
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import publish_clean as P
src, stg = sys.argv[1], sys.argv[2]
todo = []
for root, ds, fs in os.walk(src):
    ds[:] = [d for d in ds if d not in (".git", "__pycache__", "work", "ops", "data", "reports", "scratch")]
    for f in fs:
        p = os.path.join(root, f); rel = os.path.relpath(p, src)
        if not X.allowed(rel) or os.path.islink(p) or os.path.getsize(p) > X.MAX_BYTES:
            continue
        try:
            t = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        n = sum(1 for l in t.split("\n") if any(rx.search(l) for _, rx in P.RULES))
        if n:
            todo.append((n, rel))
todo.sort(key=lambda x: x[0])
print(len(todo), "files with hits,", sum(n for n, _ in todo), "lines")
if "--list" in sys.argv:
    for n, rel in todo: print(n, rel)
    sys.exit(0)
os.makedirs(stg, exist_ok=True)
res = os.path.join(stg, "RESULTS.tsv"); done = {l.split("\t")[0] for l in open(res)} if os.path.exists(res) else set()
for n, rel in todo:
    if rel in done:
        continue
    p = os.path.join(src, rel); out = os.path.join(stg, rel); os.makedirs(os.path.dirname(out), exist_ok=True)
    sha = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    t0 = time.time(); r = None
    for attempt in (1, 2):
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "rewrite_file.py"), p, out],
                           capture_output=True, text=True, timeout=1900)
        if r.returncode in (0, 3):
            break
    msg = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
    with open(res, "a") as fh:
        fh.write(f"{rel}\t{sha}\t{r.returncode}\t{n}\t{time.time() - t0:.0f}s\t{msg[0][:200]}\n")
    print(rel, r.returncode, msg[0][:120], flush=True)
