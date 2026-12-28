#!/usr/bin/env python3
"""Run test_real_* for every tool that asked (.keeper/real_run_request), outside the members' sandbox, so the guard can
write its open log. Writes .keeper/real_run.json {hash, ok, line, secs, at, failed, log} and the whole output to
.keeper/real_run.log. Run by the TESTLAB seat (8 Dec 2026). 8 Dec 13:00Z: failed keeps the FAILED/ERROR lines, so the
builder can see which test failed (luck_fdr's builder saw only "1 failed")."""
import glob, json, os, re, subprocess, sys, time
TL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TL, "keeper"))
import keeper as K
# 8 Dec 2026 (TESTLAB): one runner per tool. `real_runner.py <tool>` does only that tool's requests (the flow guard starts one per
# waiting tool, as the T3 runners): rule_sweep's V1 waited behind echo_share's 22-minute judge in the one runner for all tools.
# Without a name it still does every tool (the old way). A tool's lock (.keeper/real_runner.lock, a folder with the pid) keeps two
# runners off one tool.
ONLY = sys.argv[1] if len(sys.argv) > 1 else None
REAL_LIMIT_S = int(os.environ.get("KEEPER_REAL_LIMIT_S", "900"))   # the variable only for the runner's own test
STACKS_EVERY = int(os.environ.get("KEEPER_REAL_STACKS_EVERY", "60"))                               # 8 Dec 2026 19:1xZ TESTLAB: a stack sample of every process each minute (stacks/)
LOG_MAX = int(os.environ.get("KEEPER_REAL_LOG_MAX", "2000000"))   # characters of real_run.log (8 Dec 2026 20:4xZ TESTLAB)


def stack_timeline(d, h, every=STACKS_EVERY):
    """which part of the tool was running at each sample, one line per process, from the files of stacks/sitecustomize.py:
    the newest frame inside the tool's home, and the library frame it was inside when that differs"""
    out = []
    hr = os.path.realpath(h) + os.sep
    for p in sorted(glob.glob(os.path.join(d, "*.txt")), key=os.path.getmtime):
        try:
            txt = open(p, errors="replace").read()
        except OSError:
            continue
        head = txt.splitlines()[0][:220] if txt else os.path.basename(p)
        tops = []
        for b in txt.split("Timeout (")[1:]:
            fr = re.findall(r'File "([^"]+)", line (\d+) in (\S+)', b)
            mine_ = [f for f in fr if os.path.realpath(f[0]).startswith(hr)]
            src_ = [f for f in mine_ if not os.path.relpath(f[0], h).startswith("tests" + os.sep)]
            f = (src_ or mine_ or fr or [("?", "0", "?")])[0]
            where = (os.path.relpath(f[0], h) if (src_ or mine_) else os.path.basename(f[0])) + f":{f[1]} {f[2]}"
            if fr and fr[0] != f:
                where += f" (inside {os.path.basename(fr[0][0])}:{fr[0][1]} {fr[0][2]})"
            tops.append(where)
        if not tops:
            continue
        runs, i = [], 0
        while i < len(tops):
            j = i
            while j + 1 < len(tops) and tops[j + 1] == tops[i]:
                j += 1
            s0, s1 = (i + 1) * every, (j + 1) * every
            runs.append((f"at {s0} s" if i == j else f"at {s0}-{s1} s") + f": {tops[i]}")
            i = j + 1
        out.append(f"{head}\n  " + "\n  ".join(runs))
    return out


def mine(req):
    """this runner's request: its tool (or any tool without a name), and the tool's lock taken or held by this process"""
    h = os.path.dirname(os.path.dirname(req))
    if ONLY is not None and os.path.basename(h) != ONLY:
        return False
    lk = os.path.join(h, ".keeper", "real_runner.lock")
    try:
        os.mkdir(lk)
    except FileExistsError:
        try:
            pid = int(open(os.path.join(lk, "pid")).read().strip() or 0)
        except (OSError, ValueError):
            pid = 0
        if pid == os.getpid():
            return True
        try:
            if pid:
                os.kill(pid, 0)
                return False                     # another live runner has this tool
        except ProcessLookupError:
            pass
        except PermissionError:
            return False
    with open(os.path.join(lk, "pid"), "w") as fh:
        fh.write(str(os.getpid()))
    return True


def unlock(h):
    lk = os.path.join(h, ".keeper", "real_runner.lock")
    try:
        if int(open(os.path.join(lk, "pid")).read().strip() or 0) == os.getpid():
            os.remove(os.path.join(lk, "pid")); os.rmdir(lk)
    except (OSError, ValueError):
        pass


for req in [r for r in glob.glob(os.path.join(TL, "tools", "*", ".keeper", "real_run_request")) if mine(r)]:
    h = os.path.dirname(os.path.dirname(req)); hh = K.code_hash(h)
    env = K.tool_env_bin(h)
    t0 = time.time()
    sd = os.path.join(h, ".keeper", "real_stacks", time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    # 8 Dec 2026 18:42Z TESTLAB (flush_list_check sat at B7 from 17:48Z: its test_real_* passed the 900 s limit, the runner
    # died on TimeoutExpired with the request left, the flow guard started it again every 16 min, and the builder only
    # ever saw "WAIT ... ready within about 10 minutes"): a run stopped by the limit is written as a failed run that says
    # so, with the tests that had finished (-v), so the member sees it and the request is not run again on the same code.
    try:
        # 8 Dec 2026 20:4xZ TESTLAB (day_recount B7: pytest -v cut the failing row's dict before first_diff_te, first_build,
        # first_recount and reason, and a member may run only k commands, so the one differing bin could not be seen): -vv -l
        # prints each failed test's local values whole in real_run.log (pytest 7.3 cuts an assert message at 240 characters
        # even with -vv; -l with -vv does not). The log is capped at LOG_MAX characters (head and tail kept).
        rc_, out = K.run_group([os.path.join(env, "python"), "-B", "-m", "pytest", "-vv", "-l", "-rfE", "-p", "no:cacheprovider", "tests",
                                "-k", "test_real_"], h, REAL_LIMIT_S,   # the whole group stops at the limit (no orphan tool runs)
                               dict(os.environ, ARROW_DEFAULT_MEMORY_POOL="system", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1",
                                    KEEPER_STACKS=sd, KEEPER_STACKS_EVERY=str(STACKS_EVERY),
                                    PYTHONPATH=os.pathsep.join(x for x in (os.path.join(TL, "keeper", "stacks"),
                                                                            os.environ.get("PYTHONPATH", "")) if x)))
        if rc_ == 124:
            raise subprocess.TimeoutExpired("test_real_", REAL_LIMIT_S, output=out, stderr="")
        out = out.strip()
        line = out.splitlines()[-1].strip("= ") if out else ""      # -v frames the summary line with =
        ok = bool(re.search(r"\d+ passed", line)) and not re.search(r"failed|error|skipped", line)
        failed = [x[:400] for x in out.splitlines() if x.startswith(("FAILED ", "ERROR "))][:20]
    except subprocess.TimeoutExpired as e:
        part = ((e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")) + \
               ((e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or ""))
        done = [x.split(" ")[0].split("::")[-1] for x in part.splitlines() if "::test_real_" in x and " PASSED" in x]
        out = part.strip() + f"\nstopped: the test_real_* run passed its {REAL_LIMIT_S} s limit"
        line = (f"test_real_* stopped at the {REAL_LIMIT_S} s limit (finished before the stop: {', '.join(done) or 'none'}): "
                f"the real-day tests must run within {REAL_LIMIT_S} s; run the tool on a smaller real slice (fewer days or "
                f"cases) in the real fixture, or make the tool faster")
        ok, failed = False, [line[:400]]
        tl_ = stack_timeline(sd, h)
        if tl_:                                  # 8 Dec 2026 19:1xZ TESTLAB: the builder sees where the time went
            failed.append(("where the time went (each process, a stack every %d s; all stacks in %s): " % (
                STACKS_EVERY, os.path.relpath(sd, h)) + " | ".join(x.replace("\n  ", "; ") for x in tl_))[:1500])
    tl_all = stack_timeline(sd, h)
    if tl_all:
        out += "\n\nwhere the time went (a stack every %d s, %s):\n" % (STACKS_EVERY, os.path.relpath(sd, h)) + "\n".join(tl_all)
    log = os.path.join(h, ".keeper", "real_run.log")
    if len(out) > LOG_MAX:                       # -l can print a big local whole; the head and the tail are what is read
        out = out[:LOG_MAX // 2] + f"\n\n... [{len(out) - LOG_MAX} characters cut by the runner] ...\n\n" + out[-LOG_MAX // 2:]
    with open(log, "w") as fh:
        fh.write(out + "\n")
    with open(os.path.join(h, ".keeper", "real_run.json"), "w") as fh:
        json.dump({"hash": hh, "ok": ok, "line": line, "secs": round(time.time() - t0, 1),
                   "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "failed": failed,
                   "log": os.path.relpath(log, h)}, fh)
    os.remove(req)
    print(f"REAL RUN {os.path.basename(h)}: {'ok' if ok else 'FAIL'} {line}")
    try:                                         # 8 Dec 2026 14:05Z: wake the member whose step is open (it may not wait in a run)
        K.notify(h, K.load(h), "runner")
    except Exception as e:
        print(f"REAL RUN {os.path.basename(h)}: wake failed: {e!r}")

# 8 Dec 2026 14:17Z, TESTLAB: the V1 judge of a tool that asked (.keeper/v1_run_request), run here outside the sandbox
# (trade_sim's judge reads prices through the guard, which opens its log on WDBLACK). Writes .keeper/v1_run.json
# {key, results: {real_first|real_second: {v, secs, err}}, at}; the keeper's check_V1 reads it for this exact key.
K.receipt = lambda *a, **k: None                 # the keeper's own check records the receipts when it reads the result
for req in [r for r in glob.glob(os.path.join(TL, "tools", "*", ".keeper", "v1_run_request")) if mine(r)]:
    h = os.path.dirname(os.path.dirname(req))
    try:
        q = json.load(open(req))
        s = K.load(h)
        s = dict(s, card=dict(s["card"], real_first=q.get("real_first", ""), real_second=q.get("real_second", "")))
        res = {}
        for kind in ("real_first", "real_second"):
            got, err = K.judge_run(h, s, kind)
            res[kind] = {"v": got[0], "secs": round(got[1], 1)} if got else {"v": None, "err": err[:1500]}
        with open(os.path.join(h, ".keeper", "v1_run.json"), "w") as fh:
            json.dump({"key": q.get("key"), "results": res, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
        print(f"V1 RUN {os.path.basename(h)}: " + "; ".join(f"{k_}={v_.get('v')}" for k_, v_ in res.items()), flush=True)
    except Exception as e:                       # written as the result, so the request is not run again every minute
        print(f"V1 RUN {os.path.basename(h)}: failed: {e!r}", flush=True)
        try:
            key = json.load(open(req)).get("key")
        except Exception:
            key = None
        with open(os.path.join(h, ".keeper", "v1_run.json"), "w") as fh:
            json.dump({"key": key, "results": {k_: {"v": None, "err": f"the keeper's runner failed: {e!r}"[:1500]}
                                               for k_ in ("real_first", "real_second")},
                       "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
    os.remove(req)
    try:
        K.notify(h, K.load(h), "runner")
    except Exception as e:
        print(f"V1 RUN {os.path.basename(h)}: wake failed: {e!r}", flush=True)

for lk_ in glob.glob(os.path.join(TL, "tools", "*", ".keeper", "real_runner.lock")):
    unlock(os.path.dirname(os.path.dirname(lk_)))
