# 9. Prompting: what an agent is given

## 9.1 Why

A fresh agent knows nothing when it starts; everything it does comes from the few pages it is given. A line that can be
read two ways is read one way and acted on. So every start is built from short fixed pages, each with one job.

## 9.2 The pages a member starts from

| Page | Job |
|---|---|
| `AGENTS.md` | the rules every agent follows; wins over any other page |
| Role file (`.claude/agents/<member>.md`) | what the member owns, what it may read and write |
| Start page (`START_PROMPT_<MEMBER>.md`) | how its thread starts: what to read first, in which order |
| Resume page (`RESUME_<MEMBER>.md`) | doing now, open tasks, waiting on the owner, running in the background, next step, read first |
| Procedure page | its jobs as numbered steps |
| Skills (`.claude/skills/`, `released/Skills/`) | short procedures loaded for one kind of task |
| Lessons for this step | shown by the keeper from the routing file (chapter 7) |

## 9.3 Restarting the whole crew

Usage on an account can end with no warning, so nothing is written at the switch. Each member keeps its resume page current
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
