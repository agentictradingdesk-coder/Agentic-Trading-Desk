# Agentic Trading Desk

[![checks](https://github.com/agentictradingdesk-coder/Agentic-Trading-Desk/actions/workflows/checks.yml/badge.svg)](https://github.com/agentictradingdesk-coder/Agentic-Trading-Desk/actions/workflows/checks.yml)

A crypto trading lab run by a crew of AI agents. They record the futures market, turn the records into trusted readings, study single events in full, and build strategies from what they learn. A person sets the goal and decides on money and live trading; the crew does the rest, inside rules that programs enforce.

**Ten ways in**

- **Plug in your own trading data, get results.** [Kuroko](kuroko/README.md) is a free add-on for Claude. Give it the file from your broker or exchange and ask: "Where am I losing money, and why?" You get one page, in plain words and pictures. It also reads broker statements, orders, positions, prices, news and backtests, and seven example files are there to try it.
- **See it at work.** [The lab's website](https://kurokolab.com) shows who of the crew is at work right now, the market as our own programs see it, and how far the lab's decisions have come.
- **Run a trading or investing firm with AI agents.** [The desk](firm/README.md) is a folder on your computer in which agents think, programs enforce and people sign. An idea earns its money step by step, every order meets its limits, and a record shows who decided what. We tried 53 ways to cheat there, and it noticed every one. Each thing that an agent does at the desk is [an ability](firm/abilities/README.md): a program, a page of settings and a keeper. Fourteen are ready, and a guide builds yours with you. Both are plugins for Claude Code, and both work with any other AI.
- **Solve a hard problem on one computer.** [Six of them](firm/problems/README.md) that keep trading and investing firms busy for days: a backtest that is too good, a broker who says something else, 300 reports by tomorrow, forty shares that are four bets, what an order really costs, and a share that fell 15% today. Each from the beginning to the end, and then with your own files.
- **Does it run by itself?** [Six questions](docs/RUNS_ITSELF.md) to a lab that wants to work without its owner, and beside each answer a program that does not believe it. [The whole lab on one sheet](docs/SHEET.md) shows its rooms and what each one hands on. The words "stands" and "planned" on it do not come from us. A program has tried every room.
- **Try it.** [Ten minutes](docs/TRY_IT.md) with no AI, no market data and no cost: a night that went wrong, a made-up market in which an agent found the hidden pattern, and a house that runs three weeks without its owner. You count it again yourself.
- **Take it into your own project.** [The starter kit](starter/README.md) holds the parts of this lab that have nothing to do with trading: the limits, the mail, the keeper, the clock, the questions, the checks. One command starts a project, another takes one piece into a project you have. Your own agent can do it: the kit is also a plugin for Claude Code.
- **Bring your own trading idea.** [The strategy guide](strategy_guide/README.md) asks what has to be answered before an idea is a strategy, answers it with your own prices, counts every try, and keeps the last part of the prices locked for one final test. At the end stands a rule that held, or an honest no. Also a plugin, and it knows nothing of this lab's own rules.
- **Follow the book.** [From the book to the programs](docs/BOOK_MAP.md) goes through the book of this lab, chapter by chapter, and shows which program does what the chapter says. The questions at the end of its parts are [answered here](docs/ANSWERS.md), and you can [repeat the 78 small experiments](book_runs/README.md) behind its numbers yourself, on prices that cost nothing.
- **See how the lab works.** The chapters below, one page each.

## What is in this repository

| Folder | What it holds |
|---|---|
| `kuroko/` | [the add-on for Claude](kuroko/README.md): it reads any trading file, finds out where the money is lost and why, and makes one page with the results. Seven made-up files whose answer is known, and one test for everything |
| `firm/` | [a desk for a trading or investing firm that works with AI agents](firm/README.md): one page of rules, a road for every idea, limits for every order, a record that shows every change, and a made-up firm in which everybody tries to cheat |
| `firm/abilities/` | [the ability builder](firm/abilities/README.md): a program, a page of settings and a keeper for any job of an agent, with fourteen that are ready |
| `firm/problems/` | [six hard problems, one computer](firm/problems/README.md): each solved from the beginning to the end on made-up data whose answer we know, and how to do it with your own files |
| `starter/` | the starter kit: the parts of the lab that fit any project, a guide for your agent, and a plugin with three skills |
| `strategy_guide/` | the strategy guide: twelve questions between an idea and a strategy, the programs that answer them from a price file, two finished studies, and how often it is wrong |
| `docs/RUNS_ITSELF.md`, `docs/SHEET.md` | does it run by itself, and what really stands? Behind them are the owner's own pages, all first drafts: [the sheet](docs/SHEET.toml), [the crew](crew/WHO.toml), [the locked doors](docs/DOORS.toml), [the big button](docs/BUTTON.toml), [why it may run alone](docs/ALONE.toml), [what each job brings](docs/BRINGS.toml) and [where a source may come from](docs/SOURCES.toml) |
| `docs/TRY_IT.md`, `work/`, `drills/` | things to try: a finished study on a made-up market, a report with or without a mistake in it for you to judge |
| `examples/` | [everything that runs on your own computer](examples/README.md), one line each: an hour of a made-up exchange through the lab's real recorder, four made-up markets whose answer you know, and nine small stories with no market in them |
| `docs/BOOK_MAP.md`, `docs/ANSWERS.md` | from each chapter of the book to its programs, and what is still to come; the 89 test questions of the book with their answers |
| `book_runs/` | [the small experiments behind the numbers of the book](book_runs/README.md): 78 short programs, the question that each one asks, and what came out |
| `docs/system/` | the chapters below, one file each |
| `released/` | 113 of the lab's 178 released tools, each with its request, its design, its code and its tests: the recorders, the nightly build, the live layer, the screens, the referee of the paper trades, the test lab's tools, the learning loop, and eleven of the lab's abilities. [All 178 in one line each](docs/LAB_TOOLS.md), with the reason for those that are not here |
| `docs/readings/` | [every number the lab measures](docs/readings/README.md): what it means, in which unit, and since when it is known |
| `tools/`, `testlab/` | the crew's own tools: messaging, procedures and keepers, disk, research, release, the test lab and its keeper |
| `AGENTS.md`, `CLAUDE.md`, `team.toml`, `crew/`, `prompts/`, `.claude/` | the rules, the crew's settings, members, roles, start pages, guards and skills |
| `docs/`, `docs/procedures/`, `lessons/` | how the lab works, each member's procedures, the lessons routing |

**Does it work?** GitHub's own computers try it at every change, and once a week: the add-on on seven files whose answer is known and on files with nothing to find, the starter kit on Linux and on a Mac, the desk of a made-up firm with 53 ways to cheat, each ready ability with mistakes made on purpose, the strategy guide on made-up markets whose answer is known, every command on the pages that say "try it", [one thing to see for each chapter of the book](docs/BOOK_MAP.md), those experiments of the book that need no prices, an hour of a made-up exchange through the lab's real recorder, [the lab's own big test](docs/TRY_IT.md#7-the-test-that-the-lab-runs-on-itself) as far as it runs outside the lab, and the 1,618 tests of the tools that need nothing from it ([what is checked](.github/workflows/checks.yml)). No AI runs there, and no key is needed.

No market data ships with the repository. The programs are under the [MIT licence](LICENSE); numbers that were made from somebody else's prices carry their owner's conditions with them ([whose prices these are](book_runs/README.md#whose-prices-these-are)), and [every source has its card](docs/ORIGIN.toml). Machine folders are tokens: copy `team.local.example.toml` to `team.local.toml`, fill in its paths, and run `python3 tools/crew/machine_paths.py apply <file>` on each file that holds `${...}` tokens.

## Contents

0. [What the system is](#0-what-the-system-is)
1. [The challenges of working with agents](#1-the-challenges-of-working-with-agents)
2. [Information recording](#2-information-recording)
3. [Metric production and maintenance](#3-metric-production-and-maintenance)
4. [Metric cards](#4-metric-cards)
5. [Market analysis tools](#5-market-analysis-tools)
7. [The learning loop and the lessons](#7-the-learning-loop-and-the-lessons)
8. [The crew: members and abilities](#8-the-crew-members-and-abilities)
9. [Prompting: what an agent is given](#9-prompting-what-an-agent-is-given)
10. [Truthfulness](#10-truthfulness)
12. [Methodology: learning, check and never-seen months](#12-methodology-learning-check-and-never-seen-months)
14. [Strategy work through cases](#14-strategy-work-through-cases)
15. [Infrastructure and runs](#15-infrastructure-and-runs)
16. [Releases and versioning](#16-releases-and-versioning)
17. [Process improvement](#17-process-improvement)
18. [Owner and governance](#18-owner-and-governance)
19. [Costs and realism](#19-costs-and-realism)
20. [Glossary](#20-glossary)
21. [The test lab: how a tool is built](#21-the-test-lab-how-a-tool-is-built)
22. [Messaging: how the crew talks](#22-messaging-how-the-crew-talks)
23. [The screens](#23-the-screens)

---

## 0. What the system is

A fully agentic trading desk: AI agents that record the crypto futures market, turn the records into trusted readings,
find the moments worth trading, explain why those moments exist, turn them into strategies, and run those strategies on
paper and later with money, inside limits that a person sets. The work is done by a **crew**: a small number of AI members, each owning one thing every day, each with its own
procedures and its own keeper (a program with no AI that checks those procedures on their clocks). Members call
**abilities** for single jobs: builders and testers, a recounter, a cold reader, an outside search. Members talk through
inboxes on the machine and a board everyone can read. One person, the owner, sets the goal and decides only on money and
live trading; everything else has a deciding member.

```mermaid
flowchart LR
  R["Recorders: sealed raw data"] --> B["Baker: nightly build"]
  B --> M["Readings: metrics and metric cards"]
  M --> W["The per-minute words table"]
  W --> C["Sleuth: cases and strategy work"]
  C --> S["Strategy on paper, later live"]
  TL["Test lab: every tool built and released through one gate"] -.-> B
  TL -.-> C
  A["Archie: lessons from every notebook"] -.-> TL
  A -.-> C
  T["Tidy: disks and memory"] -.-> R
  SC["Scribe: live services and screens"] -.-> M
  O["Owner: goal, money, live trading"] -.-> S
```

Full chapter: [docs/system/00_WHAT_IT_IS.md](docs/system/00_WHAT_IT_IS.md)

---

## 1. The challenges of working with agents

An AI agent is a language model that runs in a loop: it reads files, calls tools, reads their output and decides the next step, until it stops. Such agents fail in known ways, and the research literature has names for them. This chapter lists seventeen of them in six classes: integrity (the result is not what it claims), memory (what the agent knows), control (keeping the agent on the task and alive), environment (tools, machine, files), coordination between agents, and statistics (fooling ourselves with many looks). For each one it gives how often it happened here, counted from the system's own registers, the guard that answers it, and whether that guard is itself tested.

```mermaid
flowchart LR
  C["Agent failure, named in the literature"] --> N["How often here, from the registers"]
  N --> R["Design rule that answers it"]
  R --> E{"Enforced in code?"}
  E -->|"yes"| S["Stronger: a tool refuses"]
  E -->|"no"| W["Weaker: checked after the fact"]
  W --> G["Named as a gap to close"]
```

Full chapter: [docs/system/01_CHALLENGES_OF_AGENTS.md](docs/system/01_CHALLENGES_OF_AGENTS.md)

---

## 2. Information recording

Everything starts from the system's own recorders: services that keep a connection open to an exchange and write every message they receive to disk. They capture Binance futures (trades, order book, prices, funding, open interest and liquidations for the week's list of about 85 coins), Hyperliquid (trades, order book and funding for about 74 coins), the Deribit volatility index and 48 public news sources. While an hour runs, each stream is appended to a live file. Once the hour is over it is sealed: written into one fixed file per stream and hour, read back and compared, fingerprinted, and never changed again. Every row carries two clocks, the exchange's time and our receive time, so a value is known only from when it arrived. Holes are found from ids the exchange numbers without gaps, marked with their range, and refilled from the exchange's public daily files into a separate store, never by a guess.

```mermaid
flowchart LR
  X["Exchanges and news sources"] --> R["Recorders: every message, two clocks"]
  R --> L["Live files, one per stream and hour"]
  L --> S["Sealed hours: read back, fingerprinted"]
  R --> M["Marks: every hole, refill, reconnect"]
  S --> A["Archive copy, checked before removal"]
  S --> B["Nightly build: a day once all 24 hours are sealed"]
  B --> P["Producers"]
```

Full chapter: [docs/system/02_INFORMATION_RECORDING.md](docs/system/02_INFORMATION_RECORDING.md)

---

## 3. Metric production and maintenance

An agent cannot look at a screen and form an impression; it needs the market as defined numbers it can read, compare and test. A metric is one named number, computed by a program from recorded data, for one coin or for the whole market, at every step of a fixed clock, with a written definition and the time it became known. About 90 small programs called producers compute about 4,000 metrics, one family each: liquidations, flows, positions and funding, prices and ranges, volatility, breadth, order book and trading cost, market context, a second exchange, calendar and news.

```mermaid
flowchart LR
  S["Sealed hours of a day"] --> P1["First producers: trades, book, liquidations, funding"]
  P1 --> P2["Add-on producers"]
  P2 --> P3["Percent tables over the days before"]
  P3 --> C{"Every expected part present?"}
  C -->|"yes"| B["Built day, open to readers"]
  C -->|"no"| N["Not built: no reader sees it"]
  B --> D["Day check: recompute any metric"]
```

Full chapter: [docs/system/03_METRIC_PRODUCTION.md](docs/system/03_METRIC_PRODUCTION.md)

---

## 4. Metric cards

An agent does not remember earlier sessions; it knows only what it reads. If the meaning of a number lives in someone's head or in a code comment, the agent guesses, and a guessed meaning is the most common way a correct number leads to a wrong conclusion. A number called "big traders", for example, may count big single fills, so an order split into small pieces counts as small. A metric card is the one written definition of a metric, kept in a file an agent reads in one step, and read before the metric is used for anything. It answers eight questions in order: which code, what it is in plain words, how it is computed, its unit, its window and clock, its scope, when it was known, and what an empty value means, together with what it may and must never be used as. One command prints the card with a status word first: stop, use only by its rule, use with caution, or none when proven.

```mermaid
flowchart LR
  W["Card written before the code"] --> K["Checker refuses a missing field"]
  K --> I["Index: every metric code and its card"]
  D["Day checks fill the proof status"] --> I
  I --> B["One command: the card, status word first"]
  B --> A["Agent quotes the lines it relies on"]
  I --> G["Gate refuses a metric not marked usable"]
```

Full chapter: [docs/system/04_AGENTIC_METRIC_CARDS.md](docs/system/04_AGENTIC_METRIC_CARDS.md)

---

## 5. Market analysis tools

A moment means little without the market around it: a coin falling 3 percent while every other coin rises is a different event from the same fall in a market-wide crash. The market tools describe the market and the coin at any moment, in numbers, in buckets with words, as change since a lag, and as a daily picture, each read at that moment's own time. Five tools answer five questions. The context tool gives every coin, market and alarm reading known at a fire's minute, about 230 in all. The market classification gives the market's state in 10 dimensions (market move, breadth, BTC, volatility, spread, depth, funding, positions, forced selling and forced buying) in about 190 parts, each placed in a bucket with fixed edges and written in words. The market curves, inside the classification, show how the market got here. The market dials place each UTC day among all earlier days, with a turbulence score. The state judge tests whether a market state chosen on earlier months still holds on later months kept aside, under a sealed plan and thirteen machine checks.

```mermaid
flowchart LR
  M["Metrics, each at its own interval"] --> C["Context tool: readings at a fire's minute"]
  M --> K["Market classification: buckets with words"]
  M --> D["Market dials: one row per day"]
  K --> U["Curves: change since a lag"]
  K --> J["State judge: does a state hold later?"]
  D --> J
  C --> L["Labels on every fire"]
  K --> L
```

Full chapter: [docs/system/05_MARKET_ANALYSIS_TOOLS.md](docs/system/05_MARKET_ANALYSIS_TOOLS.md)

---

## 7. The learning loop and the lessons

An agent remembers nothing between sessions, and a written lesson can be wrong. In November the loop was a fixed cycle of
research runs (one agent researches, a second checks from its evidence, a third files what was learned). Since December every member
learns as it works, and one member, Archie, turns what all of them learn into lessons the next agent is shown at the
moment it needs them.

```mermaid
flowchart TD
  M["A member hits a problem or learns something"] --> N["It writes the lesson in its notebook, with evidence"]
  N --> SW["Archie's sweep: every notebook, every new incident, keeper case and guard refusal"]
  SW --> T{"Tests: evidence, already known, right form, makes sense"}
  T -- "a repeat" --> R["The known row gets the new case; no new row"]
  T -- "not a lesson" --> X["Sent back with the reason"]
  T -- pass --> F["Filed by topic: register row + topic page"]
  F --> W["Its row names the step or member it applies to"]
  W --> K["The keeper shows it to the next agent at that step"]
  F --> B{"Broken twice?"}
  B -- yes --> P["A change request to the step itself (chapter 17), never a new program"]
```

Full chapter: [docs/system/07_LEARNING_LOOP.md](docs/system/07_LEARNING_LOOP.md)

---

## 8. The crew: members and abilities

Many agents work every day, most for less than an hour, and none remembers an earlier session. In November each job was a
role held by a fresh agent. It worked for research runs, but
the daily jobs (the build, the disks, the live services) had nobody who owned them from one day to the next. The crew
fixes that: a **member** owns something every day; an **ability** does one job when a member calls it and owns nothing. A member with no scheduled task becomes an ability of another member. The split is written once, in `team.toml
[crew_split]`, and the board draws the crew from it.

```mermaid
flowchart TD
  T["Inbox tick, every minute"] --> D{"A duty is due, or mail waits?"}
  D -- yes --> S["Start the member through start_agent.sh (clean environment, guards on)"]
  S --> W["The member does its procedure, writes receipts"]
  W --> K["Its keeper checks the result on the procedure's clock"]
  K -- "known fault" --> F["Known fix applied, logged"]
  K -- "new fault" --> C["A case for the member that can fix it"]
  K -- ok --> E["Evening review: what it learned goes to its notebook"]
  E --> A["Archie sweeps every notebook into the lessons pages"]
```

Full chapter: [docs/system/08_CREW.md](docs/system/08_CREW.md)

---

## 9. Prompting: what an agent is given

A fresh agent knows nothing when it starts; everything it does comes from the few pages it is given. A line that can be
read two ways is read one way and acted on. So every start is built from short fixed pages, each with one job. Usage on an account can end with no warning, so nothing is written at the switch. Each member keeps its resume page current
after every finished piece. `tools/handover.py check` says, for every member, whether its resume page is there, complete
(six sections, each filled) and fresh; `tools/handover.py page` writes the one restart page with a start message per
thread.

```mermaid
flowchart LR
  P["Each finished piece"] --> R["Resume page updated"]
  R --> C["handover.py check: complete and fresh?"]
  C -- no --> P
  C -- yes --> X["Account switch"]
  X --> N["New coordinator: one start message per thread"]
  N --> M["Each member reads its start page, then its resume page, and goes on"]
```

Full chapter: [docs/system/09_PROMPTING.md](docs/system/09_PROMPTING.md)

---

## 10. Truthfulness

Every later stage is built on what the agents report, so it must be true. An agent can be wrong in ways it cannot see, such as a value read a few minutes too late; it can fool itself by trying many versions and keeping the luckiest; and it can be tempted to look better than its numbers allow. A warning in a prompt is not enough: agents told not to cheat often cheat anyway. Truthfulness is a set of guards built into the tools and the order of work, so that the honest path is the only one that works. Released tools do every data step. Every number has a receipt. Forecasts, definitions and claims are sealed first, and at most three graded variants are allowed per idea. Months are fenced in the shared reader code. Agents who do or judge the research never see held-out numbers, and a leak scan searches every file they read or wrote. Nobody scores their own work. At a decision a reading may be no older than its own update interval, and its age is written beside it. Unknown stays unknown. A claim stronger than its numbers is counted and filed as an open question, never as a finding.

```mermaid
flowchart TD
  A["Data step done by a released tool?"] --> M["Day inside the open months?"]
  M --> I["Every reading within its interval?"]
  I --> S["Forecast and claim sealed first?"]
  S --> R["Card: every number with its receipt"]
  R --> C["Scoring agent recomputes; leak scan"]
  C --> K["Supported: evidence. Too strong: open question"]
```

Full chapter: [docs/system/10_TRUTHFULNESS.md](docs/system/10_TRUTHFULNESS.md)

---

## 12. Methodology: learning, check and never-seen months

The only evidence is history, about a year of market data, and history can be used up. Each time an agent tries a rule on some months, sees the result and tries again, those months teach it their own noise; after enough tries, the best rule fits them because it was chosen on them. In the first series of alarm runs, 15 alarms passed on the months they were chosen on, and only 5 held on later months. So before any study starts, time is split three ways. Learning months may be read freely to design and choose. Check months are kept aside and opened once, for one rule frozen beforehand, by the orchestrator only; the result is final, and a rule that fails is not repaired and checked again. Never-seen months are read by no study; only the owner can open them, once, for the best result of a whole series.

```mermaid
flowchart LR
  L["Learning months: design, choose, rotate"] --> F["Frozen rule, fingerprinted"]
  F --> C["Check months: one look, orchestrator only"]
  C --> S["Best result of a series"]
  S --> N["Never-seen months: opened once by the owner"]
  G["Guard in every reader: refuses closed days"] -.-> L
  G -.-> C
```

Full chapter: [docs/system/12_METHODOLOGY.md](docs/system/12_METHODOLOGY.md)

---

## 14. Strategy work through cases

A rule tried on months of data and kept because it scored well has mostly learned that data's noise (chapter 12). The
strategy work therefore starts from single events studied in full, one at a time: what the market looked like, what
happened minute by minute, which minutes were good to enter and why, and what was there at those minutes and not at the
others. A study across many cases comes only after the single cases are understood. The tools of our own strategies are not in this copy.

```mermaid
flowchart TD
  A["An event: a flush (forced selling) on a coin"] --> P["Step 1: the starting picture: context, first hit or later wave, how big, how long, both exchanges, how many coins"]
  P --> S["The minutes around it, read by the reader"]
  S --> G["Where the good minutes were (the score)"]
  G --> W["What was there at the good minutes and not at the others"]
  W --> L["Kept for each piece of the final picture: situations, dials, patterns, readings, model, cost, rules, exits"]
  L --> N["Next case; tools grow with each case"]
```

Full chapter: [docs/system/14_STRATEGY_CASES.md](docs/system/14_STRATEGY_CASES.md)

---

## 15. Infrastructure and runs

Everything runs on one research computer: the recorders day and night, the nightly build, every agent's jobs, the tests
and the releases. One heavy job can starve the rest, and a recorder that falls behind loses data for good. The November
design (written jobs with door checks, a heavy-job slot, a runner outside the sandbox) still holds. December added the members and programs that watch it.

```mermaid
flowchart LR
  J["A heavy job"] --> B["Speed budget first: one unit timed, multiplied; over 5 minutes means redesign"]
  B --> C["Run with a memory and a time cap"]
  C --> T["Tidy's alarm watches memory every minute"]
  T -- "memory or swap over the line" --> S["Flagged at once to Tidy, which stops it"]
  C --> D["Done: output marked finished, Tidy cleans the test output"]
```

Full chapter: [docs/system/15_INFRASTRUCTURE.md](docs/system/15_INFRASTRUCTURE.md)

---

## 16. Releases and versioning

Every number comes from a tool, so everyone must agree on which tool, in which edition, produced it. A tool that passed
every test but was never released, or one called from a work folder, breaks that. `released/` is the current edition of every released tool, code and documents only (no data). The rest is the crew
folder. Machine paths are tokens; `team.local.example.toml` shows how to set them for a new machine. The repository is
refreshed at most once a day, and never while the scan or the tests fail.

```mermaid
flowchart TD
  K["Keeper: all steps passed"] --> R["Flow guard starts the release, once"]
  R --> E["Edition staged, tests run from a copy, installed read-only, index row, current moved"]
  E -- fails --> H["Held: listed with its reason, a case for the lab owner"]
  H --> R
  E --> W["Release watch: any call from a work folder becomes a case"]
  E --> G["Daily repository refresh by Scribe"]
  G --> X["Export, clean (no names, quotes, message ids, keys, machine paths), scan, tests"]
  X -- pass --> P["One commit, pushed"]
```

Full chapter: [docs/system/16_RELEASES.md](docs/system/16_RELEASES.md)

---

## 17. Process improvement

The crew's work is made of procedures, keepers, role files and duty texts. A weak procedure teaches the wrong thing very
reliably, and a change that looks like an improvement can make things worse without anyone noticing. The November
method (drills on kits with sealed answer keys and blind scorers) still holds. The lab owns every procedure: the procedure pages, the procedure keeper and its checks, the procedure lists, Archie's
tools and the lab's own programs. Anyone may ask for a change. Maestro keeps only small wording changes to duty texts,
role files and start messages, each checked and taken back if the next day is worse.

```mermaid
flowchart TD
  Q["A request: from, file, why, evidence, what changes, how we will know"] --> T["The lab owner writes the test first"]
  T --> F{"Run on the file as it is"}
  F -- passes --> T
  F -- fails --> C["Change a copy, never the live file"]
  C --> P{"Test and the file's drill on the copy"}
  P -- fail --> C
  P -- pass --> I["Install gate: old file kept, a row in the install log"]
  I --> A["The requester is told; Archie's next sweep reads the change"]
  G["Flow guard every minute: a hand edit of a watched file"] --> CASE["A case for the lab owner"]
```

Full chapter: [docs/system/17_PROCESS_IMPROVEMENT.md](docs/system/17_PROCESS_IMPROVEMENT.md)

---

## 18. Owner and governance

One person, the owner, sets the goal and carries the consequences of anything the system does in the world; many agents
do the work. Two failures threaten this: an agent acts alone on something that cannot be taken back, or every agent waits
for an owner who is often away. Only money and live trading need the owner's yes. Everything else has a deciding member:

```mermaid
flowchart LR
  Q["A question"] --> M{"Money or live trading?"}
  M -- no --> D["The deciding member rules, writes it down, and goes on"]
  M -- yes --> O["The owner is asked once, with a recommendation; other work goes on"]
  O --> Y["The owner's yes is recorded in the private decisions file"]
```

Full chapter: [docs/system/18_GOVERNANCE.md](docs/system/18_GOVERNANCE.md)

---

## 19. Costs and realism

Trading is never free: a fee on each side, half the spread on each side, and slippage through deeper levels of the book. Here costs are large next to the moves: a round trip costs about 0.13 percent on the largest coins and up to about 0.5 percent on the thinnest, while a usual one-hour move is about 0.3 to 0.5 percent. So every result is measured after the costs of the coin it trades, in a cost unit equal to that coin's round-trip cost: the published taker fee with no discount, the book cost of a 10,000 dollar buy and sell (the dearer of two exchanges), and the measured price gap between the exchange studied and the one traded. A coin with no measured cost is kept out of every after-cost result.

```mermaid
flowchart LR
  F["Fee from the exchange schedule"] --> C["Cost unit, one per coin"]
  S["Spread and slippage from recorded books"] --> C
  G["Price gap between exchanges"] --> C
  C --> R["Race: 2 units won before 1 lost"]
  R --> L["Lead over matched random moments, by month"]
  C --> M["Money test at full and stressed cost"]
  M --> P["Paper trading only if every month holds"]
```

Full chapter: [docs/system/19_COSTS.md](docs/system/19_COSTS.md)

---

## 20. Glossary

The full glossary gives every term the chapters define, in plain words, grouped by theme: data and recording, market words, metrics and cards, market description, labels and fires, the learning loop and roles, prompting and truthfulness, agent failures, methodology, alarms, costs, infrastructure, releases, process improvement, and governance. Each term lists the chapters where it is defined or mainly used. Where one word has more than one meaning in the system, such as card, brief or lead, each meaning has its own row, named by the thing it belongs to. The terms below are the ones a first reader meets most often. The diagram shows how the grading terms fit together.

```mermaid
flowchart LR
  F["Fire: one coin at one second"] --> W["Wave: fires within 30 minutes, one event"]
  W --> R["Race: 2 cost units won before 1 lost"]
  X["Matched random moments"] --> R
  R --> L["Lead: wins over random, in points"]
  Y["Yardstick: plainest alarm, same kind and side"] --> M["Margin: lead minus yardstick"]
  L --> M
```

Full chapter: [docs/system/20_GLOSSARY.md](docs/system/20_GLOSSARY.md)

---

## 21. The test lab: how a tool is built

Every number comes from a tool, so a wrong tool spreads wrong numbers everywhere. Early tools were asked for in one
paragraph, and the builder wrote the scope itself; several stopped at the tests because the page left meanings open. The
test lab separates the meaning (the requester's), the design (the lab owner's) and the work (the abilities'), and a
program, the keeper, holds the order of the steps. Tools are built five at a time, by five builders in parallel, with the testers testing in parallel; a batch is planned to
take at most an hour.

```mermaid
flowchart TD
  R["REQUEST.md from the template: job, data, worked examples"] --> DS["DESIGN.md by the lab owner"]
  DS --> K{"Keeper checks the pack (k ask)"}
  K -- "a section empty, a path missing, a meaning open" --> R
  K -- pass --> FR["Fresh reader: works out each example's answer from the pack alone"]
  FR --> B["Builder: code, step by step"]
  B --> TS["Tester: tests on planted and real days"]
  TS --> RV["Independent review of the design steps"]
  RV --> V["Real-day checks: two real days first"]
  V --> REL["Release: installed read-only, index row, called only from the release"]
```

Full chapter: [docs/system/21_TEST_LAB.md](docs/system/21_TEST_LAB.md)

---

## 22. Messaging: how the crew talks

Members run at different times and never share a session. They need to ask each other for things, answer, and hand work
on, without a person carrying the messages and without anyone watching.

```mermaid
sequenceDiagram
  participant A as Member A
  participant I as Inbox of B
  participant T as Tick (every minute)
  participant B as Member B
  participant BD as Board
  A->>I: send (subject, text, reply-to)
  T->>I: mail waiting, no run of B going?
  T->>B: start B (clean environment, guards on)
  B->>I: reads its mail
  B->>A: answer (reply-to the first id)
  T->>BD: redraw the board
```

Full chapter: [docs/system/22_MESSAGING.md](docs/system/22_MESSAGING.md)

---

## 23. The screens

The owner and the agents need to see the market and the crew at a glance: what the market did today, what the live
readings say now, what each member is doing. The screens only print what the tools already wrote; they never compute a
number of their own. The screens live in `released/UI/UI2/`. A small local server serves pages built from the released readings and the crew's own
files: the daily report of the closed day, the live pages, the opportunity and venue views, and the Crew tab with the
board's tasks and messages. Every chart follows one chart canon (`released/UI/UI2/docs/CHART_CANON_V1.md`).

```mermaid
flowchart LR
  C["A change asked for"] --> P["Pixel builds it in the dev home"]
  P --> G["Release job: every guard (G1-G16), units, smoke, document gate"]
  G -- fail --> P
  G -- pass --> I["Installed as a new numbered edition, read-only"]
  I --> L["Live job: current moves, server restarts, live smoke"]
  L --> H["Scribe's hourly live check"]
```

Full chapter: [docs/system/23_SCREENS.md](docs/system/23_SCREENS.md)

---
