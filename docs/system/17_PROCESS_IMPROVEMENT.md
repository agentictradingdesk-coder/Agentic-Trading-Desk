# 17. Process improvement

## 17.1 Why

The crew's work is made of procedures, keepers, role files and duty texts. A weak procedure teaches the wrong thing very
reliably, and a change that looks like an improvement can make things worse without anyone noticing. The November
method (drills on kits with sealed answer keys and blind scorers) still holds.

## 17.2 Who owns a procedure

The lab owns every procedure: the procedure pages, the procedure keeper and its checks, the procedure lists, Archie's
tools and the lab's own programs. Anyone may ask for a change. Maestro keeps only small wording changes to duty texts,
role files and start messages, each checked and taken back if the next day is worse.

## 17.3 How a procedure changes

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

## 17.4 Drills

Every keeper has a drill: a world with planted faults that the keeper must catch and fix. A keeper runs on its own only
after its drill passes, and the drill runs again after every change.
