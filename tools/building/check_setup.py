#!/usr/bin/env python3
"""Check that the project's agent setup still follows its rules. Prints PASS/FAIL lines; exit 1 on any FAIL.

usage: python3 tools/check_setup.py [lab_root]
why: book chapter 19.
Each check maps to a rule: role files complete, notebooks and start messages present, shared rules short and imported,
hard limits in the settings (not only in words), the data folder inside the project and kept out of git, with the held-back data locked twice
(permission rules for Claude's file tools AND the sandbox for shell commands), the guard hook in place, the study template whole.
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
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

if sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__)
    sys.exit(0)
lab = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(_TOOLFILE)))
fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def frontmatter(path):
    txt = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", txt, re.S)
    if not m:
        return None, txt
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields, m.group(2)


# Tools an agent must NOT have (rule of two, read-only roles, no spawning outside Maestro): from team.toml
sys.path.insert(0, os.path.join(lab, "tools"))
try:
    import team
    CFG = team.load(lab)
    check(True, "team.toml has every required setting")
except Exception as e:  # fail closed
    CFG = {"crew": {"writes": {}, "forbidden_tools": {}}}
    check(False, f"team.toml has every required setting ({e})")
FORBIDDEN = CFG["crew"]["forbidden_tools"]

# 1. shared rules
agents_md = os.path.join(lab, "AGENTS.md")
check(os.path.isfile(agents_md), "AGENTS.md exists (the rules every agent reads)")
if os.path.isfile(agents_md):
    n = len(open(agents_md).read().splitlines())
    check(n <= 200, f"AGENTS.md is short ({n} lines, limit 200)")
claude_md = os.path.join(lab, "CLAUDE.md")
check(os.path.isfile(claude_md) and "@AGENTS.md" in open(claude_md).read(), "CLAUDE.md imports @AGENTS.md (one source of rules)")

# 2. role files, notebooks, start messages
adir = os.path.join(lab, ".claude", "agents")
roles = sorted(f[:-3] for f in os.listdir(adir) if f.endswith(".md")) if os.path.isdir(adir) else []
check(len(roles) >= 1, f"role files found: {', '.join(roles) or 'none'}")
check(sorted(roles) == sorted(CFG["crew"]["writes"]), "every role file has a [crew.writes] entry in team.toml, and every entry a role file")
for r in roles:
    fm, body = frontmatter(os.path.join(adir, r + ".md"))
    if fm is None:
        check(False, f"{r}: role file has a frontmatter block")
        continue
    for key in ["name", "description", "tools", "model", "memory"]:
        check(bool(fm.get(key)), f"{r}: '{key}' is set")
    check(fm.get("name") == r, f"{r}: name matches the file name")
    for line in ["Reads:", "Writes:", "Never:", "End:"]:
        check(line in body, f"{r}: body has '{line}'")
    tools = [t.strip().split("(")[0] for t in fm.get("tools", "").split(",") if t.strip()]
    for t in FORBIDDEN.get(r, []):
        check(t not in tools, f"{r}: does not have the tool {t}")
    check(os.path.isfile(os.path.join(lab, ".claude", "agent-memory", r, "MEMORY.md")), f"{r}: has a notebook (.claude/agent-memory/{r}/MEMORY.md)")
    check(os.path.isfile(os.path.join(lab, "prompts", f"start_{r}.md")), f"{r}: has a start message (prompts/start_{r}.md)")
check(os.path.isfile(os.path.join(lab, "crew", "skeptic.md")), "the outside reviewer's role file exists (crew/skeptic.md)")
rs = os.path.join(lab, "tools", "run_skeptic.sh")
rs_code = [l.strip() for l in open(rs)] if os.path.isfile(rs) else []
rs_code = [l for l in rs_code if l and not l.startswith("#")]  # code only: a comment proves nothing
rs_exec = [l for l in rs_code if l.startswith("exec codex exec")]
rs_txt = "\n".join(rs_code)
check(os.access(rs, os.X_OK) and bool(rs_exec) and all("--ignore-user-config" in l for l in rs_exec)
      and "approval_policy=\"never\"" in rs_txt and "hidden\\\"=\\\"deny" in rs_txt,
      "Skeptic starts only through tools/run_skeptic.sh: owner's Codex settings left out, never asks, held-back data denied")

# 3. hard limits in the settings
sp = os.path.join(lab, ".claude", "settings.json")
try:
    st = json.load(open(sp))
except Exception as e:
    st = {}
    check(False, f".claude/settings.json is valid JSON ({e})")
deny = st.get("permissions", {}).get("deny", [])
store = os.path.realpath(os.path.join(lab, "data"))
check(any(d.startswith("Read(") and "data/hidden" in d for d in deny), "deny rule: Read of data/hidden (project path)")
inside = store == os.path.join(os.path.realpath(lab), "data")   # the data folder lives in the project: its project path is its real path
check(inside or any(d == f"Read(/{store}/hidden/**)" for d in deny), f"deny rule: Read of the held-back data at its real path (//{store.lstrip('/')}/hidden/**)")
check(any(d.startswith("Edit(") and ("/data/" in d or store in d) for d in deny), "deny rule: Edit of the data store")
all_rules = deny + st.get("permissions", {}).get("allow", []) + st.get("permissions", {}).get("ask", [])
check(not any(r.startswith(("Write(", "Grep(", "Glob(")) and r not in ("Write", "Grep", "Glob") for r in all_rules),
      "no Write(path)/Grep(path)/Glob(path) rules (they never match; use Edit(path) and Read(path))")
sb = st.get("sandbox", {})
check(sb.get("enabled") is True, "sandbox enabled (shell commands are limited by the operating system)")
check(sb.get("failIfUnavailable") is True, "sandbox fails closed (failIfUnavailable: true)")
check(sb.get("allowUnsandboxedCommands") is False, "no retry outside the sandbox (allowUnsandboxedCommands: false)")
dr = sb.get("filesystem", {}).get("denyRead", [])
check(any(os.path.realpath(os.path.join(lab, os.path.expanduser(p))) == os.path.join(store, "hidden") for p in dr), "sandbox denyRead covers the held-back data")
check(any(p.rstrip("/") in ("./drills/.keys", "drills/.keys") for p in dr),
      "sandbox denyRead covers the drills' answer keys (./drills/.keys: the shell cannot read them either)")
protected = ["team.toml", ".mcp.json", "AGENTS.md", "CLAUDE.md", ".claude/settings.json", ".claude/settings.local.json", ".claude/hooks", ".claude/agents", "tools", "prompts", "crew", "work/*/QUESTION.md", "work/*/SEAL.json", "work/*/records", "released",
             # the owner's calls of 3 Dec 2026 on the review of book Part 5: a study's plan seal (L-9.1) and the findings register (L-10.4)
             "work/*/PLAN.json", "docs/FINDINGS.md"]
dw = sb.get("filesystem", {}).get("denyWrite", [])
for r in protected:
    check(any(d in (f"Edit(/{r})", f"Edit(/{r}/**)") for d in deny), f"agents' file tools cannot change {r} (Edit deny rule)")
    check(any(p.rstrip("/") in (f"./{r}", r) for p in dw),
          f"agents' shell commands cannot change {r} (sandbox denyWrite ./{r}: relative, so it holds in every copy)")
hooks = st.get("hooks", {}).get("PreToolUse", [])
guard = os.path.join(lab, ".claude", "hooks", "guard_paths.py")
check(any("guard_paths.py" in h.get("command", "") for e in hooks for h in e.get("hooks", [])), "guard hook configured for file tools")
check(os.access(guard, os.X_OK), "guard hook is executable")
for name in ("guard_paths.py", "guard_bash.py"):         # the second one is not in every project
    mine = [h for e in hooks for h in e.get("hooks", []) if name in h.get("command", "")]
    if mine:
        check(all(h.get("onFailure") == "block" for h in mine),
              f'{name}: its doors stay shut when it falls over ("onFailure": "block"; Claude Code 2.1.295 or later. Without it a guard that falls over lets everything through)')
halt = os.path.join(lab, ".claude", "hooks", "halt.sh")
if os.path.exists(halt) or os.path.exists(os.path.join(lab, "docs", "BUTTON.toml")):         # the big button (tools/big_button.py)
    mine = [(e.get("matcher") or "", h) for e in hooks for h in e.get("hooks", []) if "halt.sh" in h.get("command", "")]
    asked = [t for t in ("Bash", "Write", "Edit", "Task", "WebFetch", "mcp__a__b") if any(m in ("", "*") or re.search(m, t) for m, _ in mine)]
    check(len(asked) == 6 and os.access(halt, os.X_OK) and all(h.get("onFailure") == "block" for _, h in mine),
          "while the big button is pressed every step of every agent is refused (.claude/hooks/halt.sh, for all tools except Read, Grep and Glob, with onFailure: block)")
plan_hook = os.path.join(lab, ".claude", "hooks", "plan_seal_hook.py")
check(any("plan_seal_hook.py" in h.get("command", "") for e in hooks if "Bash" in (e.get("matcher") or "").split("|") for h in e.get("hooks", []))
      and os.access(plan_hook, os.X_OK),
      "the owner's hook that seals a study's plan (.claude/hooks/plan_seal_hook.py) runs before every shell command and is executable")
check("Bash(python3 tools/findings.py add *)" in deny and "Bash(python3 tools/findings.py retire *)" in deny,
      "agents cannot write the findings register through its program (deny rules Bash(python3 tools/findings.py add *) and retire)")

# 3b. the workshop (why: book chapter 22): agents read
# and write only inside the working directories, cannot install or push, reach no network, run nothing outside the
# sandbox, and start through one script that gives them a clean environment
perm = st.get("permissions", {})
check(perm.get("blockReadsOutsideWorkingDirectories") is True,
      "file tools and shell read only the working directories (permissions.blockReadsOutsideWorkingDirectories)")
check(perm.get("blockWritesOutsideWorkingDirectories") is True,
      "file tools write only inside the working directories (permissions.blockWritesOutsideWorkingDirectories)")
for cmd in ["pip", "pip3", "python3 -m pip", "uv", "npm", "brew"]:
    check(f"Bash({cmd} *)" in deny, f"agents cannot install packages with {cmd} (deny rule Bash({cmd} *))")
check("Bash(git push *)" in deny, "agents cannot push (deny rule Bash(git push *)); releases are the owner's")
net = sb.get("network", {})
check(not net.get("allowedDomains"), "no network domain is open to the shell (sandbox.network.allowedDomains empty)")
check(not net.get("allowUnixSockets") and net.get("allowAllUnixSockets") is not True, "no Unix socket is open to the shell")
check(not sb.get("excludedCommands"), "no command runs outside the sandbox (sandbox.excludedCommands empty)")
check(not sb.get("filesystem", {}).get("allowWrite"), "no extra write paths for the shell (sandbox.filesystem.allowWrite empty)")
sa = os.path.join(lab, "tools", "start_agent.sh")
sa_src = open(sa).read().replace("\\\n", " ") if os.path.isfile(sa) else ""   # join continued lines
sa_code = [l.strip() for l in sa_src.splitlines()]
sa_code = [l for l in sa_code if l and not l.startswith("#")]  # code only: a comment proves nothing
sa_txt = "\n".join(sa_code)
execs = [l for l in sa_code if '"$CLAUDE"' in l and not l.startswith(("CLAUDE=", "[["))]   # every line that starts an agent
check(os.access(sa, os.X_OK) and "clean=(env -i " in sa_txt and bool(execs) and all('$clean "$CLAUDE"' in l for l in execs),
      "agents start through tools/start_agent.sh with a clean environment (env -i), on every start line")
check(bool(execs) and all("--add-dir" in l for l in execs) and "data/tables" in sa_txt,
      "the start script adds data/tables, the one folder outside the project an agent reads, on every start line")
check('--disallowed-tools "$forb"' in sa_txt and "forbidden_tools" in sa_txt and bool(execs) and all("$extra" in l for l in execs),
      "every start line refuses the role's forbidden tools (team.toml [crew.forbidden_tools], --disallowed-tools)")
check('tools/read_reach.py" "$agent"' in sa_txt and 'extra+=(--settings "$rr")' in sa_txt,
      "a member with folders outside the project (team.toml [read_reach]) gets them read-only: its sandbox refuses writes there")
check(any(" -p " in l for l in execs) and all("--permission-prompts none" in l for l in execs if " -p " in l),
      "an unattended start refuses every permission prompt (--permission-prompts none)")
qc_at = sa_txt.find('tools/check_question.py" "$LAB/work/$study"')
check(qc_at >= 0 and bool(execs) and qc_at < sa_txt.find(execs[0]),
      "the start script runs tools/check_question.py on the study before Doc starts it (a draft never reaches the desk)")

# 3c. the outside world (why: book chapter 22): an agent
# starts with the team's own settings and only the outside tool servers team.toml names for it, never the owner's own
# connectors, plugins or user settings; every server is named with its access, roles and why; no write tool pre-approved
for flag, what in [('--mcp-config "$mcp"', "only the servers tools/mcp_config.py lists for that agent"),
                   ("--strict-mcp-config", "no other list of servers: not the owner's connectors or plugins' servers"),
                   ("--setting-sources project,local", "not the owner's user settings or the plugins that come with them")]:
    check(bool(execs) and all(flag in l for l in execs), f"every start line loads {what} ({flag})")
check('tools/mcp_config.py" "$agent"' in sa_txt, "the start script asks tools/mcp_config.py which servers the agent may use")
try:
    import mcp_config
    probs = mcp_config.problems(lab)
except Exception as e:  # fail closed
    mcp_config, probs = None, [f"tools/mcp_config.py cannot check the connectors ({e})"]
waits = [p for p in probs if getattr(mcp_config, "NOT_HERE", "\0") in p]
for p in waits:                                                    # safe: tools/mcp_config.py gives no agent a server then
    print("WAIT  connectors: " + p)
for p in probs:
    if p not in waits:
        check(False, "connectors: " + p)
if not probs:
    check(True, "connectors: every server in .mcp.json is named in team.toml with access, roles and why; roles list only "
                "their own servers' tools; no tool of a write server is pre-approved")

# 3d. models (why: book chapter 56): every role names
# an exact model, never an alias that moves to a new model on release day; the effort is written down and passed
for r in roles:
    fm, _ = frontmatter(os.path.join(adir, r + ".md"))
    mod = (fm or {}).get("model", "")
    check(re.fullmatch(r"claude-[a-z]+-\d+(-\d+)*", mod or "") is not None,
          f"{r}: the role file names an exact model ({mod or 'none'}), not an alias like opus or sonnet")
mcfg = CFG.get("models", {})
check(mcfg.get("effort") in ("low", "medium", "high", "xhigh", "max"), "team.toml [models] effort is a level (low, medium, high, xhigh, max)")
check(bool(re.fullmatch(r"\d+\.\d+\.\d+", str(mcfg.get("claude_code_checked", "")))), "team.toml [models] claude_code_checked names the Claude Code version the canaries passed on")
check(bool(execs) and all('--effort "$effort"' in l for l in execs), 'every start line passes the team\'s effort (--effort "$effort")')

# 3e. context and usage (why: book chapter 3): the rules
# reach every agent, trusted folder or not; an unattended run has a spend cap
check(bool(execs) and all("$rules" in l for l in execs) and "tools/session_rules.py" in sa_txt and "--append-system-prompt-file \"$LAB/AGENTS.md\"" in sa_txt,
      "every start line passes AGENTS.md when the folder is not trusted (tools/session_rules.py, $rules)")
try:
    bud = float(CFG.get("usage", {}).get("max_budget_usd", 0))
except (TypeError, ValueError):
    bud = 0
check(bud > 0, "team.toml [usage] max_budget_usd is a positive number (the spend cap of one unattended run)")
check(any(" -p " in l for l in execs) and all('--max-budget-usd "$budget"' in l for l in execs if " -p " in l),
      'an unattended start passes the spend cap (--max-budget-usd "$budget")')
check('tools/run_lock.py" take "$agent"' in sa_txt and 'run_lock.py" release "$agent"' in sa_txt,
      "a night start takes the member's lock and gives it back (tools/run_lock.py): one run per member at a time")

# 4. data folder inside the project, kept out of git; hidden folder present
dl = os.path.join(lab, "data")
check(os.path.isdir(dl) and not os.path.islink(dl), "data is a folder inside the project (nothing outside it is named)")
gi = open(os.path.join(lab, ".gitignore")).read().split() if os.path.isfile(os.path.join(lab, ".gitignore")) else []
check("/data/*" in gi or "/data/" in gi, "the data folder is kept out of git (.gitignore: /data/*)")
empty = os.path.isdir(dl) and not any(f != "README.md" for _, _, files in os.walk(store) for f in files)
if empty and not os.path.isdir(os.path.join(store, "hidden")):
    print("WAIT  the held-back data folder (data/hidden) is not there, and no data either: make it before the first table comes in (data/README.md)")
else:
    check(os.path.isdir(os.path.join(store, "hidden")), "the held-back data folder (data/hidden) exists")
adds = [os.path.realpath(p) for p in st.get("permissions", {}).get("additionalDirectories", [])]
check(not any(a == store or a.startswith(os.path.join(store, "hidden")) for a in adds),
      "no added directory opens the whole store or the held-back data")

# 4b. the held-back data never in git (why: book chapter 10,
# added for book chapter 11's note: Anthropic has seen Claude read a repository's history to find a test's answers). A bench
# (a git worktree) has a .git file, not a folder: it is read too; a git command that fails is a history not read, never a
# clean one (review B2, item 1, 3 Dec 2026: before, a bench was skipped and a failed command passed as clean)
if os.path.exists(os.path.join(lab, ".git")):
    import subprocess
    try:
        r_hist = subprocess.run(["git", "-C", lab, "log", "--all", "--format=", "--name-only"], capture_output=True, text=True, timeout=60)
        hist, hist_err = (r_hist.stdout.splitlines(), "") if r_hist.returncode == 0 else (None, (r_hist.stderr.strip().splitlines() or ["exit %d" % r_hist.returncode])[0])
    except Exception as e:
        hist, hist_err = None, str(e)
    leaked = sorted({h for h in (hist or []) if h.startswith(("data/hidden/", "data/hidden")) or "/hidden/" in h and h.endswith((".csv", ".parquet", ".txt"))})
    check(hist is not None and not leaked, "no held-back file was ever committed, in any branch or old commit (git history)"
          + (f": {', '.join(leaked[:3])}" if leaked else "") + (f": the history could not be read ({hist_err[:120]})" if hist is None else ""))

# 4c. who carries a job over several runs (tools/job_state.py looks before each of their runs): members this crew has
no_role = [m for m in CFG.get("state", {}).get("members", []) if m not in roles]
check(not no_role, "every member in team.toml [state] members has a role file" + (f" (none for: {', '.join(no_role)})" if no_role else ""))

# 5. study template
tp = os.path.join(lab, "work", "_template")
for f in ["QUESTION.md", "PROGRESS.md", "REPORT.md"]:
    check(os.path.isfile(os.path.join(tp, f)), f"study template has {f}")
if os.path.isfile(os.path.join(tp, "PROGRESS.md")):
    pt = open(os.path.join(tp, "PROGRESS.md")).read()
    for sec in ["## NOW", "## CHECKLIST", "## FAILED", "## LOG"]:
        check(sec in pt, f"PROGRESS template has {sec}")
if os.path.isfile(os.path.join(tp, "QUESTION.md")):
    qt = open(os.path.join(tp, "QUESTION.md")).read()
    check(re.search(r"^Status: draft$", qt, re.M) is not None, "QUESTION template starts as 'Status: draft' (only the owner marks it ready)")
    for sec in ["## The question", "## Why I ask", "## What the words mean", "## Settings", "## The answer I want", "## Data",
                "## Not part of this question", "## Answers to agents' questions"]:
        check(sec in qt, f"QUESTION template has {sec}")
if os.path.isfile(os.path.join(tp, "REPORT.md")):
    rt = open(os.path.join(tp, "REPORT.md")).read()
    check("| name | value | unit | file | how |" in rt, "REPORT template's table has the five columns (name, value, unit, file, how)")
sw = os.path.join(lab, "tools", "soft_words.txt")
check(os.path.isfile(sw) and sum(1 for l in open(sw) if l.strip() and not l.startswith("#")) >= 20,
      "tools/soft_words.txt lists the soft words a question must define")
for pr in ["start_nitpick_question.md", "start_interview.md"]:
    check(os.path.isfile(os.path.join(lab, "prompts", pr)), f"start message prompts/{pr} exists")

# 6. skills (Anthropic's authoring rules, plus the project's: Required first)
sdir = os.path.join(lab, ".claude", "skills")
skills = sorted(d for d in os.listdir(sdir) if os.path.isdir(os.path.join(sdir, d))) if os.path.isdir(sdir) else []
for sk in skills:
    skp = os.path.join(sdir, sk, "SKILL.md")
    if not os.path.isfile(skp):
        check(False, f"skill {sk}: has SKILL.md")
        continue
    fm, body = frontmatter(skp)
    if fm is None:
        check(False, f"skill {sk}: SKILL.md has a frontmatter block")
        continue
    name, desc = fm.get("name", ""), fm.get("description", "")
    check(name == sk, f"skill {sk}: name matches its folder")
    check(re.fullmatch(r"[a-z0-9-]{1,64}", name) is not None and "anthropic" not in name and "claude" not in name,
          f"skill {sk}: name is lowercase letters, digits and hyphens, at most 64, without reserved words")
    check(bool(desc) and len(desc) <= 1024, f"skill {sk}: description present, at most 1024 characters")
    check(re.match(r"^(I|You|We)\b", desc) is None, f"skill {sk}: description is in the third person")
    check("Use when" in desc or "Use whenever" in desc, f"skill {sk}: description says when to use it")
    check(len(body.splitlines()) < 500, f"skill {sk}: body under 500 lines ({len(body.splitlines())})")
    req, ex = body.find("## Required"), body.find("## Example")
    check(req >= 0 and (ex < 0 or req < ex), f"skill {sk}: Required steps come before examples")
    for ref in set(re.findall(r"\b([a-z0-9_-]+\.md)\b", body)):
        check(os.path.isfile(os.path.join(sdir, sk, ref)), f"skill {sk}: referenced file {ref} exists next to SKILL.md (one level deep)")

# 7. the disk: Tidy's rules well formed, and the trash locked against agents (book chapter 30)
try:
    import importlib
    tidy = importlib.import_module("tidy")
    tidy.LAB = lab
    bad = tidy.check_rules(verbose=False)
    check(not bad, "team.toml [tidy] rules are well formed and reach no path that is never deleted" + (f" ({bad[0]})" if bad else ""))
except Exception as e:  # fail closed
    check(False, f"team.toml [tidy] rules can be read by tools/tidy.py ({e})")
check("Edit(/.trash/**)" in deny, "deny rule: Edit of the trash (only the owner moves things there or empties it)")
check(any(p.rstrip("/") in ("./.trash", ".trash") for p in sb.get("filesystem", {}).get("denyWrite", [])),
      "sandbox denyWrite covers .trash (an agent's program cannot move anything there)")
gi = os.path.join(lab, ".gitignore")
gi_lines = [l.strip() for l in open(gi)] if os.path.isfile(gi) else []
check(all(x in gi_lines for x in (".trash/", "scratch/", "work/*/scratch/")), ".gitignore leaves out .trash/, scratch/ and work/*/scratch/")

# 8. the machine: the coding rules, the check after every edit, and the budget (book chapter 8)
check(os.path.isfile(os.path.join(lab, "docs", "CODING.md")), "docs/CODING.md exists (how the crew's programs use the machine)")
post = [h.get("command", "") for e in st.get("hooks", {}).get("PostToolUse", []) if "Edit" in e.get("matcher", "")
        for h in e.get("hooks", [])]
hook = os.path.join(lab, ".claude", "hooks", "check_code_hook.py")
check(any("check_code_hook.py" in c for c in post) and os.access(hook, os.X_OK),
      "a PostToolUse hook runs tools/check_code.py after every edit (.claude/hooks/check_code_hook.py)")
bud = CFG.get("budget", {})
check(all(isinstance(bud.get(k), (int, float)) and bud.get(k) > 0 for k in ("mem_mb", "minutes", "max_runs")),
      "team.toml [budget] gives mem_mb, minutes and max_runs, each above 0")

checklines.passed_note()
print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
sys.exit(1 if fails else 0)
