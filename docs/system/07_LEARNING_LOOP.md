# 7. The learning loop and the lessons

## 7.1 Why

An agent remembers nothing between sessions, and a written lesson can be wrong. In November the loop was a fixed cycle of
research runs (one agent researches, a second checks from its evidence, a third files what was learned). Since December every member
learns as it works, and one member, Archie, turns what all of them learn into lessons the next agent is shown at the
moment it needs them.

## 7.2 Where lessons live

| Place | Form | Who reads it |
|---|---|---|
| Each agent's notebook | its own memory folder, written at the end of each piece of work | Archie's nightly sweep |
| The lessons register | `released/Learnings/` (one row per lesson in tables, the knowledge store and its search tool) | any agent, by search, before it builds or runs anything |
| The one table | `lessons/LESSONS.tsv` (one row per lesson: what went wrong, the rule, its evidence, what stands, and which step or member it applies to). Only `tools/lessons.py` writes it | the keeper, which shows each lesson at the step it applies to, and any agent: `python3 tools/lessons.py find <words>` |
| The pages | `lessons/LESSONS.md` and `docs/*_LESSONS.md` (coding, testing, disk, live, nightly, research), printed from the table | people, and agents that want the whole topic |
| Retired lessons | they keep their row, with the reason | nobody by default; `find --all` shows them |

## 7.3 From a mistake to a rule that is shown at the right step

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

## 7.4 Rules

- A lesson needs evidence: a file, a number or a test that shows it.
- The pages are append-only; a wrong or old lesson is retired with its reason, never deleted.
- Every week Archie merges rows that say the same thing, and a fresh agent checks every merge and retirement.
