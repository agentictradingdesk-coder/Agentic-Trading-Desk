#!/usr/bin/env python3
"""Guard for the project: blocks a file tool call that touches a path the acting agent may not touch.

why: book chapter 2.
Runs as a Claude Code PreToolUse hook (configured in .claude/settings.json). Reads the hook's JSON on stdin:
tool_name, tool_input, cwd, and agent_type when the call comes from an agent (absent for the owner's own session).
Exit 0 lets the call through; exit 2 blocks it and shows the message on stderr to the agent.
This covers Claude's file tools only. Shell commands are limited by the sandbox and the deny rules in settings.json.
"""
import fnmatch
import json
import os
import re
import sys

WRITE_TOOLS = {"Edit", "Write", "NotebookEdit", "MultiEdit"}
READ_TOOLS = {"Read", "Grep", "Glob"}

# Where each agent may write (patterns relative to the project root): team.toml [crew.writes]. Every agent may also
# write its own notebook. If team.toml cannot be read, every agent's write is blocked (fail closed).
def load_writes(root):
    try:
        sys.path.insert(0, os.path.join(root, "tools"))
        import team
        return team.load(root)["crew"]["writes"]
    except Exception:
        return None


# Never written by any agent, whatever WRITES says.
NEVER_WRITE = ["team.toml", "work/*/QUESTION.md", "work/*/checks/*", "work/_template/*", "AGENTS.md", "CLAUDE.md",
               ".claude/settings*.json", ".claude/hooks/*", ".claude/agents/*", "tools/*", "prompts/*", "crew/*", "released/*", ".trash/*",
               # a study's plan seal: written only by the owner's hook (.claude/hooks/plan_seal_hook.py; the owner's call
               # of 3 Dec 2026 on the review of book Part 5, L-9.1)
               "work/*/PLAN.json"]
# The owner's switches and limits for the paper account (book chapter 57, Part 8): never written by any agent.
OWNER_ONLY = ["ops/HALT", "ops/LIMITS.toml", "ops/THROTTLED", "ops/THROTTLED/*", "ops/PEAK_RESETS.tsv", "ops/GUARD_LOG.tsv",
              # book chapter 61: the charter, its register, its waiting list and the forward verdicts (programs write them)
              "docs/CHARTER.toml", "docs/QUESTION_REGISTER.tsv", "docs/CHARTER_WAITING.tsv", "docs/FORWARD.md", "work/_drafts/*/DECIDED",
              # chapter 4: the ladder's ledger, the owner's queue, and each strategy's paper trades and stop line
              "ops/LIFECYCLE.tsv", "ops/LIFECYCLE_HEAD.json", "ops/LIVE_QUEUE.tsv", "work/*/paper/*",
              # chapter 5: the catalog of standard changes, their log, states, trials and week reports, a decided proposal
              "docs/STANDARD_CHANGES.toml", "ops/improve/*", "ops/improve/*/*", "work/_changes/*/DECIDED",
              # book chapter 42: what the desk knows, written by tools/findings.py add and retire, the owner's
              # (the owner's call of 3 Dec 2026 on the review of book Part 5, L-10.4)
              "docs/FINDINGS.md"]
NEVER_WRITE += OWNER_ONLY
# The checkers' own files are the one exception to work/*/checks/* for the agent that owns them.
OWN_CHECK_FILES = {"tally": "work/*/checks/tally_*.md", "nitpick": "work/*/checks/nitpick_*.md"}


LOG = {}


def secret_dirs(lab):
    """The owner's folders of secrets (book chapter 22): <lab>/../.owner_<lab name> (world keys, the gold judge's
    output) and any named in ops/running/owner.toml (keys_dir, gold_dir). No agent reads or writes them."""
    out = [os.path.join(os.path.dirname(lab), ".owner_" + os.path.basename(lab))]
    try:
        import tomllib
        with open(os.path.join(lab, "ops", "running", "owner.toml"), "rb") as fh:
            o = tomllib.load(fh)
        out += [os.path.expanduser(o[k]) for k in ("keys_dir", "gold_dir") if o.get(k)]
    except (OSError, ValueError, ImportError):
        pass
    return [os.path.realpath(d) for d in out]


def block(msg):
    """Refuse the call, and write the refusal in ops/GUARD_LOG.tsv (the owner's file; agents cannot write it)."""
    try:
        import datetime as _dt
        p = os.path.join(LOG.get("lab", os.getcwd()), "ops", "GUARD_LOG.tsv")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a") as fh:
            fh.write("\t".join([_dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), LOG.get("agent") or "owner",
                                LOG.get("tool", ""), " ".join(LOG.get("target", "").split())[:200], msg.replace("\t", " ")[:300]]) + "\n")
    except OSError as e:
        sys.stderr.write(f"(the guard log could not be written: {e})\n")
    sys.stderr.write("BLOCKED by the project's guard: " + msg + " Write in your report what you needed instead.\n")
    sys.exit(2)


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    if tool not in WRITE_TOOLS | READ_TOOLS:
        sys.exit(0)
    agent = data.get("agent_type") or None  # None: the owner's own session
    tin = data.get("tool_input") or {}
    cwd = data.get("cwd") or os.getcwd()
    lab = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or cwd)
    store = os.path.realpath(os.path.join(lab, "data"))
    hidden = os.path.join(store, "hidden")

    raw = tin.get("file_path") or tin.get("notebook_path") or tin.get("path") or cwd
    target = os.path.realpath(raw if os.path.isabs(raw) else os.path.join(cwd, raw))
    rel = os.path.relpath(target, lab)
    who = agent or "the owner's session"
    LOG.update({"lab": lab, "agent": agent, "tool": tool, "target": rel})

    if target == hidden or target.startswith(hidden + os.sep):
        block(f"{who} may not open the held-back data ({rel}).")
    if tool in WRITE_TOOLS and (target == store or target.startswith(store + os.sep)):
        block(f"{who} may not write into the data store ({rel}); only the project's programs do.")
    if agent is None:
        sys.exit(0)
    for d in secret_dirs(lab):
        if target == d or target.startswith(d + os.sep):
            block(f"{agent} may not open the owner's folder of secrets ({os.path.basename(d)}): the world keys and the gold judge's output are the owner's.")

    if tool in READ_TOOLS:
        if agent == "tidy":
            import guard_bash
            for w in guard_bash.TIDY_SECRET:
                if w in target and not (target == lab or target.startswith(lab + os.sep)):
                    block(f"tidy may not read the owner's secrets or private folders ({w.strip('/')}); sizes come from the drive trees.")
        if agent == "scout":
            if target.startswith(store + os.sep) or target == store:
                block("scout may not read the project's data (it reads untrusted web pages, so it gets no private data).")
            if rel.startswith(".claude/agent-memory/") and not rel.startswith(".claude/agent-memory/scout/"):
                block("scout may not read other agents' notebooks.")
        sys.exit(0)

    # writes by an agent
    if agent == "tidy" and re.match(r"ops/tidy/(open|receipts|asks|drives|checks)(/|$)", rel):
        block(f"tidy may not write {rel}: only tools/tidy_drive.py writes the receipts, asks, snapshots and reports.")
    if rel.startswith(".."):
        block(f"{agent} may not write outside the project ({target}).")
    if fnmatch.fnmatch(rel, f".claude/agent-memory/{agent}/*"):
        sys.exit(0)
    own = OWN_CHECK_FILES.get(agent)
    if own and fnmatch.fnmatch(rel, own):
        sys.exit(0)
    for pat in NEVER_WRITE:
        if fnmatch.fnmatch(rel, pat):
            block(f"{agent} may not change {rel}: only the owner changes it.")
    # A study is created by the owner (tools/new_study.py), so an agent may update a study's PROGRESS.md but never
    # create one (an agent did, in the skills' paired test of 1 Dec 2026).
    if fnmatch.fnmatch(rel, "work/*/PROGRESS.md") and not os.path.exists(target):
        block(f"{agent} may not create {rel}: only the owner creates a study (tools/new_study.py).")
    writes = load_writes(lab)
    if writes is None:
        block("the project's team.toml cannot be read, so no agent may write until it is fixed.")
    for pat in writes.get(agent, []):
        if fnmatch.fnmatch(rel, pat):
            sys.exit(0)
    block(f"{agent} may not write {rel}: its role file lists where it writes.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # a guard that falls over must not leave its door open: only exit 2 keeps it shut (24 Dec 2026)
        block(f"the guard itself fell over ({type(e).__name__}: {e}), and until it stands again its doors stay shut.")
