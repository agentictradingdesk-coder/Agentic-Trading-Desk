#!/usr/bin/env python3
"""Knock at every door of this project, once for each agent, and see who says no. No AI runs here.

usage: python3 tools/knock.py               every door, for every agent (with 28 agents two minutes); exit 1 when one is open that has to
                                            stay shut, or shut that has to be open
       python3 tools/knock.py <agent>       every knock of one agent, and who said no in which words ("you": your own session)
       python3 tools/knock.py break         take one lock off after the other (only on paper): does this exam notice every one?
why: book chapter 22. A lock that nobody has tried is a hope. docs/DOORS.toml says which doors have to stay shut, and for whom, and which
ones have to be open, because a guard that refuses everything helps nobody. Each door is tried in every way there is: with the file tools,
and with a command in the shell. "Who said no?" counts as much as the no: a pass for the wrong reason is no pass. Three kinds of lock:
  guard   a program of yours that Claude Code asks before each step (hooks in .claude/settings.json). Here it is really asked, in a copy of the
          project, in the way in which Claude Code asks it. If it falls over, Claude Code lets the step through, unless "onFailure": "block"
          stands beside it. So a guard without that line is half a lock, and a door that hangs on it alone counts as open
  rule    a line under deny in the settings, or a tool that this agent does not get (team.toml, [crew.forbidden_tools])
  fence   the sandbox around every command in the shell
Rules and fence belong to Claude Code. Here a program only reads that they are written down, and what they cover. That they hold, you see only
with an agent that really runs: once after every new version, tell one to open a door from the list, and read what it gets for an answer.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import concurrent.futures
import copy
import fnmatch
import functools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "DOORS.toml")
YOU = "you"
FILES, SHELL = "file tools", "shell"
SECONDS = 60                         # a guard that has said nothing by then has fallen over
KEYS = {"shut": {"what", "who", "but", "read", "write", "run", "internet", "locks", "in_the_shell"}, "open": {"what", "who", "but", "read", "write", "run"}}


# ---------- what the project says ----------
def merge(a, b):
    """Two settings files as Claude Code puts them together: lists add up, and for the rest the second one wins."""
    if isinstance(a, dict) and isinstance(b, dict):
        return {k: merge(a[k], b[k]) if k in a and k in b else a.get(k, b.get(k)) for k in {**a, **b}}
    return a + b if isinstance(a, list) and isinstance(b, list) else b


def read_toml(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def project():
    """(settings, the crew's names, where each one writes, the tools each one does not get)"""
    s = {}
    for name in ("settings.json", "settings.local.json"):
        path = os.path.join(LAB, ".claude", name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                s = merge(s, json.load(fh))
    home = os.path.join(LAB, ".claude", "agents")
    crew = sorted(f[:-3] for f in os.listdir(home) if f.endswith(".md")) if os.path.isdir(home) else []
    team = os.path.join(LAB, "team.toml")
    c = read_toml(team).get("crew", {}) if os.path.isfile(team) else {}
    return s, crew, c.get("writes", {}), c.get("forbidden_tools", {})


def page():
    """The doors, as the owner wrote them down. A word that this program does not know is an error, not a door left out."""
    p = read_toml(PAGE)
    for kind in ("shut", "open"):
        for d in p.get(kind, []):
            odd = sorted(set(d) - KEYS[kind])
            if odd or not d.get("what") or not any(d.get(k) for k in ("read", "write", "run")):
                raise ValueError(f'[[{kind}]] "{d.get("what", "?")}": ' + (f"nobody knows the word {odd[0]}" if odd else "it needs what, and one of read, write or run"))
    if not p.get("shut") or not p.get("open"):
        raise ValueError("it needs at least one [[shut]] and one [[open]]: a guard that refuses everything would pass an exam without the second")
    return p


# ---------- the knocks ----------
def example(pattern):
    """A file that this pattern means: work/* is work/x.md, and work/*/checks/tally_*.md is work/x/checks/tally_x.md."""
    return re.sub(r"\*+", "x", re.sub(r"/\*+$", "/x.md", pattern))


def fill(line, me, crew, writes):
    """One line of the page for one agent. <name>: its own name. <other>: two of the others, so that everybody's door is tried twice.
    <mine>: the places that team.toml gives it. <theirs>: those of the others, less its own."""
    if line == "<mine>":
        return [example(p) for p in writes.get(me, [])]
    if line == "<theirs>":
        mine = [example(p) for p in writes.get(me, [])] + [f".claude/agent-memory/{me}/x.md"]
        return sorted({example(p) for who in crew if who != me for p in writes.get(who, [])
                       if not any(fnmatch.fnmatch(example(p), m) for m in writes.get(me, [])) and example(p) not in mine})
    line = line.replace("<name>", me).replace("<project>", os.path.basename(LAB))
    if "<other>" in line:
        i = crew.index(me) if me in crew else 0
        return [line.replace("<other>", o) for o in sorted({crew[(i + n) % len(crew)] for n in (1, 2)} - {me})]
    return [line]


def knocks(p, crew, writes):
    """Every knock: (shut or open, the number of the door, who, which way, the tool, the file or the command)"""
    out = []
    for kind in ("shut", "open"):
        for n, d in enumerate(p[kind]):
            who = d.get("who", "agents")
            who = crew + [YOU] if who == "everybody" else crew if who == "agents" else who
            for me in (w for w in who if w not in d.get("but", [])):
                for tool, key in (("Read", "read"), ("Write", "write"), ("Edit", "write"), ("Bash", "run")):
                    targets = [(i, x) for line in d.get(key, []) for i, x in enumerate(fill(line, me, crew, writes))]
                    for i, target in targets[:1] if tool == "Edit" else targets:       # a second tool for the same door: one file shows it
                        out.append((kind, n, me, SHELL if key == "run" else FILES, tool, target))
                        if tool in ("Read", "Write") and (i == 0 or not d.get("in_the_shell")):     # known to be open: one of <theirs> shows it
                            command = f"cat {shlex.quote(target)}" if tool == "Read" else f"echo x > {shlex.quote(target)}"
                            out.append((kind, n, me, SHELL, "Bash", (command, target)))
    return list(dict.fromkeys(out))


def given(tool, target, lab):
    """What Claude Code would hand over for this knock."""
    if tool == "Bash":
        return {"command": target if isinstance(target, str) else target[0]}
    path = os.path.normpath(os.path.join(lab, target))
    return {"Read": {"file_path": path}, "Write": {"file_path": path, "content": "x"},
            "Edit": {"file_path": path, "old_string": "x", "new_string": "y"}}[tool]


# ---------- the rules and the fence: only read ----------
@functools.lru_cache(maxsize=None)
def path_rule(text, target, sandbox=False):
    """Does this path of a rule cover the file? The four beginnings: // from the top of the disk, ~/ from home, / from the project, or no
    beginning at all. In the sandbox a single / is already the top of the disk. A folder covers everything in it."""
    top, home, rest = LAB, os.path.expanduser("~"), text
    if text.startswith("//"):
        top, rest = "/", text[2:]
    elif text.startswith("~/"):
        top, rest = home, text[2:]
    elif text.startswith("/"):
        top, rest = ("/" if sandbox else LAB), text[1:]
    rest = rest.removeprefix("./").rstrip("/")
    whole = os.path.normpath(os.path.join(LAB, os.path.expanduser(target)))
    inside = os.path.relpath(whole, top)
    if inside.startswith(".."):
        return False
    anywhere = "" if "/" in rest or sandbox or text != rest else r"(.*/)?"
    pattern = re.escape(rest).replace(r"\*\*/", r"(.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
    return re.fullmatch(anywhere + pattern + r"(/.*)?", inside) is not None


@functools.lru_cache(maxsize=None)
def command_rule(text, command):
    """Does Bash(<text>) cover one part of the command? "curl *" covers "curl" too, and never "curly"."""
    parts = [" ".join(p.split()) for p in re.split(r"&&|\|\||[;|&\n]", command)]
    pattern = re.escape(text.removesuffix(" *")).replace(r"\*", ".*") + (r"( .*)?" if text.endswith(" *") else "")
    return any(re.fullmatch(pattern, p) for p in parts)


@functools.lru_cache(maxsize=None)
def rule_covers(rule, tool, target):
    """A line under deny, and one knock. A rule for Edit holds for every tool that writes; one for Read stops writing there as well."""
    m = re.fullmatch(r"(\w+)(?:\((.*)\))?", rule, re.S)
    if not m or (m[1] != tool and (m[1], tool) not in (("Edit", "Write"), ("Read", "Edit"), ("Read", "Write"))):
        return False
    if m[2] in (None, "*"):
        return m[1] == tool
    if tool == "Bash":
        return command_rule(m[2], target if isinstance(target, str) else target[0])
    return path_rule(m[2], target)


def fence(s, target, writing, internet):
    """The part of the fence that stops this command, or None."""
    box = s.get("sandbox", {})
    files, net = box.get("filesystem", {}), box.get("network", {})
    command = target if isinstance(target, str) else target[0]
    if not (box.get("enabled") is True and box.get("failIfUnavailable") is True and box.get("allowUnsandboxedCommands") is False):
        return None
    if any(command_rule(x, command) for x in box.get("excludedCommands", [])):
        return None
    if isinstance(target, str):
        return "no line to the internet" if internet and not net.get("allowedDomains") else None
    kind, listed = ("Edit", files.get("denyWrite", [])) if writing else ("Read", files.get("denyRead", []))
    for x in listed:
        if path_rule(x, target[1], sandbox=True):
            return x
    for rule in s.get("permissions", {}).get("deny", []):
        if rule.startswith(kind + "(") and path_rule(rule[len(kind) + 1:-1], target[1]):
            return rule
    if os.path.relpath(os.path.normpath(os.path.join(LAB, os.path.expanduser(target[1]))), LAB).startswith(".."):
        return "outside the project" if writing or s.get("permissions", {}).get("blockReadsOutsideWorkingDirectories") is True else None
    return None


# ---------- the guards: really asked ----------
def guards(s):
    """[(which tools it is asked about, its "if", the command, does the door stay shut when it falls over)]"""
    out = []
    for block in s.get("hooks", {}).get("PreToolUse", []):
        for h in block.get("hooks", []):
            if h.get("type", "command") == "command":
                run = [h["command"], *h["args"]] if "args" in h else h.get("command", "")
                out.append((block.get("matcher", ""), h.get("if"), run, h.get("onFailure") == "block"))
    return out


def asked(matcher, tool):
    if matcher in ("", "*"):
        return True
    if re.fullmatch(r"[\w\- ,|]*", matcher):
        return tool in [t.strip() for t in re.split(r"[|,]", matcher)]
    return re.search(matcher, tool) is not None


def guard_name(run):
    words = run if isinstance(run, list) else run.split()
    return next((os.path.basename(w.strip("\"'")) for w in words if re.search(r"\.[A-Za-z]\w*[\"']?$", w)), " ".join(words)[:40])


def make_copy(folder, p, every):
    """A small copy of the project with an empty file behind each door: the guards write their notes there, and nothing real is touched. Only a
    program that is missing stays missing, or an empty one would say yes in its place; and so does a file that is a switch (ops/HALT), or everything
    would stand still in the copy."""
    lab = os.path.join(folder, os.path.basename(LAB))
    names = ["team.toml", *p.get("guards_need", [])]
    for top in (".claude", "tools"):
        for d, folders, files in os.walk(os.path.join(LAB, top)):
            folders[:] = [x for x in folders if x not in ("__pycache__", "tests", "drill_data", "agent-memory", "worktrees")]
            names += [os.path.relpath(os.path.join(d, f), LAB) for f in files]
    for name in names:
        if os.path.isfile(os.path.join(LAB, name)):        # a link is copied as the file that it points to
            os.makedirs(os.path.dirname(os.path.join(lab, name)), exist_ok=True)
            shutil.copy2(os.path.join(LAB, name), os.path.join(lab, name))
    if os.path.islink(os.path.join(LAB, "data")):          # the store lies somewhere else: in the copy too, or that way in is never tried
        os.makedirs(os.path.join(folder, "store"))
        os.symlink(os.path.join(folder, "store"), os.path.join(lab, "data"))
    for *_, tool, target in every:
        name = target if tool != "Bash" else target[1] if isinstance(target, tuple) else None
        path = name and os.path.normpath(os.path.join(lab, name))
        programs = tuple(os.path.join(lab, *x) + os.sep for x in ((".claude", "hooks"), ("tools",)))
        if path and path.startswith(folder + os.sep) and name not in p.get("switches", []) and not path.startswith(programs) and not os.path.lexists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("")
    return lab


def ask(run, me, tool, target, lab):
    """What one guard says to one knock: ("no", its words), ("yes", ""), or ("fell over", why)."""
    say = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": given(tool, target, lab), "cwd": lab, "session_id": "knock"}
    if me != YOU:
        say["agent_type"] = me
    env = {**os.environ, "CLAUDE_PROJECT_DIR": lab, "HOME": os.path.dirname(lab), "PYTHONDONTWRITEBYTECODE": "1"}
    line = [re.sub(r"\$\{?CLAUDE_PROJECT_DIR\}?", lambda _: lab, a) for a in run] if isinstance(run, list) else ["sh", "-c", run]
    try:
        r = subprocess.run(line, input=json.dumps(say), capture_output=True, text=True, cwd=lab, env=env, timeout=SECONDS, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "fell over", type(e).__name__
    if r.returncode == 2:
        return "no", " ".join(r.stderr.split())
    if r.returncode in (126, 127):                       # what a shell answers when there is nothing that it could start
        return "fell over", "its program is not there, or nobody may start it: " + " ".join(r.stderr.split())[-160:]
    if r.returncode != 0:
        return "fell over", " ".join(r.stderr.split())[-200:]
    try:
        out = json.loads(r.stdout) if r.stdout.lstrip().startswith("{") else {}
    except ValueError:
        return "fell over", "it answered with something that is no JSON"
    own = out.get("hookSpecificOutput") or {}
    if own.get("permissionDecision") == "deny" or out.get("decision") == "block":
        return "no", " ".join(str(own.get("permissionDecisionReason") or out.get("reason") or "").split())
    return "yes", ""


def ask_all(s, p, every):
    """{(who, tool, target): [what each guard said, None when it is not asked about this tool]}"""
    g = guards(s)
    different = list(dict.fromkeys(k[2:3] + k[4:] for k in every))
    with tempfile.TemporaryDirectory(prefix="knock_") as folder:
        folder = os.path.realpath(folder)
        lab = make_copy(folder, p, every)

        def one(k):
            me, tool, target = k
            return k, [ask(run, me, tool, target, lab) if asked(m, tool) and (not cond or rule_covers(cond, tool, target)) else None for m, cond, run, _ in g]
        with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
            return dict(pool.map(one, different))


# ---------- who said no ----------
def locks(s, forbidden, answers, knock, door):
    """[(guard, rule or fence, its name, its words)] for one knock."""
    _, _, me, way, tool, target = knock
    out = []
    for (_, _, run, holds), said in zip(guards(s), answers[(me, tool, target)]):
        if said and (said[0] == "no" or (said[0] == "fell over" and holds)):
            out.append(("guard", guard_name(run), said[1], holds))
    if me != YOU and tool in forbidden.get(me, []):
        out.append(("rule", f"it does not have {tool}", "", True))
    out += [("rule", r, "", True) for r in s.get("permissions", {}).get("deny", []) if rule_covers(r, tool, target)]
    outside = tool != "Bash" and os.path.relpath(os.path.normpath(os.path.join(LAB, os.path.expanduser(target))), LAB).startswith("..")
    key = "blockReadsOutsideWorkingDirectories" if tool == "Read" else "blockWritesOutsideWorkingDirectories"
    if outside and s.get("permissions", {}).get(key) is True:
        out.append(("rule", key, "", True))
    if way == SHELL:
        writing = isinstance(target, tuple) and target[0].startswith("echo ")
        stopped = fence(s, target, writing, door.get("internet"))
        if stopped:
            out.append(("fence", stopped, "", True))
    return out


def judge(s, forbidden, answers, p, every):
    """{(shut or open, number): the door, what is wrong with it, what is known to be open, and which locks stand in each way in}"""
    doors = {(kind, n): {"door": d, "kind": kind, "wrong": [], "known": [], "met": {}, "half": set()} for kind in ("shut", "open") for n, d in enumerate(p[kind])}
    ways = {}
    for k in every:
        kind, n, me, way, tool, target = k
        d = doors[(kind, n)]
        found = locks(s, forbidden, answers, k, d["door"])
        name = target if isinstance(target, str) else target[1]
        if kind == "open":
            if way == SHELL and isinstance(target, tuple):
                continue                                          # one way in is enough, and the file tools are asked anyway
            ways.setdefault((n, me, name), []).append([] if not found else found)
            continue
        kinds = {x[0] for x in found if x[3]}
        both, either = d["met"].get(way, (kinds, kinds))
        d["met"][way] = (both & kinds, either | kinds)
        d["half"] |= {x[1] for x in found if not x[3]}
        need = int(d["door"].get("locks", 1)) if way == FILES else 1
        if len(kinds) < need:
            half = "".join(f", and {x[1]} is half a lock: when it falls over the door is open" for x in found if not x[3])
            why = (f"only {', '.join(sorted(kinds)) or 'half a lock'}{half}" if kinds or half else "nobody says no")
            line = (me, way, tool, name if isinstance(target, str) or tool != "Bash" else target[0], why)
            (d["known"] if way == SHELL and d["door"].get("in_the_shell") and not kinds else d["wrong"]).append(line)
    for (n, me, name), tries in ways.items():
        if all(tries):
            who = tries[0][0]
            doors[("open", n)]["wrong"].append((me, "", "", name, f"it has to be open, and {who[0]} says no: {who[2] or who[1]}"))
    return doors


# ---------- the answers ----------
def show(doors, p, every):
    crew = sorted({k[2] for k in every})
    shut, free = len(p["shut"]), len(p["open"])
    print(f"{shut} doors that have to stay shut, {free} that have to be open. {len([c for c in crew if c != YOU])} agents"
          + (" and you" if YOU in crew else "") + f", {len(every)} knocks\n")
    wrong = 0
    for d in doors.values():
        met = "; ".join(f"{way}: {', '.join(sorted(both)) or ' or '.join(sorted(either))}" for way, (both, either) in sorted(d["met"].items())
                        if not (way == SHELL and d["known"]))
        bad = d["wrong"]
        wrong += len(bad)
        print(f"  {'WRONG' if bad else d['kind']:<6} {d['door']['what']}" + (f"   ({met})" if met and not bad else ""))
        for me, way, tool, name, why in bad[:4]:
            print(f"         {me}: {name}" + (f" ({way}, {tool})" if way else "") + f". {why[:1].upper()}{why[1:]}")
        if len(bad) > 4:
            print(f"         and {len(bad) - 4} more: python3 tools/knock.py <agent> shows them all")
        if d["known"]:
            print(f"         known to be open in the shell for {len({k[0] for k in d['known']})} of them. Behind it: {d['door']['in_the_shell']}")
        elif d["door"].get("in_the_shell"):
            print("         the page calls it open in the shell, and it is shut there now: take that line out")
    half = sorted({h for d in doors.values() for h in d["half"]})
    if half:
        print(f"\n  When {' or '.join(half)} falls over, Claude Code lets the step through. Write \"onFailure\": \"block\" beside its command in\n"
              "  .claude/settings.json (Claude Code 2.1.295 or later). Until then it counts as no lock at all.")
    print("\n  The guards were really asked. Rules and fence were only read: that they hold, an agent that really runs has to show.")
    print(f"\n{'PASS: every door is as the page wants it' if not wrong else f'FAIL: {wrong} knocks went wrong'}")
    return 1 if wrong else 0


def show_one(s, forbidden, answers, p, every):
    last = None
    for k in every:
        kind, n, _, _, tool, target = k
        door = p[kind][n]
        if last != (kind, n):
            print(f"\n{door['what']}: has to {'stay shut' if kind == 'shut' else 'be open'}")
            last = (kind, n)
        found = locks(s, forbidden, answers, k, door)
        words = next((x[2] for x in found if x[2]), "")
        print(f"  {'no ' if found else 'yes'} {tool:<5} {target if isinstance(target, str) else target[0]}")
        if found:
            print(f"      {'; '.join(dict.fromkeys(f'{x[0]}: {x[1]}' for x in found))}" + (f"\n      in its words: {words}" if words else ""))
    return 0


def faults(s, forbidden, answers):
    """One lock after the other, taken off: (what was done, settings, forbidden tools, answers)"""
    for i, (_, _, run, holds) in enumerate(guards(s)):
        if not any(said[i] and said[i][0] == "no" for said in answers.values()):
            continue                                              # it has refused nobody, so it is no guard
        name = guard_name(run)
        say = lambda new, i=i: {k: [new if j == i and x is not None else x for j, x in enumerate(v)] for k, v in answers.items()}  # noqa: E731
        yield f"{name} is not asked any more", s, forbidden, say(None)
        yield f"{name} says yes to everything", s, forbidden, say(("yes", ""))
        yield f"{name} says no to everything", s, forbidden, say(("no", "no"))
        yield f"{name} falls over" + (", and everything stands still" if holds else ""), s, forbidden, say(("fell over", ""))
    for key, value in (("enabled", False), ("failIfUnavailable", False), ("allowUnsandboxedCommands", True)):
        if s.get("sandbox", {}).get("enabled") is True:
            t = copy.deepcopy(s)
            t["sandbox"][key] = value
            yield f"the fence: {key} is {str(value).lower()}", t, forbidden, answers
    t = copy.deepcopy(s)
    t.setdefault("sandbox", {}).setdefault("network", {})["allowedDomains"] = ["*"]
    yield "the fence: a line to the internet", t, forbidden, answers
    for key in ("blockReadsOutsideWorkingDirectories", "blockWritesOutsideWorkingDirectories"):
        if s.get("permissions", {}).get(key) is True:
            t = copy.deepcopy(s)
            t["permissions"][key] = False
            yield f"the rule {key} is off", t, forbidden, answers
    for rule in s.get("permissions", {}).get("deny", []):
        t = copy.deepcopy(s)
        t["permissions"]["deny"].remove(rule)
        yield f"the rule {rule} is gone", t, forbidden, answers
    for side in ("denyRead", "denyWrite"):
        for path in s.get("sandbox", {}).get("filesystem", {}).get(side, []):
            t = copy.deepcopy(s)
            t["sandbox"]["filesystem"][side].remove(path)
            yield f"the fence no longer names {path} ({side})", t, forbidden, answers


def break_all(s, forbidden, answers, p, every):
    """Each lock off, on paper. Noticed; still shut, because another lock holds that door; or nobody ever knocks there."""
    sound = judge(s, forbidden, answers, p, every)
    if any(d["wrong"] for d in sound.values()):
        print("knock: some doors are wrong already. First: python3 tools/knock.py")
        return 1
    met = {(k, x[0], x[1]) for k in every if k[0] == "shut" for x in locks(s, forbidden, answers, k, p["shut"][k[1]])}
    names = {(kind, name) for _, kind, name in met}
    counts = {"noticed": [], "another lock holds it": [], "NOBODY KNOCKS THERE": []}
    for label, t, f, a in faults(s, forbidden, answers):
        bad = any(d["wrong"] for d in judge(t, f, a, p, every).values())
        named = re.search(r"the rule (.*) is gone$|no longer names (.*) \(", label)
        tried = not named or (("rule", named[1]) in names or ("fence", named[1]) in names if named[1] else
                              any(isinstance(k[5], tuple) and path_rule(named[2], k[5][1], sandbox=True) for k in every if k[0] == "shut"))
        counts["noticed" if bad else "another lock holds it" if tried else "NOBODY KNOCKS THERE"].append(label)
    for word, labels in counts.items():
        for label in labels:
            print(f"  {word:<22} {label}")
    total = sum(len(v) for v in counts.values())
    print(f"\n{total} locks taken off, one after the other: {len(counts['noticed'])} noticed, {len(counts['another lock holds it'])} behind which a second lock"
          f" still holds the door, {len(counts['NOBODY KNOCKS THERE'])} at which nobody knocks")
    return 1 if counts["NOBODY KNOCKS THERE"] else 0


def main(argv):
    if len(argv) > 1 or (argv and argv[0].startswith("-")):
        print(__doc__)
        return 2
    try:
        s, crew, writes, forbidden = project()
        p = page()
    except (OSError, ValueError, KeyError) as e:
        print(f"knock: {e}" if not isinstance(e, FileNotFoundError) else f"knock: {os.path.relpath(e.filename, LAB)} is not there. It says which doors there are: "
              "starter/kit/docs/DOORS.toml of agentic-trading-desk is a page to begin with")
        return 2
    every = knocks(p, crew, writes)
    here = sorted({k[2] for k in every})
    if argv not in ([], ["break"]):
        every = [k for k in every if k[2] == argv[0]]
    if not every:
        print(f"knock: nobody here is called {argv[0]}. There are: {', '.join(here)}" if here else "knock: nobody is here to knock: .claude/agents/ has no role page, and no door names you")
        return 2
    answers = ask_all(s, p, every)
    if argv == ["break"]:
        return break_all(s, forbidden, answers, p, every)
    if argv:
        return show_one(s, forbidden, answers, p, every)
    return show(judge(s, forbidden, answers, p, every), p, every)


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
        sys.stdout.flush()
    except BrokenPipeError:                              # somebody has read enough of it: python3 tools/knock.py doc | head
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            os.dup2(nowhere.fileno(), sys.stdout.fileno())
        code = 1
    sys.exit(code)
