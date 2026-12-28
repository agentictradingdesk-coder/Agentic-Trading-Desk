# The learning loop

The lab's own loop for research done by agents, as it was released on 8 November 2026 (LEARNING_LOOP_V1_1). One run takes one idea through
fixed rounds. Before every round the agent seals a guess. Afterwards somebody else compares, scores the run and files what was learned, and
the next run starts from there. Every part of the loop was tried on its own, with a fresh agent and a sealed answer key.

**Do you want to use it?** Take the general edition: [known.py](../../../tools/known.py) keeps what a project knows, in one file and with one
program, and the ability [next-round](../../../starter/kit/.claude/skills/next-round/SKILL.md) leads an agent through a round. There is an
[example you can play](../../../starter/examples/what_sells/README.md). The pages here show where it comes from, and they are longer.

How the lab learns today: [the learning loop](../../../docs/system/07_LEARNING_LOOP.md). How it repairs its own way of working:
[process improvement](../../../docs/system/17_PROCESS_IMPROVEMENT.md).

## Six roles, never two in one agent

| Role | What it does |
|---|---|
| Orchestrator | Builds and starts the runs, watches them, keeps the logs, and is the only one who may look at the held-back months |
| Hunter | Takes one idea through the rounds and writes the card. It never scores itself |
| Control hunter | The same run, but it knows nothing of earlier ones. Nothing it finds goes into the knowledge. It is there to compare |
| Assessor | Checks every number on the card against its receipt, then scores the run |
| Curator | Turns the run into knowledge, only through the program that computes the status |
| Drill agent | Tries one part of the loop, fresh, with one file to read and one to write |

## Where to begin

| Read this | For |
|---|---|
| [LOOP.md](generic/LOOP.md) | The whole loop on one page: the roles, one run in order, the knowledge, the proof |
| [RULES_TEMPLATE.md](generic/RULES_TEMPLATE.md) | The one page a hunter reads, with gaps for your own rounds and limits |
| [prompts/](generic/prompts/) and [skills/](generic/skills/) | What each role is told when it starts |
| [ASSESSOR_STEP_V3.md](generic/ASSESSOR_STEP_V3.md), [CURATOR_STEP_V3.md](generic/CURATOR_STEP_V3.md) | How a run is scored and filed, step by step |
| [DRILLS.md](generic/DRILLS.md) | How to try one part on its own: the key is written before any agent runs |
| [REASONING_QUALITY_V3.md](generic/drills/REASONING_QUALITY_V3.md) | How well did the agent think? Eight questions, two scorers who do not see each other |
| [DOCUMENT_PROCESS_V1.md](generic/drills/DOCUMENT_PROCESS_V1.md) | How to find out whether a page is understood as it was meant |
| [REPORT_TEMPLATE_V1.md](generic/REPORT_TEMPLATE_V1.md) | Every agent ends with this: what could be read in two ways, what cost time, one proposal |

## The programs

| Program | What it does | Its tests |
|---|---|---|
| [reg.py](generic/tools/registers/reg.py) | The only writer of the registers: which part was tried, how it scored, what was repaired, and by which trial the repair was proven | 14 |
| [messy_triage_v1.py](generic/tools/registers/messy_triage_v1.py) | Agents report lines that can be read in two ways. It finds the ones nobody has repaired yet | 8 planted lines |
| [blind_kit_v1.py](generic/tools/drills/blind_kit_v1.py) | Makes the papers for scorers who may not know which answer came from whom, with some answers whose score is known | 8 |
| [agreement_v1.py](generic/tools/drills/agreement_v1.py) | Did two scorers agree more than chance? | 6 |
| [leak_scan_v1.py](generic/tools/drills/leak_scan_v1.py) | Is a number from the held-back months in a file that a hunter reads? | 6 |

They need Python and nothing else. From the top of this repository, `python3 tools/try_released.py learning_loop` runs all their tests in a few seconds.

## How good was it?

There are 35 parts, each with a trial of its own. The marks are from 8 November 2026.

| Mark | Parts |
|---|---|
| Passed, 22 | the hunter's rules page, the four role abilities, assessor and curator, the card, the choice of the idea, the first round, the quality of the reasoning, the one look at the held-back months, the clean-up, the knowledge store, the run builder, the job forms, the round checker, the programs for the second round, the proof program, the forecast scorer, the handover, the registers, the process pages, the use of the metrics, the answer keys, the safety checks |
| Works, not proven, 7 | the forecasts, the next questions, the knowledge brief, **"an agent with memory beats one without"**, the understanding of the market, the improvement of the process, the content of the knowledge store |
| Weak, 5 | the hunter's long prompt, the second round, the third round, the reports of unclear lines, the time a run takes |
| Can somebody else use it? | Fresh agents ran a made-up series with these pages and another subject. They reached 44 and 45 of 46 points |

Three things to know before you trust these marks:

- **That memory helps was never proven.** The agents with memory had to be ahead by two points, and by more than luck explains. It was tried
  twice, and both times the answer was no. The second time they were five points ahead, and it was still not enough for the rules of proof.
- Two of the parts that passed, the forecast scorer and the registers, have a good score but no trial on record that says "passed".
- Many of these pages were improved after their trial, and the new wording was not tried again.

## What is not here, and why

- **The packs.** A pack holds what only one kind of research knows: its rounds, limits, comparisons and traps. Ours belong to our strategies.
- **The knowledge program of that time**, `tools/knowledge_v2`. It is full of words from our market. Its general edition is
  [known.py](../../../tools/known.py). [KNOWLEDGE_README.md](generic/KNOWLEDGE_README.md) shows how the old one was used.
- **The history**: the change list, the open points, the record of the trials and the test report name our runs and our results.
- **Our examples.** Names, paths and the months of our own split were made neutral, and an example with a number of ours now has a made-up
  one or none. The page with [fifteen questions for a stuck agent](generic/STUCK_CHECK.md) points to its general edition.
- Pages may name a file that is only in the lab, such as `lean_v1/HUNTER_RULES_V2.md`. It shows what the loop looked like there.
