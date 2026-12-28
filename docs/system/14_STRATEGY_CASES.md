# 14. Strategy work through cases

## 14.1 Why cases

A rule tried on months of data and kept because it scored well has mostly learned that data's noise (chapter 12). The
strategy work therefore starts from single events studied in full, one at a time: what the market looked like, what
happened minute by minute, which minutes were good to enter and why, and what was there at those minutes and not at the
others. A study across many cases comes only after the single cases are understood.

## 14.2 The material

- **The per-minute words table**: for every coin and minute, every reading turned into words with sizes (how big, how
  fast, which side), read only by fixed tools. It is the one place: a case points into it, a sheet only prints from it, and
  no model computes a reading again.
- **The reader**: reads a stretch of the table as a story (the price legs first, then why), describing, never forecasting.
- **The good-minute score**: one fixed trade per minute and side (a target, a stop, a time limit, minus fees), used
  only to see where the good entries were, never to rank or test patterns.

## 14.3 One case, step by step

```mermaid
flowchart TD
  A["An event: a flush (forced selling) on a coin"] --> P["Step 1: the starting picture: context, first hit or later wave, how big, how long, both exchanges, how many coins"]
  P --> S["The minutes around it, read by the reader"]
  S --> G["Where the good minutes were (the score)"]
  G --> W["What was there at the good minutes and not at the others"]
  W --> L["Kept for each piece of the final picture: situations, dials, patterns, readings, model, cost, rules, exits"]
  L --> N["Next case; tools grow with each case"]
```

## 14.4 Rules

- Each step is done by one fixed, proven tool, reused on every case; a new version runs again on every case done so far.
- Readings are known at the close of their minute only; nothing after the minute is used to explain it.
- A pattern is a lean, not a trading rule: it is tested as an explanation (present at the good minutes, mostly absent at
  the others, makes sense, returns in other cases), not by whether it pays on its own.
- Ten cases are done before the tools change, unless a tool is wrong.

The tools of our own strategies are not in this copy. The general way from an idea to a tested strategy is in [strategy_guide](../../strategy_guide/).
