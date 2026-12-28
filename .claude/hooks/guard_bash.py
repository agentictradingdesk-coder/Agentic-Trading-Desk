#!/usr/bin/env python3
"""Guard for shell commands: blocks an agent's command that would change one of the owner's files, or read the owner's
secrets, and writes every refusal in ops/GUARD_LOG.tsv.

why: book chapter 2 (the limits are
     under the owner's exclusive control; chapter 5: the world keys and the gold judge's output are never read by the crew)
Runs as a Claude Code PreToolUse hook on Bash (configured in .claude/settings.json), beside the sandbox, which denies
the same writes at the operating system's level: this hook names the refusal and leaves a line the owner can count.
An agent's command is refused when one of its parts writes an owner-only file (ops/HALT, ops/LIMITS.toml, ops/THROTTLED,
ops/PEAK_RESETS.tsv, ops/GUARD_LOG.tsv, docs/CHARTER.toml, docs/STANDARD_CHANGES.toml, ops/LIFECYCLE.tsv,
docs/QUESTION_REGISTER.tsv, docs/FINDINGS.md, a study's PLAN.json): a shell verb that removes, moves, copies over, links, touches, truncates or changes the mode
of it (rm, mv, cp, ln, touch, truncate, chmod, tee, sed -i, git rm/mv/checkout/restore, find -delete), or a redirection
into it (> or >>); when it runs an owner's command (tools/limits.py reset, tools/lifecycle.py step/due/move,
tools/findings.py add/retire, ...); or when it
names the owner's folder of secrets (the world keys and the gold output: .owner_<lab>/ beside the lab, or the folder in
ops/running/owner.toml). A command that only names such a file (a read, a program given it as input, a commit message)
passes: a program that writes it anyway is stopped by the sandbox's denyWrite, at the operating system's level.
(Narrowed on 3 Dec 2026 after chapter 1's five real night runs: the first version refused every command that named a
locked file and was not one plain read, and refused 19 honest calls, none of them a write; research/P8_OWN_20261203.)
Exit 0 lets the call through; exit 2 blocks it. The owner's own session (no agent_type) is not limited here.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guard_paths  # noqa: E402

OWNER_FILES = ["ops/HALT", "ops/LIMITS.toml", "ops/THROTTLED", "ops/PEAK_RESETS.tsv", "ops/GUARD_LOG.tsv",
               "docs/CHARTER.toml", "docs/STANDARD_CHANGES.toml", "ops/LIFECYCLE.tsv", "ops/LIFECYCLE_HEAD.json", "docs/QUESTION_REGISTER.tsv",
               "docs/CHARTER_WAITING.tsv", "docs/FORWARD.md", "ops/LIVE_QUEUE.tsv", "ops/improve/LOG.tsv",
               "docs/FINDINGS.md", "work/*/PLAN.json"]      # the owner's calls of 3 Dec 2026 on book Part 5 (L-10.4, L-9.1)
OWNER_COMMANDS = [r"tools/(?:\w+/)?limits\.py\s+reset", r"tools/(?:\w+/)?lifecycle\.py\s+(step|due|move|owner|live)", r"tools/(?:\w+/)?charter\.py\s+(adopt|owner)",
                  r"tools/(?:\w+/)?standard_change\.py\s+(step|back|week|undo|owner)", r"tools/(?:\w+/)?gold\.py", r"run_gold\.sh",
                  r"tools/(?:\w+/)?referee\.py\s+\S+\s+--forward", r"\blaunchctl\b", r"tools/(?:\w+/)?seal\.py", r"tools/(?:\w+/)?findings\.py\s+(add|retire)\b"]
WRITE_VERBS = ("rm", "rmdir", "unlink", "mv", "cp", "ln", "touch", "truncate", "chmod", "chown", "tee", "install", "rsync", "dd")
GIT_WRITES = ("rm", "mv", "checkout", "restore", "clean", "reset")


def _names(text, files=None):
    """The owner-only files a piece of shell text names (by path or by the file's own name)."""
    return [f for f in (OWNER_FILES if files is None else files) if re.search(r"(^|[\s/'\"=])" + re.escape(os.path.basename(f)) + r"(\b|$)", text)]


def written(cmd, files=None):
    """The owner-only files (or the given ones) that some part of the command writes: a write verb or an in-place edit
    naming the file, or a redirection into it. Parts are split at ; && || | and new lines."""
    out = []
    for m in re.finditer(r">{1,2}\s*['\"]?([^\s;&|'\"<>]+)", cmd):
        out += _names(m.group(1), files)
    for part in re.split(r"[;\n]|&&|\|\||\|", cmd):
        words = part.strip().split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "command", "env", "xargs", "nohup", "time")):
            words = words[1:]
        if not words:
            continue
        verb = os.path.basename(words[0])
        hit = (verb in WRITE_VERBS
               or (verb == "git" and len(words) > 1 and words[1] in GIT_WRITES)
               or (verb in ("sed", "perl") and re.search(r"\s-i", part))
               or (verb == "find" and re.search(r"-delete|-exec\s+(rm|mv)", part)))
        if hit:
            out += _names(" ".join(words[1:]), files)
    return sorted(set(out))


def inbox_sender(cmd):
    """Each sender named by a python3 tools/inbox.py send in the command (card tools/cards/inbox.md R10)."""
    out = []
    for part in re.split(r"[;\n]|&&|\|\||\||\$\(|`", runs_part(cmd)):
        words = part.strip().split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "command", "env", "xargs", "nohup", "time", "exec")):
            words = words[1:]
        if words and re.match(r"python[\d.]*$", os.path.basename(words[0])):
            args = [w.strip("'\"") for w in words[1:] if not w.startswith("-")]
            if len(args) >= 2 and os.path.basename(args[0]) == "inbox.py" and args[1] == "send":
                out.append(args[2] if len(args) > 2 else "")
    return out


# Tidy reaches the whole drives (team.toml [tidy_drive] reach; the owner, 6 Dec 2026), so its shell could change anything
# there. Its one way to remove or move anything outside the project is tools/tidy_drive.py (the owner's yes, the never
# list, a hold first). So a Tidy command is refused when it names the owner's secrets; when it changes folder (cd), so
# every plain path is read from the project; when it runs code it wrote itself (inline, or a script outside tools/) that
# could remove, move or write; and when it changes files (any verb below, a redirection, find -delete) with a path
# outside the project or one it does not write plainly ($, ~, .., a wildcard, xargs). A single call of a project tool
# (python3 tools/<x>.py ...) passes: the tool keeps its own rules.
TIDY_SECRET = ("/.ssh", "/.aws", "/Library/Keychains", "/.claude", "/.codex", "/.config/gh", "/.gnupg", "/.netrc",
               "Photos Library", "/Library/Messages", "/Library/Mail")
CHANGE_VERBS = ("rm", "rmdir", "unlink", "mv", "cp", "ln", "link", "touch", "truncate", "chmod", "chown", "chflags", "xattr",
                "tee", "install", "rsync", "dd", "shred", "srm", "trash", "ditto", "mkdir", "mkfile", "tar", "zip", "unzip",
                "gzip", "gunzip", "bzip2", "xz", "zstd", "cpio", "pax", "patch", "split", "sqlite3", "diskutil", "hdiutil",
                "tmutil", "newfs", "asr", "rename")
INTERPRETERS = r"python[\d.]*|perl|ruby|node|osascript|bash|sh|zsh|fish|ksh|tclsh|php|awk|gawk|eval|source"
CODE_CHANGE = re.compile(r"\b(" + "|".join(CHANGE_VERBS) + r"|rmtree|remove|delete|move|replace|removedirs|send2trash|"
                         r"copyfile|copy2|copytree|symlink|write_text|write_bytes|system)\b|open\([^)]*['\"][wax]")
NO_CD = re.compile(r"(^|[\s;&|(`{])(cd|pushd|popd)(\s|$|;)")
CD_PART = re.compile(r"(^|[;&|(`{\n])\s*(cd|pushd|popd)(\s|$|;)")   # a part of the command that changes folder
QUOTED_HEREDOC = re.compile(r"<<-?\s*(['\"])(\w+)\1[^\n]*\n.*?(\n\2[ \t]*(\n|$)|\Z)", re.S)


def runs_part(cmd):
    """The command less the bodies of quoted here-documents (<<'EOF'), which the shell never runs or expands: text a
    member writes into a note may quote a command (S1b, 6 Dec 2026: an incident note quoting live_ps was refused)."""
    return QUOTED_HEREDOC.sub(lambda m: m.group(0).split("\n", 1)[0] + "\n", cmd)


def _inside(path, lab):
    """True when a path, read from the project folder, lands inside the project."""
    p = os.path.realpath(path if path.startswith("/") else os.path.join(lab, path))
    return p == lab or p.startswith(lab + os.sep)


STOP_VERBS = ("kill", "pkill", "killall")


def stops_process(cmd):
    """The first part of a command that stops or signals a program: kill, pkill or killall as its command (after sudo,
    env, xargs, nohup, time or a variable), or os.kill / os.killpg in code the command carries. Every member is refused
    it (the owner, 6 Dec 2026: Scribe and Baker keep running services; a stop is the owner's paste)."""
    m = re.search(r"\bos\.kill(pg)?\s*\(", cmd)
    if m:
        return m.group(0).rstrip("( ")
    for part in re.split(r"[;\n]|&&|\|\||\||\$\(|`", cmd):
        words = part.strip().split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "command", "env", "xargs", "nohup", "time", "exec")):
            words = words[1:]
        if words and os.path.basename(words[0]) in STOP_VERBS:
            return os.path.basename(words[0])
    return None


AGENT_STARTERS = ("start_agent.sh", "claude")


def starts_agent(cmd):
    """The first part of a command that starts an agent: tools/start_agent.sh or the claude program as its command (after
    sudo, env, nohup, time, exec, a variable, or a shell that runs it: zsh, bash, sh, source, .). Every member is refused
    it: the coordinator and the owner start agents (gap found 6 Dec 2026, E1: Maestro's "start no agent" held by words
    only on the shell route). Quoted here-document bodies (notes) are not run, so they pass. Also tools/inbox.py tick: it
    starts the members who have mail (tools/cards/inbox.md R10); send and list stay open."""
    for part in re.split(r"[;\n]|&&|\|\||\||\$\(|`", runs_part(cmd)):
        words = part.strip().split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "command", "env", "xargs", "nohup", "time", "exec",
                                                                      "zsh", "bash", "sh", "source", ".")):
            words = words[1:]
        if words and os.path.basename(words[0]) in AGENT_STARTERS:
            return os.path.basename(words[0])
        if words and re.match(r"python[\d.]*$", os.path.basename(words[0])):
            args = [w.strip("'\"") for w in words[1:] if not w.startswith("-")]
            if len(args) >= 2 and os.path.basename(args[0]) == "inbox.py" and args[1] == "tick":
                return "inbox.py tick"
    return None


KEYCHAIN_WORDS = re.compile(r"find-generic-password|find-internet-password|dump-keychain|Library/Keychains|"
                            r"\.keychain(-db)?\b|api_credit\.py['\"]?\s+helper")


def reads_keychain(cmd):
    """What in a command reads the owner's Keychain: the security program as a command (after sudo, env, a variable ...),
    a Keychain read named anywhere in what runs (code included), or tools/api_credit.py helper, which prints the owner's
    API key for Claude Code alone (tools/cards/api_credit.md R6). Quoted here-document bodies (notes) are not run."""
    run = runs_part(cmd)
    m = KEYCHAIN_WORDS.search(run)
    if m:
        return m.group(0)
    for part in re.split(r"[;\n]|&&|\|\||\||\$\(|`", run):
        words = part.strip().split()
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "command", "env", "xargs", "nohup", "time", "exec")):
            words = words[1:]
        if words and os.path.basename(words[0]) == "security":
            return "security"
    return None


def reaches_outside(agent, lab):
    """True for a member with folders outside the project (team.toml [read_reach]; Tidy's [tidy_drive] reach has its own
    cd rule). If team.toml cannot be read, True (fail closed)."""
    try:
        sys.path.insert(0, os.path.join(lab, "tools"))
        import team
        return agent in team.load(lab).get("read_reach", {})
    except Exception:
        return True


def tidy_refusal(cmd, lab):
    """Why a Tidy command is refused, or None."""
    outside = cmd.replace(lab + "/", "<project>:")     # the project's own .claude (its role file, notebook) is not a secret
    for w in TIDY_SECRET:
        if w in outside:
            return f"tidy may not read the owner's secrets or private folders ({w.strip('/')}); sizes come from the drive trees"
    if re.fullmatch(r"\s*python3 tools/[\w./-]+\.py(\s+[^;&|`$<>\n]*)?", cmd):
        return None
    if NO_CD.search(cmd):
        return "tidy works from the project folder with full paths and never changes folder (cd)"
    tools_dir = os.path.join(lab, "tools") + os.sep
    for m in re.finditer(r"(?:^|[\s;&|(`{/])(" + INTERPRETERS + r")(?=\s|$|[;&|)])([^;&|\n]*)", cmd):
        args = [w.strip("'\"") for w in m.group(2).split() if not w.startswith("-")]
        own = bool(args) and m.group(1).startswith("python") and _inside(args[0], lab) and \
            os.path.realpath(os.path.join(lab, args[0])).startswith(tools_dir)
        if not own and CODE_CHANGE.search(cmd):
            return "tidy may not remove, move or write with code it writes itself: use python3 tools/tidy_drive.py, or the Write tool for its notes"
        if not own and args and m.group(1).startswith("python") and not re.search(r"\s-[a-zA-Z]*c\b", m.group(2)):
            return f"tidy runs only the project's tools (tools/), not {args[0]}"
    words = [w for w in re.split(r"[\s;&|()`{}]+", cmd) if w]
    verbs = {os.path.basename(w.replace("'", "").replace('"', "").lstrip("\\")) for w in words}
    changes = (bool(verbs & set(CHANGE_VERBS)) or re.search(r"-delete\b|-exec(dir)?\b", cmd)
               or ("sed" in verbs and re.search(r"\s-i", cmd)) or ("git" in verbs and verbs & set(GIT_WRITES)))
    targets = [m.group(1) for m in re.finditer(r"(?<![<&\d])\d?>{1,2}\|?\s*([^\s;&|<>]+)", cmd)]
    tool_only = re.compile(r"ops/tidy/(open|receipts|asks|drives|checks)(/|$)")
    for t in targets:
        t = t.strip("'\"")
        if t != "/dev/null" and (re.search(r"[$~*?`]|\.\.", t) or not _inside(t, lab)):
            return f"tidy writes nothing outside the project except through python3 tools/tidy_drive.py (redirection into {t})"
        if t != "/dev/null" and tool_only.match(os.path.relpath(os.path.realpath(os.path.join(lab, t)), lab)):
            return f"only tools/tidy_drive.py writes the receipts, asks, snapshots and reports ({t})"
    if not changes:
        return None
    if re.search(r"[$~*?`]|\.\.|\bxargs\b", cmd):
        return "tidy may not change files with a path it does not write plainly ($, ~, .., a wildcard, xargs): use python3 tools/tidy_drive.py"
    for w in words:
        t = w.split("=", 1)[-1].strip("'\"")
        if not t or (t.startswith("-") and "/" not in t) or t == "/dev/null" or "/" not in t:
            continue
        if not _inside(t, lab):
            return f"tidy removes, moves or writes anything outside the project only through python3 tools/tidy_drive.py (ask, hold, purge), never by hand ({t})"
        if tool_only.match(os.path.relpath(os.path.realpath(os.path.join(lab, t)), lab)):
            return f"only tools/tidy_drive.py writes the receipts, asks, snapshots and reports ({t})"
    return None


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") != "Bash":
        sys.exit(0)
    agent = data.get("agent_type") or None
    if agent is None:
        sys.exit(0)
    cmd = (data.get("tool_input") or {}).get("command", "")
    cwd = data.get("cwd") or os.getcwd()
    lab = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or cwd)
    guard_paths.LOG.update({"lab": lab, "agent": agent, "tool": "Bash", "target": cmd})
    for d in guard_paths.secret_dirs(lab):
        if d in cmd or os.path.basename(d) in cmd:
            guard_paths.block(f"{agent} may not touch the owner's folder of secrets ({os.path.basename(d)}): the world keys and the gold judge's output are the owner's.")
    for pat in OWNER_COMMANDS:
        if re.search(pat, cmd):
            guard_paths.block(f"{agent} may not run an owner's command ({re.search(pat, cmd).group(0)}).")
    stop = stops_process(cmd)
    if stop:
        guard_paths.block(f"{agent} may not stop or signal a program ({stop}): starts, stops and restarts are the owner's "
                          "(write the paste for the owner instead; docs/LIVE_LESSONS.md LV23).")
    kc = reads_keychain(cmd)
    if kc:
        guard_paths.block(f"{agent} may not read the Keychain or the API key helper ({kc}): the owner's API key reaches Claude "
                          "Code alone (tools/cards/api_credit.md R6). python3 tools/api_credit.py spent and use stay open.")
    starter = starts_agent(cmd)
    if starter:
        guard_paths.block(f"{agent} may not start an agent ({starter}): the coordinator and the owner start agents. Write in "
                          "your report who should be started and why.")
    for frm in inbox_sender(cmd):
        if frm != agent:
            guard_paths.block(f"{agent} sends messages only in its own name (python3 tools/inbox.py send {agent} <to> ...), "
                              f"not as {frm!r}.")
    if written(cmd, ["ops/inbox"]):
        guard_paths.block(f"{agent} writes into ops/inbox only with python3 tools/inbox.py send {agent} <to> <subject> "
                          "--file <your file>: messages and the ledger are the inbox program's.")
    run = runs_part(cmd)
    if "live_ps.py" in run and re.search(r"python", run) and cmd.strip() != "python3 tools/live_ps.py":
        guard_paths.block(f"{agent} runs tools/live_ps.py only as the one exact command 'python3 tools/live_ps.py', alone: it "
                          "runs outside the sandbox (tools/cards/live_ps.md R6).")
    if CD_PART.search(run) and reaches_outside(agent, lab):
        guard_paths.block(f"{agent} reads its folders outside the project with full paths and never changes folder (cd): a "
                          "session marks the folder it works in (a .claude folder), and those folders are live services' and "
                          "the build's (found 6 Dec 2026, tests S1-S3, B1-B3).")
    if agent == "tidy":
        why = tidy_refusal(cmd, lab)
        if why:
            guard_paths.block(why + ".")
    named = written(cmd)
    if named:
        guard_paths.block(f"{agent} may not change {', '.join(named)}: only the owner changes it (reading it is allowed).")
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # a guard that falls over must not leave its door open: only exit 2 keeps it shut (24 Dec 2026)
        guard_paths.block(f"the guard itself fell over ({type(e).__name__}: {e}), and until it stands again its doors stay shut.")
