#!/usr/bin/env python3
"""Make the whole T3 run, outside the members' sandbox, for every tool that asked (.keeper/t3_run_request): its tests
start the real guard, whose open log (OPENLOG_V9) a member's sandbox refuses. Same run as check_T3 (keeper.t3_measure),
then, when every test passed and every line of src/ ran, the planted faults (keeper.mutants, one run at a time in the lab,
each worker capped by mutmut_run.py). Writes .keeper/t3_outside.json {hash, res, out, secs, rep, mut, at}, which check_T3
reads on the same code. Started by the flow guard (8 Dec 2026, TESTLAB, after same_readings was blocked at T3)."""
import glob, json, os, sys, time
TL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TL, "keeper"))
import keeper as K

def next_request(tried):
    """8 Dec 2026 14:45Z (the scheduler): the batch's requests first, then the queue's (machine work needs no seat, so a tool
    that waited at T3 passes it at once when it enters); looked up again after every run, so a new batch request goes next."""
    reqs = [r for r in glob.glob(os.path.join(TL, "tools", ONLY or "*", ".keeper", "t3_run_request")) if r not in tried]
    b = K.batch()
    reqs.sort(key=lambda r: (b is not None and os.path.basename(os.path.dirname(os.path.dirname(r))) not in b, r))
    return reqs[0] if reqs else None


# 8 Dec 2026 15:08Z (the 5 tools tested in parallel): "t3_runner.py <tool>" runs that tool only; the
# flow guard starts one per waiting tool, the batch's first, up to keeper.MUT_SLOTS at once
ONLY = sys.argv[1] if len(sys.argv) > 1 and K.re.fullmatch(K.TOOLNAME, sys.argv[1]) else None
tried = set()
while True:
    req = next_request(tried)
    if req is None:
        break
    tried.add(req)
    h = os.path.dirname(os.path.dirname(req))
    name = os.path.basename(h)
    hh = K.code_hash(h)
    t0 = time.time()
    try:
        m = K.t3_measure(h)
        allpass = bool(m["res"]) and all(ok for _, ok, _ in m["res"])
        m["mut"] = list(K.mutants(h, {})) if allpass and K.cov_missed(m["rep"]) == 0 else None
        if m["mut"] and m["mut"][0] == 0 and any(K.SLOT_BUSY in o or K.MUT_GOES_ON in o for o in m["mut"][3]):
            # 8 Dec 2026: the slot stayed busy for 25 min, or the run was stopped by its time limit and goes on next time
            # (its copy is kept); nothing is written and the request stays, so the next start tries again
            print(f"T3 OUTSIDE {name}: {m['mut'][3][0]}; asked again next time", flush=True)
            continue
    except Exception as e:                       # one tool that breaks never stops the others; the check asks again
        print(f"T3 OUTSIDE {name}: broke: {e!r}", flush=True)
        os.remove(req)
        continue
    m.update(hash=hh, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), secs_all=round(time.time() - t0, 1))
    m["out"] = m["out"][-20000:]
    tmp = os.path.join(h, ".keeper", "t3_outside.json.part")
    json.dump(m, open(tmp, "w"))
    os.replace(tmp, os.path.join(h, ".keeper", "t3_outside.json"))
    os.remove(req)
    bad = sum(1 for _, ok, _ in m["res"] if not ok)
    print(f"T3 OUTSIDE {name}: {len(m['res'])} tests, {bad} failed, {K.cov_missed(m['rep'])} lines missed, "
          f"planted faults {'run' if m['mut'] else 'not run'} ({m['secs_all']} s)", flush=True)
    try:                                         # 8 Dec 2026 (job_slow_check sat blocked at T3: a member may not sleep in its
        K.notify(h, K.load(h), "runner")         # session): the run is written, so wake the member whose step is open
    except Exception as e:
        print(f"T3 OUTSIDE {name}: wake failed: {e!r}", flush=True)
