# Changes to the model, the effort or Claude Code

why: book chapter 6.
One entry per change, newest last. Before the change: python3 tools/canary.py --label before. After it:
python3 tools/canary.py --label after. Both lines are in docs/CANARY.csv; copy the two results here, with the decision.
A Claude Code update counts as a change: tools/versions.py flags every record that ran on a version the canaries have not
passed on.

| date | what changed | canaries before | canaries after | decision |
|---|---|---|---|---|
| 2026-12-01 | effort written down for the first time: "medium", what the night records showed (never chosen) | (no earlier canary) | medium twice: 4 of 4 PASS; high once: 2 of 2 PASS (docs/CANARY.csv, 17:19) | kept at medium as found; the canaries cannot tell the two apart; the level is the owner's choice |
| 2026-12-08 | baker: model claude-sonnet-5-5 -> claude-opus-5-5 (its new job: find the cause of build failures no known fix clears and propose playbook fixes; to the plan that named Opus for Baker; role file twin .claude/agents/baker.md.pre_TESTLAB_20261208T0810Z_opus) | not run: tools/canary.py starts agents and is the owner's command | not run (same reason); the same model already runs maestro, doc, labowner and every builder and tester | changed by the TESTLAB seat; the owner may run the canaries any time |

## The running system (tools/change.py)

One row per change to the running system (ops/running and the job times in ops/MORNING.toml), when it ends:
kept after its first morning, taken back, or refused. Change fail rate and restore time: python3 tools/change.py rates.

| id | what | kind | way back rehearsed | applied (UTC) | first hour | first morning | result | restored (UTC) | minutes on the change |
|---|---|---|---|---|---|---|---|---|---|
| record-LIMITS.toml-2026-12-03T20:48:00Z | hand edit of LIMITS.toml recorded by the owner: the owner's calls of 3 Dec 2026 20:24Z (docs/OWNER_CALLS_P8_20261203.md): night budget 5 dollars; L11 no order larger than the account; risk_new_pct 0.5 for a new strategy, risk_pct 1.0 once proven on the ladder, of what the account holds now; [coins] market, the 50-coin research list (fingerprint 1dcb92b68134dac7 -> 11989fe95454ac2a) | recorded | no | 2026-12-03T20:48:00Z | - | - | recorded | - | - |
| record-LIMITS.toml-2026-12-04T23:10:01Z | hand edit of LIMITS.toml recorded by the owner: Comment-only: the two why lines no longer name paths on the owner's computer (self-contained folders, owner 4 Dec 2026 14:52Z); limits unchanged. Recorded on the owner's yes of 5 Dec 2026 00:02 CET. (fingerprint 11989fe95454ac2a -> 08590559c096ff98) | recorded | no | 2026-12-04T23:10:01Z | - | - | recorded | - | - |
| record-LIMITS.toml-2026-12-24T08:02:09Z | the public copy only: comments of LIMITS.toml name the book's new chapters; every limit is unchanged (fingerprint 08590559c096ff98 -> 3a1c3c25ba2faa7d) | recorded | no | 2026-12-24T08:02:09Z | - | - | recorded | - | - |

## 2026-12-09T12:58Z Serena for builders and testers (TESTLAB)
- .mcp.json (new): one server "serena", started read-only (planning mode: find_symbol, find_referencing_symbols,
  get_symbols_overview, find_implementations, find_declaration, get_diagnostics_for_file, initial_instructions), project =
  this folder, Python language server (.serena/project.yml language_servers: [python]).
- team.toml [connectors.serena]: access read, roles builder..builder9 and tester..tester8. The 17 role files list the 7
  tools; .claude/settings.json pre-approves them (allowed for a read server).
- tools/mcp_config.py list_tools: sends initialize, waits for its answer, then tools/list, stdin kept open (Serena stopped
  when stdin closed first, so the check failed closed). mcp_config --check: connectors in order.
- Proof: a builder session started like start_agent (strict config, acceptEdits, no prompts) found list_tools and its caller
  through Serena in 12 s. Twins: *.pre_TESTLAB_*_serena.

## 2026-12-09T13:13Z Machine paths in one private file (TESTLAB)
- tools/crew/machine_paths.py (new): export (real paths -> ${HOME_DIR}, ${DATA_DRIVE}), apply (tokens -> this machine's paths, twin
  first), check. team.local.toml (new, private, in .gitignore) holds [paths]; team.local.example.toml is the published example.
- The live files keep real paths: nothing running changes. Proof: export then apply gives back team.toml, .mcp.json and
  .claude/settings.json byte for byte; check on each exported copy: paths in order (team.toml 1,419 tokens).
- team.toml [crew_split] works_with_<name> -> works_with_owner, read by tools/crew/member_home.py (rebuilt Sleuth's home: same branch).

## 2026-12-24T22:31Z Serena can only read, and a check fetches nothing (the public copy)
- Found on a fresh copy of this folder on a Mac: tools/mcp_config.py refused the connector, because its server offered
  twelve tools that write. The start line named a folder that was not there, and without a project the server opens
  everything; "planning mode" did not hold it back. With the right folder three tools that write were still left.
- .serena/project.yml (new): read_only, and fixed_tools with the seven tools of the role files. The mode is a request,
  this is the lock.
- .mcp.json: the start line finds the project from the folder it is started in, so it also fits a bench; it names the
  version (serena-agent 2.1.0) and sends no usage report.
- tools/mcp_config.py: a start line that fetches a program from the net must name its version, and a check starts such a
  program without the net: one that is not here yet waits. Tests CN7 and CN8 in tools/tests/run_tests.py.
- Proof: with the program here, the server offers seven tools, all marked read-only; without the two lines of
  .serena/project.yml the check fails.
