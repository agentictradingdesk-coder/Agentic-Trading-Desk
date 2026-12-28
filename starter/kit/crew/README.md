# The crew

Each team member is one file in `.claude/agents/`, because that is the only place Claude Code looks for them. The folder
starts with a dot, so a file browser may hide it (macOS: Cmd + Shift + . shows it). Those files are the truth; this list is
a copy to find them by. It is the starting crew: a team made with tools/new_team.py --design gets its own roles.

| Member | What it does | Role file | Start message |
|---|---|---|---|
| Maestro | Plans the work, starts the others, writes the morning report; does no research | .claude/agents/maestro.md | prompts/start_maestro.md |
| Doc | Does the work of one study at a time, from the data | .claude/agents/doc.md | prompts/start_doc.md |
| Nitpick | Checks a question before work starts, and the work after each session | .claude/agents/nitpick.md | prompts/start_nitpick.md |
| Tally | Recounts every number in a report from the files it came from | .claude/agents/tally.md | prompts/start_tally.md |
| Scout | Finds how professionals handle a problem, on the web only | .claude/agents/scout.md | prompts/start_scout.md |
| Caretaker | Takes the cases the keeper cannot repair: finds the cause, proposes the repair | .claude/agents/caretaker.md | prompts/start_caretaker.md |
| Archie | Files the lessons from each finished study | .claude/agents/archie.md | prompts/start_archie.md |
| Tidy | Looks after disk space; plans what may go, deletes nothing | .claude/agents/tidy.md | prompts/start_tidy.md |
| Skeptic | Outside reviewer from another family of AI models; reviews, never builds | crew/skeptic.md | tools/run_skeptic.sh |

What each of them is for, why nobody else can do it, and what keeps it from doing more than it may: crew/WHO.toml, read with
`python3 tools/who.py`. `python3 tools/who.py smallest` says how few of them would do.

Each member's notebook is `.claude/agent-memory/<member>/MEMORY.md`. How they talk: the mail (AGENTS.md, "The mail").
