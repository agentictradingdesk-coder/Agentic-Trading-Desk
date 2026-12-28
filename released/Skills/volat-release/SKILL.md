---
name: volat-release
description: "The one procedure for every release and install in the owner's volat-agent team, by any seat, for any tool, package, skill or template in ~/volat_release: what must change with the code (README, tool card, TOOL.json, data dictionary, changelog, architecture, the area's AGENTS.md), the install, the tests from the install, the document gate that stops a release when any page is behind, the release index, the GitHub copy. Use it whenever a seat is about to release, install, move current, update a tool's documents or copy to GitHub, even if the request only says 'ship it', 'install it', 'release X', 'update the docs', 'move current' or 'put it on GitHub'."
---

# volat-release: every release, every document, every time (V1.1, STRATEGY and RELEASE, 2 Nov 2026)

The owner's rule of 2 Nov 2026: what is in the release folder is released, and the pages of a tool are updated in every release and install.

Why: that morning STRATEGY built a tool that was already released. Two release pages said "none released yet" and the agent page never named the tool. The folder was right and the pages were wrong.

This skill is the checklist. The longer rules stay in research-tool-design (H14, H20 to H24) and volat-fast-work section 5.

## The rules
1. **In `~/volat_release` means released.** No page, status word or review state changes that. To say a tool is not ready, say what is unproven: never "not released". For something outside this edition, write "not included" or start with `absent-feature:`.
2. **`~/volat_release/INDEX.md` lists everything released.** Every agent reads it first. It is generated, never edited by hand. No row in the index does not prove a tool is absent: list the area's folder too.
3. **Code and documents change in the same edition.** An edition whose documents are behind does not become `current`.
4. **Nothing bypasses the gate.** A refusal means fix the page in a new edition. Never edit an installed folder, delete `INDEX.md` or move `current` by hand to get past it. Rollback to the previous edition is the only hand move of `current`.

## Before you start
- Open `INDEX.md`, then the area's `AGENTS.md`. Name the tool you are changing and its current edition.
- A new tool: name the closest released tool and say on your board in one line why it cannot do the job (research-tool-design H25).

## What must change in the edition
Update each page that applies, in the dev home, twin first. Facts come from code, a receipt or a job, never from memory.

| Page | What must be true | The gate checks |
|---|---|---|
| `README.md` | names this edition; says what it does now | yes: the edition is named, no "not released" words; README or card changed if code changed |
| `TOOL_CARD.md` | names this edition; commands, refusals, how to read the output | yes: same checks |
| `TOOL.json`, `DATA_DICTIONARY.tsv` | every command and output field | no: review it yourself |
| `CHANGELOG.md` | one line for this edition, with the owner's words if he asked for it | no |
| `ARCHITECTURE.md`, `SCOPE.md` | true for this edition (H24) | no |
| the area's `AGENTS.md` | names the tool and which question it answers | yes: the tool is named, and the area has an `AGENTS.md` |
| the area's `PLAYBOOK.md`, `FINDINGS.md` | new steps and findings, with sources | no |
| any other page the change makes false | search the home and the area for the old edition and old claims | stale words only |

An area page sits outside the tool's edition: if it must change, change it first through its owner.

## The steps, for a tool with its own home
`K` = `team/RESEARCH/tools/home_kit/home_v1.py` (the kit's source, never a tool's own `bin/` copy before it is re-released), `H` = the dev home, `A` = `~/volat_release/<area>`, `R` = `~/Documents/GitHub/Trading/<area>`.

1. Change the code and the pages above. Run the quick tests.
   Log the try with the learning loop's `add_row.py` in `7_TOOLS`, naming the new edition: from home kit V1.4.5, `current` refuses a code change with no such row (LOOP_NOT_LOGGED). Page-only editions need none.
2. `python3 -B K --home H release <TOOL>_V<x>_<y>`.
3. In one runner job, on a free queue, with the owner's go quoted:
   - `K --home H install A`: read-only, `current` not moved. It rewrites the index, which shows the edition as held.
   - The tests from the install, with the dev tree and GitHub folder forbidden. The install is read-only, so a tool whose tests copy files runs them from a writable copy of it, proven equal with `diff -rq` first (live_layer J20266946).
   - No check of the dev home before `release`: it fails by design until the new release file exists.
   - `K --home H current A`: runs the document gate first. `REFUSED DOCS_STALE`, `NO_INDEX` or `NO_DOCS_CHECK` moves nothing; DOCS_STALE lists each FAULT.
   - RUN_PROOF.md and BASELINE.tsv in the dev home, then `K --home H github A R`, which also copies `INDEX.md` and `INDEX.tsv` to the top of the repo.
4. the owner commits the repo. Agents do not commit.
5. A live service: the switch and way-back lines of volat-fast-work section 5 apply, and each service goes one at a time unless output is the same.

## A package, a skill or a template
The kit's gate does not run for these, so the job calls the check itself. `I` = `${HOME_DIR}/volat_release/Strategy/home_kit/current/release_index_v1.py`. Every command below stops the job on any nonzero result.

- **A package (Alarm):** after installing the held edition, `python3 -B I check ${HOME_DIR}/volat_release --tool Alarm/alarm --edition <EDITION>`. Exit 3 stops the job: `current` stays. After `current` moves, `python3 -B I write ${HOME_DIR}/volat_release`.
- **A skill (H22, H24):** change the source, then one job copies it to the repo and the install, updates `Skills/SOURCES.tsv` and `Skills/README.md`, and proves with `cmp` that source, repo and install are byte-equal and that `SKILL.md` has a `name:` and a `description:` line. Then `python3 -B I write ${HOME_DIR}/volat_release` and `grep` that the skill's row is in `INDEX.md`. `I check --tool` does not apply to a skill.
- **A template:** the same, without `SOURCES.tsv`: `cmp` of source, repo and install, then the index and its row.

## The last line of every release job
For a tool or a package:
```
python3 -B ${HOME_DIR}/volat_release/Strategy/home_kit/current/release_index_v1.py check ${HOME_DIR}/volat_release --tool <Area>/<tool>
```
Any nonzero result stops the job and the release has not finished. Add the result to your DONE line: `docs CHECK OK | index written | current <edition>`. Faults of other tools go to the RELEASE MANAGER seat (`hb/RELEASE.txt`).

## A documents-only edition
Pages behind and no code to change: code byte-identical, version up one last place (`LIVE_FEED_V1_8_2` to `LIVE_FEED_V1_8_3`), built from the current install, not the dev home, which may be ahead. Copy the same pages to the dev home, twin first, so the next edition keeps them. The proof is a byte comparison of every file that is not a page against the edition before; that proof replaces rerunning the tests, because nothing they test changed. No service restarts: services pin an exact edition folder, not `current`. Held editions stay held.

## Who owns this
The RELEASE MANAGER seat owns the index, the check and this skill, and files or checks every release (the owner 2 Nov 2026 09:48 UTC). `release_index_v1.py check ${HOME_DIR}/volat_release` lists all open gaps; `INDEX.tsv` shows them per tool.

## What the gate cannot see
It can check that the edition is named and that pages changed. It cannot tell whether a sentence is true, so a reviewer or a fresh agent still reads the card (H23).
