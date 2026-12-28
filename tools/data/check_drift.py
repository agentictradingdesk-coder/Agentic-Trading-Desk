#!/usr/bin/env python3
"""Compare the files a project shares with the empty project it was made from (starter/kit/). Prints SAME / DIFFERS / MISSING; exit 1 on any drift.

usage: python3 tools/check_drift.py <project folder> [<template folder>]   (template: the folder this file is in)
why: book chapter 19 (G3). Two documents that describe
one thing drift apart unless a program compares them (trading lab build log 18). Until a template tool (Copier) keeps
projects in step, this check says where they differ; the owner copies the fix one way or the other.
Shared: the rules, the core role files, the start messages, the reviewer, the guard and the code in tools/. Not shared:
team.toml, README.md, .claude/settings.json (its paths), role files only one project has, the project's soft words,
the question template (its Data line), the skills (a skill changes only after its paired test), the tests' fixtures,
the tool cards (each lab's cards carry its own review lines, whose fingerprints include that lab's own tests).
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
import filecmp
import os
import re
import sys

SHARED = [
    "AGENTS.md", "CLAUDE.md",
    ".claude/hooks/guard_paths.py", ".claude/hooks/plan_seal_hook.py",
    ".claude/agents/maestro.md", ".claude/agents/doc.md", ".claude/agents/scout.md", ".claude/agents/tally.md",
    ".claude/agents/nitpick.md",
    "crew/skeptic.md",
    "prompts/start_maestro.md", "prompts/start_doc.md", "prompts/start_scout.md", "prompts/start_tally.md",
    "prompts/start_nitpick.md", "prompts/start_nitpick_question.md", "prompts/start_interview.md", "prompts/start_skeptic.md",
    "tools/team.py", "tools/check_setup.py", "tools/check_progress.py", "tools/check_question.py", "tools/check_report.py",
    "tools/check_results.py", "tools/check_drift.py", "tools/new_study.py", "tools/run_skeptic.sh", "tools/soft_words.txt",
    "tools/tests/skeptic_lock_tests.sh", "tools/start_agent.sh", "tools/new_bench.py", "tools/tests/live_lock_test.sh", "tools/release.py", "tools/check_released.py", "tools/recount.py",
    "tools/seal.py", "tools/check_seal.py", "tools/final_test.py",
    "tools/check_close.py", "tools/lessons.py", ".claude/agents/archie.md", "prompts/start_archie.md",
    "work/_template/CLOSE.md", "tools/keep_record.py", "tools/session_record.py",
    "tools/trial.py", "docs/trials/_TEMPLATE.md", "tools/decisions.py", "tools/cost.py", "tools/new_team.py",
    "tools/mcp_config.py", "tools/mcp/notes_server.py", "tools/scan_text.py", "tools/lines.py", "tools/tool_audit.py", "tools/canary.py", "tools/versions.py", "tools/drill.py", "tools/session_rules.py", "tools/context_report.py",
    "tools/canary/sales.csv", "tools/canary/note.md", "tools/canary/sums.md", "tools/canary/notice.md",
    "released/README.md",
    "work/_template/PROGRESS.md", "work/_template/REPORT.md",
    "docs/KNOWN_RISKS.md", "docs/CONVENTIONS.md",
    "tools/tidy.py", "tools/check_code.py", "tools/run_budget.py", ".claude/hooks/check_code_hook.py",
    "tools/measures.py", "tools/make_world.py", "tools/referee.py", "tools/simulator.py", "work/_template/PROPOSAL.md",
    "tools/score.py", "tools/check_score.py", "tools/walk_forward.py",
    "tools/check_leaks.py", "tools/check_readings.py", "tools/blind.py", "tools/luck.py", "tools/spread.py", "tools/hope_words.txt", "tools/plan.py", "work/_template/PLAN.md", "tools/autopsy.py", "tools/trade.py", ".claude/skills/find-ideas/SKILL.md", "tools/paper.py", "tools/limits.py", "tools/charter.py", "tools/size.py", "tools/stop_rule.py", "tools/findings.py", "prompts/start_next_question.md", "work/_drafts/README.md", "tools/check_trace.py", "docs/BUILDING_TOOLS.md", "tools/cards/_TEMPLATE.md", "tools/model_io.py", "tools/team_design.py",
    "tools/desk.py", "tools/check_thread.py", "work/_template/THREAD.md", "prompts/start_doc_desk.md", "prompts/start_nitpick_review.md",
    ".claude/agents/tidy.md", "prompts/start_tidy.md", "docs/CODING.md",
]


# what keeps a team running by itself: compared only when the empty project has it
RUNNING = [
    "tools/inbox.py", "tools/run_lock.py", "tools/run_watchdog.py", "tools/board.py", "tools/flow_check.py", "tools/learning_check.py",
    "tools/scratch_check.py", "tools/key_check.py", "tools/read_reach.py", "tools/clock.py", "tools/proc/proc_keeper.py",
    "tools/proc/seats/caretaker.py", ".claude/agents/caretaker.md", "prompts/start_caretaker.md", "prompts/start_inbox.md",
    "docs/procedures/CARETAKER_PROCEDURES.md",
]


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    project = os.path.abspath(sys.argv[1])
    template = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(_TOOLFILE))
    drift = 0
    for rel in SHARED + [r for r in RUNNING if os.path.isfile(os.path.join(template, r))]:
        a, b = os.path.join(template, rel), os.path.join(project, rel)
        if not os.path.isfile(a):
            print(f"MISSING in the template  {rel}")
            drift += 1
        elif not os.path.isfile(b) and os.path.isfile(os.path.join(project, "docs", "TEAM_DESIGN.md")) and re.fullmatch(r"(\.claude/agents/\w+\.md|prompts/start_\w+\.md)", rel):
            print(f"LEFT OUT {rel} (a template role this team's design does not keep: docs/TEAM_DESIGN.md)")
        elif not os.path.isfile(b):
            print(f"MISSING in the project   {rel}")
            drift += 1
        elif filecmp.cmp(a, b, shallow=False):
            print(f"SAME     {rel}")
        else:
            print(f"DIFFERS  {rel}")
            drift += 1
    print(f"\n{drift} shared files differ or are missing" if drift else "\nno drift: every shared file is the same")
    sys.exit(1 if drift else 0)


if __name__ == "__main__":
    main()
