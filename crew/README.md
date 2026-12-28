# The crew

Each team member is one file in `.claude/agents/`, because that is the only place Claude Code looks for them. The folder
starts with a dot, so Finder hides it: press Cmd + Shift + . to show it. Those files are the truth; this list is a copy to
find them by.

Since 15:19Z 8 Dec 2026 (-15:17Z) the crew is split in two. Members own something every day: Baker
Tidy, Scribe, Archie, the Lab owner, Sleuth (the STRATEGY seat) and Maestro (parked). Abilities do one job when their
member calls them: Doc, Scout, Nitpick and Tally are Sleuth's; the builders and testers are the Lab owner's; Pixel is
Scribe's, since Scribe owns the UI as a live service. The full list is docs/procedures/CREW_PROCEDURES.md section 0.

Why each of them is there, what it may never do, and what keeps each of these lines, stands in [WHO.toml](WHO.toml), the owner's page
(book chapter 20). `python3 tools/who.py` reads it out, and `python3 tools/who.py check` looks whether it is still true.

| Member | What it does | Role file | Notebook | Start message |
|---|---|---|---|---|
| Doc | Research: one study at a time, from the data tables | .claude/agents/doc.md | .claude/agent-memory/doc/ | prompts/start_doc.md |
| Maestro | Plans the night, starts the others, merges finished work, writes the morning report; does no research | .claude/agents/maestro.md | .claude/agent-memory/maestro/ | prompts/start_maestro.md |
| Nitpick | Checks a question before a study starts, and the work after each session | .claude/agents/nitpick.md | .claude/agent-memory/nitpick/ | prompts/start_nitpick.md |
| Tally | Recounts every number in a report from the files it came from | .claude/agents/tally.md | .claude/agent-memory/tally/ | prompts/start_tally.md |
| Archie | Files the lessons from each finished study | .claude/agents/archie.md | .claude/agent-memory/archie/ | prompts/start_archie.md |
| Scout | Finds how professionals handle a problem, on the web only | .claude/agents/scout.md | .claude/agent-memory/scout/ | prompts/start_scout.md |
| Scribe | Looks after the price recorder when it reports a problem | .claude/agents/scribe.md | .claude/agent-memory/scribe/ | prompts/start_scribe.md |
| Baker | Looks after the nightly table build when it fails or flags a day | .claude/agents/baker.md | .claude/agent-memory/baker/ | prompts/start_baker.md |
| Tidy | Looks after disk space | .claude/agents/tidy.md | .claude/agent-memory/tidy/ | prompts/start_tidy.md |
| Pixel | Makes the owner's changes to the screen | .claude/agents/pixel.md | .claude/agent-memory/pixel/ | prompts/start_pixel.md |
| Skeptic | Outside reviewer from another family of AI models; reviews, never builds. Runs in Codex, not Claude Code | crew/skeptic.md | none | tools/run_skeptic.sh |
