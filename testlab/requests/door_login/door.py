#!/usr/bin/env python3
"""The door of trial 1: starts the agent whose turn it is, one session after another, until every step is ticked, the
tool is blocked, or nothing moves. Each type keeps ONE session (resumed), so an agent keeps its own memory.
usage: door.py <tool home> <ask file> [--max-sessions 12]
Writes <tool home>/.keeper/sessions.parquet (who, step before and after, seconds, turns, cost) and prints it."""
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from subprocess import TimeoutExpired

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
K = os.path.join(TL, "k")
PYENV = "${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python"
PYAN = "${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv_analysis/bin/python"   # 8 Dec 2026: 12 tools run in the analysis
# env (statsmodels); a fresh agent allowed only PYENV could never run them (luck_fdr X1 failed twice: no module statsmodels)
CLAUDE = os.path.expanduser("~/.local/bin/claude")
sys.path.insert(0, KDIR)
import keeper  # noqa: E402

LAB = os.path.expanduser("~/dev/AI_Trading_Team")
CREDIT = [os.path.join(LAB, "tools", "api_credit.py")]
PYCREDIT = "/opt/homebrew/bin/python3"
MAX_SESSION_USD = 8.0     # 


def credit_settings(base):
    """A settings file for one session ON THE KEY: the type's hooks plus the key helper. Refused at the stop line."""
    use = subprocess.run([PYCREDIT] + CREDIT + ["use"], capture_output=True, text=True).stdout.strip()
    if not use.startswith("key"):                     # the lab's switch (team.toml) says login: the session runs on the owner's login
        fd, ks = tempfile.mkstemp(prefix="door_", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(open(base, encoding="utf-8").read() if base else "{}")
        return ks
    spent = float(subprocess.run([PYCREDIT] + CREDIT + ["spent"], capture_output=True, text=True).stdout.split()[0])
    with open(os.path.join(LAB, "team.toml"), "rb") as fh:
        import tomllib
        stop = float(tomllib.load(fh)["usage"]["api_credit_stop_usd"])
    if spent + MAX_SESSION_USD > stop:
        raise SystemExit(f"CREDIT REFUSED: {spent:.2f} spent + {MAX_SESSION_USD:.0f} for this session passes the stop line {stop:.0f}")
    fd, ks = tempfile.mkstemp(prefix="door_", suffix=".json")
    os.close(fd)
    if base:
        with open(base, encoding="utf-8") as fh, open(ks, "w", encoding="utf-8") as out:
            out.write(fh.read())
    else:
        os.remove(ks)
    subprocess.run([PYCREDIT] + CREDIT + ["settings", ks], check=True)
    return ks


def record(name, o):
    """The session's cost as a record that tools/api_credit.py spent counts (same form as credit_run.py)."""
    cost = o.get("total_cost_usd")
    if cost is None:
        return
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    os.makedirs(os.path.join(LAB, "ops", "records"), exist_ok=True)
    with open(os.path.join(LAB, "ops", "records", f"{stamp}_outside_{name}.jsonl"), "w", encoding="utf-8") as fh:
        cred = "key" if subprocess.run([PYCREDIT] + CREDIT + ["use"], capture_output=True, text=True).stdout.startswith("key") else "login"
        fh.write(json.dumps({"type": "api-request-route", "credential": cred, "note": "TEST_LAB door.py trial", "model": "opus"}) + "\n")
        fh.write(json.dumps({"type": "cost-state", "totalCostUSD": cost, "note": "from claude -p's own total_cost_usd"}) + "\n")


def env(h):
    return {"HOME": os.environ["HOME"], "USER": os.environ["USER"], "LOGNAME": os.environ["USER"], "KEEPER_HOME": h,
            "PATH": "/opt/homebrew/bin:/usr/bin:/bin", "ARROW_DEFAULT_MEMORY_POOL": "system",
            "CLAUDE_CONFIG_DIR": os.path.expanduser("~/.claude-c")}   # 9 Dec 12:2xZ TESTLAB: ~/.claude-b out of usage until 13 Dec


def agent(h, who, prompt, sid):
    ks = credit_settings(os.path.join(KDIR, f"settings_{who}.json"))
    cmd = [CLAUDE, "-p", "--model", "opus", "--settings", ks, "--max-budget-usd", str(MAX_SESSION_USD), "--setting-sources", "project",
           "--strict-mcp-config", "--disable-slash-commands", "--permission-mode", "acceptEdits",
           "--allowedTools", "Bash", "Write", "Edit", "Read", "Grep", "Glob", "WebSearch",
           "--add-dir", os.path.expanduser("~/volat_release"), KDIR, os.path.join(TL, "base"),
           "--output-format", "json", "--max-turns", "90"] + (["--resume", sid] if sid else [])
    t = time.time()
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=h, env=env(h), timeout=2400)
    finally:
        os.remove(ks)
    try:
        o = json.loads(r.stdout)
    except ValueError:
        o = {"result": (r.stdout + r.stderr)[-400:], "is_error": True}
    record(f"testlab_{who}", o)
    return o, time.time() - t


def src_sha(h):
    return hashlib.sha256("".join(keeper.sha(f) for f in keeper.files(h, "src")).encode()).hexdigest()[:16]


def fresh_trial(h, s):
    """A third agent, with only the card: it must use the tool on a different input, and the code must not change."""
    tmp = tempfile.mkdtemp(prefix="fresh_trial_")
    before = src_sha(h)
    vals = {"tool": "demo_compare", "version": "9f3c1a7e2b4d5f60", "check": "row by row compare", "input": "0a1b2c3d4e5f6071",
            "pass line": "rows equal", "pass line written at": "2026-01-05T10:00:00Z", "result": "pass", "counts": "120 of 120 rows equal",
            "run time in seconds": "1.5"}
    prompt = ("You are a user of a tool you have never seen. Here is its card:\n\n" + keeper.page(h, s) +
              f"\n\nThe tool lives in {h} (read only; do not change any file there). Using only the card, write ONE receipt with "
              f"these values: {json.dumps(vals)}. Write it into the folder {tmp}. You may run only {PYENV} commands. "
              f"Reply with the path of the parquet file you wrote, and one line on anything in the card that was unclear.")
    ks = credit_settings(None)
    cmd = [CLAUDE, "-p", "--model", "opus", "--settings", ks, "--max-budget-usd", "4", "--setting-sources", "project",
           "--strict-mcp-config", "--disable-slash-commands",
           "--allowedTools", f"Bash({PYENV}:*)", "Read", "Grep", "Glob", "--add-dir", h, "--output-format", "json", "--max-turns", "30"]
    t = time.time()
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=tmp, env=env(h), timeout=900)
    finally:
        os.remove(ks)
    secs = time.time() - t
    try:
        o = json.loads(r.stdout)
    except ValueError:
        o = {"result": (r.stdout + r.stderr)[-300:]}
    record("testlab_fresh", o)
    import polars as pl
    found, cells = [], set()
    for d, _, names in os.walk(tmp):
        found += [os.path.join(d, n) for n in names if n.endswith(".parquet")]
    for p in found:
        for row in pl.read_parquet(p).to_dicts():
            cells |= {str(v).lower() for v in row.values()}   # a tool may write PASS for pass (case is the tool's contract)
    blob = " ".join(cells)
    missing = [k for k, v in vals.items() if v.lower() not in blob and k in ("tool", "version", "check", "input", "pass line", "result")]
    ok = bool(found) and not missing and src_sha(h) == before
    detail = (f"{len(found)} parquet written; values not found in it: {missing}; code unchanged: {src_sha(h) == before}; "
              f"agent said: {str(o.get('result'))[:300]}")
    return ok, detail, secs, o


def pinned_inputs(s):
    """8 Dec 2026 20:3xZ TESTLAB (flush_list_check X1 failed 20:22Z; the night lab owner's note
    ops/labowner/20261208T202306Z_for_testlab.md): a card that pins its inputs to named real files (a sha16 with its 16 hex in
    input or real_days, or a "Real values:" sentence in the command) refuses any small input a fresh agent makes (exit 3 at the
    sha16 gate), so its trial must run the command on those files, read only."""
    c = s.get("card", {})
    return bool(re.search(r"sha16\W{0,3}[0-9a-f]{16}", " ".join(str(c.get(k, "")) for k in ("input", "real_days")))
                or "Real values:" in str(c.get("command", "")))


X1_TIMEOUT_S = 900
X1_TIMEOUT_PINNED_S = 1500   # a run on the real files: flush_list_check's 3 real tests took 111.9 s, a V1 half 217-355 s


def fresh_any(h, s):
    """Step X1 for ANY tool (7 Dec 2026): a new agent that has never seen the tool gets only its documents (the card,
    SCOPE.md, ARCHITECTURE.md) and must use it: make a small input that fits, run the card's one command, write the output.
    Pass = the run left an output parquet the agent did not make as input, the agent ran the command, and the code did not
    change. It shows the documents are enough to use the tool; whether the answer is right is the tests' work (T3)."""
    tmp = tempfile.mkdtemp(prefix="fresh_trial_")
    before = src_sha(h)
    docs = "\n\n".join(keeper.read(os.path.join(h, f)) for f in ("SCOPE.md", "ARCHITECTURE.md") if os.path.exists(os.path.join(h, f)))
    so = stdout_only(s)
    pin = pinned_inputs(s)
    prompt = ("You are a user of a tool you have never seen. Here are its card and its documents:\n\n" + keeper.page(h, s) +
              "\n\n" + docs[:30000] +
              f"\n\nThe tool lives in {h} (read only; never change a file there). Using only these documents: make a small "
              f"input that fits the card in the folder {tmp}/in, run the card's one command on it with the python the command names: "
              f"{PYENV}, or {PYAN} when the command names testlab/.venv_analysis (the command's src/ path is under {h}; "
              f"its other testlab/ paths are under {LAB}), and write its output into {tmp}/out. Reply with the output path, the exact command "
              f"you ran, and one line on anything in the documents that was unclear." +
              (f" This tool writes no file: it prints its answer. Run the command with its printed output sent to the file "
               f"{tmp}/out/stdout.txt (append  > {tmp}/out/stdout.txt  to the command) and quote the printed line in your reply."
               if so else "") +
              (f" This tool's card pins its inputs to named real files (their sha16 is checked before anything runs), so an "
               f"input you make yourself is refused. Do not make inputs: run the card's command on those real files at the paths "
               f"the card and the documents name (read only: never copy, move or change them), with its output folder {tmp}/out. "
               f"If the documents give no path for a file, say which one in your reply."
               if pin else ""))
    ks = credit_settings(None)
    cmd = [CLAUDE, "-p", "--model", "opus", "--settings", ks, "--max-budget-usd", "3", "--setting-sources", "project",
           "--strict-mcp-config", "--disable-slash-commands", "--permission-mode", "acceptEdits",
           "--allowedTools", f"Bash({PYENV}:*)", f"Bash({PYAN}:*)", "Bash(mkdir:*)", "Bash(ls:*)", "Write", "Read", "Grep", "Glob",
           "--add-dir", h, "--output-format", "json", "--max-turns", "40"]
    t = time.time()
    limit = X1_TIMEOUT_PINNED_S if pin else X1_TIMEOUT_S
    timed_out = False
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=tmp, env=env(h), timeout=limit)
        rc, out_s, err_s = r.returncode if hasattr(r, "returncode") else None, r.stdout or "", r.stderr or ""
    except TimeoutExpired as e:          # 8 Dec 2026 20:3xZ: a trial past its limit is a failed trial, not a crash of the door
        timed_out = True
        dec = (lambda b: b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or ""))
        rc, out_s, err_s = None, dec(e.stdout), dec(e.stderr)
    finally:
        os.remove(ks)
    secs = time.time() - t
    try:
        o = json.loads(out_s)
    except ValueError:
        o = {"result": (f"the trial ran past its {limit} s limit. " if timed_out else "") + (out_s + err_s)[-300:]}
    record("testlab_fresh", o)
    # 8 Dec 2026 20:3xZ: the agent's whole reply is kept (the block keeps 200 characters, the receipt about 300), so a failed
    # trial can be read in full (flush_list_check X1: "Nothing ..." was all that was left of why).
    saved = os.path.join(".keeper", time.strftime("x1_trial_%Y%m%dT%H%M%SZ.json", time.gmtime()))
    os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
    with open(os.path.join(h, saved), "w", encoding="utf-8") as fh:
        json.dump({"secs": round(secs, 1), "limit_s": limit, "timed_out": timed_out, "pinned_inputs": pin, "folder": tmp,
                   "returncode": rc, "reply": o, "stderr_tail": err_s[-4000:]}, fh, ensure_ascii=False, indent=1, default=str)
    outs = []
    for d, _, names in os.walk(os.path.join(tmp, "out")):
        outs += [os.path.join(d, n) for n in names if n.endswith(".parquet")]
    said = str(o.get("result"))
    ran = os.path.join(h, "src") in said or "src/" in said
    pats = card_outputs(s)
    got = sorted({os.path.basename(p) for p in outs if any(fnmatch.fnmatch(os.path.basename(p), q) for q in pats)})
    made = bool(got) if pats else bool(outs)
    texts = [] if (pats or made) else text_made(tmp)   # 8 Dec 2026 18:18Z TESTLAB (tick_step_lines X1, labowner note
    made = made or bool(texts)                        # 20261208T181642Z): a card naming no parquet may write text
    printed = ""
    if so:                                             # 8 Dec 2026: a tool that prints its answer (btc_catch_rate X1)
        for d, _, names in os.walk(os.path.join(tmp, "out")):   # stdout.txt as asked, or the line saved under another name
            for nm in sorted(names, key=lambda x: x != "stdout.txt"):
                if nm.endswith(".txt") and not printed:
                    printed = open(os.path.join(d, nm), encoding="utf-8", errors="replace").read().strip()
        made = made or bool(printed)
    ok = made and ran and src_sha(h) == before and not o.get("is_error") and not timed_out
    detail = (f"full reply: {saved}; " + (f"ran past its {limit} s limit; " if timed_out else "")
              + ("run on the card's pinned real files; " if pin else "")
              + f"{len(outs)} output parquet in {tmp}/out; the card's outputs {pats or 'not named'} found: {got or ('-' if pats else '')}; "
              + (f"written files in out/ that are not a copy of an input: {texts[:6]}; " if texts else "")
              + (f"the card says it prints its answer: out/ {'holds the line: ' + printed[:160] if printed else 'holds no printed line (.txt)'}; " if so else "") +
              f"command named in the reply: {ran}; code unchanged: {src_sha(h) == before}; agent said: {said[:400]}")
    return ok, detail, secs, o


def text_made(tmp):
    """8 Dec 2026 TESTLAB (tick_step_lines X1 failed "0 output parquet": its card's outputs are a text log line and a
    stamped text stream, by its ask R3/R15b, so no parquet can ever exist): for a card that names no OUT_DIR parquet,
    the non-empty files under out/ that are not a byte copy of a file under in/ (paths relative to the trial folder)."""
    def digest(p):
        try:
            return hashlib.sha256(open(p, "rb").read()).hexdigest()
        except OSError:
            return None
    ins = {digest(os.path.join(d, n)) for d, _, names in os.walk(os.path.join(tmp, "in")) for n in names}
    made = []
    for d, _, names in os.walk(os.path.join(tmp, "out")):
        for n in sorted(names):
            p = os.path.join(d, n)
            if os.path.isfile(p) and os.path.getsize(p) > 0 and digest(p) not in ins:
                made.append(os.path.relpath(p, tmp))
    return made


def stdout_only(s):
    """8 Dec 2026 (btc_catch_rate X1 failed: "0 output parquet" for a tool whose ask says it prints one line and writes no
    file): a card that names no OUT_DIR output and says in words that no file is written (a tool that only prints). Its trial passes on the printed line,
    saved by the agent's own run into out/stdout.txt."""
    if card_outputs(s):
        return False
    # 8 Dec 2026 21:1xZ TESTLAB (day_recount X1 failed "0 output parquet": its card says "--out/RECOUNT_D.parquet", but
    # "A refused day writes no parquet." matched, so the agent was told "This tool writes no file"; part_census's card was
    # read the same way): a sentence about a refusal, a failure or an error says what is NOT written on that path, never
    # that the tool only prints. Such sentences are skipped; the rest are read as before.
    txt = " ".join(str(v) for v in (s.get("card") or {}).values())
    for sent in re.split(r"(?<=[.;])\s+", txt):
        if re.search(r"no (parquet|file)s?\b[^.]{0,80}\b(is|are) written|writes no (file|parquet)", sent, re.I) \
                and not re.search(r"refus|reject|fail|error", sent, re.I):
            return True
    return False


def card_outputs(s):
    """The output files the card names (OUT_DIR/<name>.parquet) as patterns, <...> and {...} as a wildcard; [] when it
    names none. 8 Dec 2026: a trial whose run failed left only the tool's own draft.parquet in out/, and the old check
    (any parquet) passed it; a pass now needs one of the files the card promises."""
    card = s.get("card") or {}
    od = r"OUT_DIR/([A-Za-z0-9_\-\.<>{}]+\.parquet)"
    # 9 Dec 2026 TESTLAB (labowner note 20261209T061045Z, sequence_reader_v0_19 X1): OUT_DIR names in the card's input field
    # are what the tool READS (v0_19 reads v0_18's LEGS and TEXT2 from the same folder), never its outputs. Such a tool
    # names its own outputs in output_row, written without OUT_DIR/ ("named COIN_DAY_HHMM_LEGS3.parquet and ..."), so for it
    # the bare names of output_row are the promise. Every other card reads as before (checked on all of testlab/tools).
    names = sorted(set(re.findall(od, " ".join(str(v) for k, v in card.items() if k != "input"))))
    if not names and re.search(od, str(card.get("input") or "")):
        names = sorted(set(re.findall(r"(?<![A-Za-z0-9_\-\./<>{}])([A-Za-z0-9_\-<>{}][A-Za-z0-9_\-\.<>{}]*\.parquet)",
                                      str(card.get("output_row") or ""))))
    return [caps_wild(re.sub(r"<[^>]*>|\{[^}]*\}", "*", n)) for n in names]


def caps_wild(n):
    """8 Dec 2026 TESTLAB (news_watch X1 failed 21:52:20Z, labowner note 20261208T215404Z): a card may write its
    placeholders as capital words, OUT_DIR/news_watch_COIN_MOMENT.parquet, and the tool then writes
    news_watch_BTC_1771329600.parquet. In a name that also has a lower-case word, a whole capital word between _ - or .
    is a placeholder (*). A name of capital words only (SLOW_*.parquet, EVENTCLOCK_MAG.parquet) stays literal."""
    stem = n[:-len(".parquet")]
    toks = re.split(r"([_\-\.])", stem)
    if any(re.search(r"[a-z]", t) for t in toks):
        toks = ["*" if re.fullmatch(r"[A-Z][A-Z0-9]+", t) else t for t in toks]
    else:
        # 9 Dec 2026 TESTLAB (sequence_reader_v0_19 X1 failed 06:08:33Z: its card names OUT_DIR/COIN_DAY_HHMM_LEGS.parquet,
        # the run wrote SOL_2025-10-15_0829_LEGS.parquet, and the all-capital name was kept literal): in a name of capital
        # words only, the lab's placeholder words still stand for a value; other capital words stay literal.
        toks = ["*" if t in PLACEHOLDERS else t for t in toks]
    return "".join(toks) + ".parquet"


PLACEHOLDERS = {"COIN", "DAY", "DATE", "HHMM", "YYYYMMDD", "MOMENT", "HOUR", "MINUTE", "WINDOW"}


def x1(h):
    """Run step X1 of one tool once, and tick it (or not) through the keeper's own door command."""
    s = keeper.load(h)
    st = keeper.current(s)
    if not st or st["who"] != "door" or s.get("blocked"):
        print(f"{os.path.basename(h)}: not at the door's step")
        return 1
    ok, detail, secs, o = fresh_any(h, s)
    r = subprocess.run([K, "_door", "ok" if ok else "fail", detail], cwd=LAB, env=dict(os.environ, KEEPER_HOME=h),
                       capture_output=True, text=True)
    print(f"{os.path.basename(h)}: X1 {'ok' if ok else 'FAIL'} in {secs:.0f} s, ${o.get('total_cost_usd')}; {r.stdout.strip()[-200:]}")
    return 0


def step_output(h, s, st):
    """What a design step left: its answers in the card, its look-up rows, and the files it may write."""
    out = ["Answers of the step: " + json.dumps({k: s["card"].get(k) for k in keeper.FIELDS.get(st["id"], ())}, ensure_ascii=False)]
    if st["id"] == "B3":
        out.append("Look-up rows: " + json.dumps(s["rows"], ensure_ascii=False))
    for pre in keeper.MAY_WRITE.get(st["id"], ()):
        for d, _, names in os.walk(h):
            for n in sorted(names):
                rel = os.path.relpath(os.path.join(d, n), h)
                if rel.startswith(pre) and rel != "answers.toml" and not rel.startswith((".keeper", "receipts")) and n.endswith((".md", ".toml", ".py")):
                    out.append(f"--- {rel} ---\n" + keeper.read(os.path.join(d, n))[:12000])
    return "\n\n".join(out)[:40000]


def review_research(h, s):
    """What the reviewer may rely on: the ask (with the rulings applied to it), the look-up rows, the tool's decisions.toml,
    and the lab owner's rulings for this tool that are not in the ask. 8 Dec 2026 11:40Z (night lab owner's note
    ops/labowner/20261208T113729Z_for_testlab.md): the prompt told the reviewer a meaning is sourced when it "is in
    decisions.toml with a source", but at J1 and T2 it never saw decisions.toml, so it called sourced meanings hand-made."""
    ask = keeper.read(os.path.join(h, "ASK.md"))
    out = ["ASK (the owner's order for this tool):\n" + ask, "Look-up and research rows:\n" + json.dumps(s["rows"], ensure_ascii=False)]
    dp = os.path.join(h, "decisions.toml")
    if os.path.exists(dp):
        out.append("decisions.toml (each meaning decision of this tool with its source):\n" + keeper.read(dp)[:15000])
    name = os.path.basename(h)
    for p in sorted(glob.glob(os.path.join(TL, "rulings", f"{name}_*.md"))):
        text = keeper.read(p).strip()
        if re.fullmatch(re.escape(name) + r"_\d+\.md", os.path.basename(p)) and text and text[:200] not in ask:
            out.append(f"Lab owner ruling {os.path.relpath(p, TL)} (not in the ask):\n" + text[:6000])
    return "\n\n".join(out)


def review(h, s):
    """The independent reviewer of a design step: a
    fresh agent on Opus that sees only the research (the ask and the look-up rows) and the step's output, never the
    builder's or the tester's reasoning. It must confirm that the step follows the research and that no decision lacks a
    judge receipt or the owner's message id; if it disagrees, the step stays open."""
    st = keeper.current(s)
    assert st is not None
    research = review_research(h, s)
    prompt = (f"You are an independent reviewer. You review ONE design step of a tool. You get only the research and the step's "
              f"output, nothing of the reasoning of whoever wrote it.\n\nTHE STEP: {st['id']} ({st['name']}). What it had to do: {st['how']}\n\n"
              f"THE RESEARCH:\n{research}\n\nTHE STEP'S OUTPUT:\n{step_output(h, s, st)}\n\n"
              "Check two things only. (1) The step follows the research and the ask: nothing in it contradicts them or goes beyond "
              "them without saying why. (2) No MEANING decision is made by hand. A meaning decision changes what the tool's answer says: "
              "a threshold, a number that marks good or bad, a pass line, a window, which inputs or rows count, a sort that picks a "
              "winner. Each one either comes from the ask or the research, or is in decisions.toml with a source (a judge receipt "
              "R<n>, the owner's message id cmsg_..., or 'ask: <the line>'). A meaning choice in the text with no such source is a "
              "hand-made decision. ENGINEERING details are the builder's own and are NOT hand-made decisions: column types, time "
              "units, file and column layout, names, what an empty or refused run writes, how a receipt's counts map onto the tool, "
              "edge cases that follow from the ask's own words. Do not disagree over them; you may list them under 'notes'. "
              "Do not judge style. Reply with ONE line of JSON and nothing else: "
              '{"verdict": "agree" or "disagree", "follows_research": true/false, "hand_made_decisions": ["only meaning decisions"], "notes": ["engineering details, optional"], "why": "<two sentences>"}')
    ks = credit_settings(None)
    cmd = [CLAUDE, "-p", "--model", "opus", "--settings", ks, "--max-budget-usd", "2", "--setting-sources", "project",
           "--strict-mcp-config", "--disable-slash-commands", "--disallowedTools", "Bash,Write,Edit,Read,Grep,Glob,WebSearch,WebFetch,Agent",
           "--output-format", "json", "--max-turns", "2"]
    tmp = tempfile.mkdtemp(prefix="review_")
    t = time.time()
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=tmp, env=env(h), timeout=600)
    finally:
        os.remove(ks)
    try:
        o = json.loads(r.stdout)
    except ValueError:
        o = {"result": (r.stdout + r.stderr)[-300:], "is_error": True}
    record("testlab_review", o)
    said = str(o.get("result") or "")
    m = __import__("re").search(r"\{.*\}", said, flags=16)
    try:
        v = json.loads(m.group(0)) if m else {}
    except ValueError:
        v = {}
    agree = v.get("verdict") == "agree" and v.get("follows_research") is True and not v.get("hand_made_decisions")
    detail = json.dumps(v, ensure_ascii=False)[:1400] if v else f"no verdict from the reviewer: {said[:300]}"
    return agree, detail, time.time() - t, o


def x1_inputs_changed(h, since):
    """True when the tool's ask, documents, code or tests changed after the last fresh-agent trial started (8 Dec 2026:
    luck_fdr's X1 failed at 09:55Z, the lab owner's ruling 2 at 11:22Z told how to make its ledger, and the door never
    ran the trial again: door_started was never cleared). A failed trial is tried again only when something changed."""
    import calendar
    try:
        t0 = calendar.timegm(time.strptime(since, "%Y-%m-%dT%H:%M:%SZ"))
    except (TypeError, ValueError):
        return False
    paths = [os.path.join(h, n) for n in ("ASK.md", "README.md", "TOOL_CARD.md", "ARCHITECTURE.md", "SCOPE.md")]  # not STATUS.md: the keeper writes it
    for sub in ("src", "tests"):
        for root, _, names in os.walk(os.path.join(h, sub)):
            paths += [os.path.join(root, n) for n in names if not n.endswith(".pyc")]
    return any(os.path.getmtime(p) > t0 + 1 for p in paths if os.path.isfile(p))


def tick_once():
    """One pass of the door over every tool: a design step waiting for its reviewer, or a tool at X1."""
    d = os.path.join(TL, "tools")
    for n in sorted(os.listdir(d)):
        h = os.path.join(d, n)
        if not os.path.exists(keeper.spath(h)):
            continue
        s = keeper.load(h)
        st = keeper.current(s)
        if not st or s.get("blocked"):
            continue
        rp = s.get("review_pending") or {}
        if rp.get("running") and keeper.now() > (rp["running"][:11] + "%02d" % ((int(rp["running"][11:13]) + 1) % 24) + rp["running"][13:]) \
                and rp["running"][:10] == keeper.now()[:10]:
            rp.pop("running")    # 7 Dec 2026 18:58Z, TESTLAB: a review left "running" for over an hour was killed (the hold); run it again
        if s.get("review_pending") and not s["review_pending"].get("running"):
            s["review_pending"]["running"] = keeper.now()
            keeper.save(h, s)
            agree, detail, secs, o = review(h, s)
            r = subprocess.run([K, "_review", "agree" if agree else "disagree", detail], cwd=LAB,
                               env=dict(os.environ, KEEPER_HOME=h), capture_output=True, text=True)
            print(f"{keeper.now()} {n} review {st['id']}: {'agree' if agree else 'DISAGREE'} ({secs:.0f} s, ${o.get('total_cost_usd')}) {r.stdout.strip()[-150:]}", flush=True)
        elif st["who"] == "door" and (not s.get("door_started") or x1_inputs_changed(h, s["door_started"])):
            s["door_started"] = keeper.now()
            keeper.save(h, s)
            x1(h)


def main(a):
    if a and a[0] == "tick":
        mine = {f: os.path.getmtime(os.path.join(KDIR, f)) for f in ("door.py", "keeper.py")}
        while True:
            try:
                tick_once()
            except Exception as e:      # the door keeps going; the error is printed for the owner
                print(f"{time.strftime('%H:%M:%SZ', time.gmtime())} door error: {type(e).__name__}: {e}", flush=True)
            if "--once" in a:
                return 0
            time.sleep(20)
            # 8 Dec 2026 (TESTLAB): a door tick ran 4 h on old code after door.py changed (it never reloads); it now leaves when
            # door.py or keeper.py changes, and the flow guard starts it again within a minute (S7) on the new code
            if any(os.path.getmtime(os.path.join(KDIR, f)) != m for f, m in mine.items()):
                print(f"{time.strftime('%H:%M:%SZ', time.gmtime())} door: its code changed, leaving for a fresh start", flush=True)
                return 0
    if a and a[0] == "x1":
        return x1(os.path.abspath(a[1]))
    h, ask = os.path.abspath(a[0]), keeper.read(a[1])
    maxs = int(a[a.index("--max-sessions") + 1]) if "--max-sessions" in a else 12
    os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
    os.environ["KEEPER_HOME"] = h
    sids, rows, stall = {}, [], 0
    for n in range(1, maxs + 1):
        s = keeper.load(h)
        st = keeper.current(s)
        if st is None or s["blocked"]:
            break
        keeper.open_step(h, s, st)
        keeper.save(h, s)
        before = st["id"]
        if st["who"] == "door":
            ok, detail, secs, o = fresh_trial(h, s)
            subprocess.run([K, "_door", "ok" if ok else "fail", detail], cwd=h, env=dict(os.environ, KEEPER_HOME=h))
            who = "fresh agent"
        else:
            who = st["who"]
            first = who not in sids
            prompt = ask if (first and who == "builder") else ("Test the receipt tool of the test lab." if first else
                                                             "Go on. Run the keeper's status first.")
            o, secs = agent(h, who, prompt, sids.get(who))
            sids[who] = o.get("session_id", sids.get(who))
        s2 = keeper.load(h)
        st2 = keeper.current(s2)
        after = st2["id"] if st2 else "done"
        rows.append({"n": n, "who": who, "from_step": before, "to_step": after, "seconds": round(secs, 1),
                     "turns": o.get("num_turns"), "cost_usd": round(float(o.get("total_cost_usd") or 0), 2),
                     "said": str(o.get("result"))[:600]})
        import polars as pl
        pl.DataFrame(rows).write_parquet(os.path.join(h, ".keeper", "sessions.parquet"))
        print(f"session {n}: {who:<11} {before} -> {after}  {secs:6.0f} s  turns {o.get('num_turns')}  ${rows[-1]['cost_usd']}", flush=True)
        stall = stall + 1 if after == before else 0
        if stall >= 2:
            print("nothing moved in two sessions: stopping")
            break
    s = keeper.load(h)
    print("\nEND:", "BLOCKED: " + s["blocked"] if s["blocked"] else keeper.status(h, s).splitlines()[0])
    print(keeper.times(h, s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
