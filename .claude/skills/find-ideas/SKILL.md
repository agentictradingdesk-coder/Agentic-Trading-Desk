---
name: find-ideas
description: Finds the ideas a study tries and writes each as an idea card in PLAN.md before any result, from the autopsy of the plain model, the desk's findings and outside research, each with its mechanism, source, expected size and kill line. Use when a study starts, before writing PLAN.md, and after an autopsy, before any amendment.
---

# Find ideas

Status: DRAFT v2, not adopted (book chapter 5). Only the owner adopts a skill, after its paired test. v1's
example was copied as an idea in 4 of 8 studies; v2 takes its example from another business.

## Required steps
1. Start from what is wrong, not from what you like. The first try is the plainest model (the floor, or one reading at a
   time). Run it, then run python3 tools/autopsy.py work/<study> run_NNN. Its rules ("when X, drops came back N points
   more often than the model said") are the first ideas, in their order.
2. Then the desk's findings in force (docs/FINDINGS.md when it exists): an idea a finding already answered is not tried
   again; one a finding retired is not used as a reason.
3. Then outside research, only for a mechanism you can name: a paper or page you have read. It goes on the card as its address and the sentence for which
   you quote it, copied word for word: <address> says "...". A program opens it and looks for the sentence. Until python3 tools/quotes.py check
   work/<study> says yes, it is no source, and an idea that needs it is not tried.
4. Write each idea as a card in PLAN.md (work/_template/PLAN.md): mechanism (why it should work), source (the autopsy
   file, the finding, or the link), expect (sign and size, in the question's measure), readings (by their names in the
   tables), kill if (the result that drops it, written now).
5. Few ideas, each tried once. Write which try you will propose and when you stop before any result, and seal the plan
   (python3 tools/plan.py work/<study>). An idea that comes from an autopsy after results is an amendment (--amend): name
   the autopsy as its source; the report says it came after results.
6. An idea that does not clear its kill line is dropped, not tuned.

## Example
From another business on purpose: an example that names this lab's own readings gets copied as an idea (the first
paired test of this skill, 2 Dec 2026: 4 of 8 studies tried the example's pair).
- I2: rain on market days. mechanism: on a market day, rain keeps the stalls' customers in the bakery, so sales rise more
  than rain alone explains. source: the autopsy of run_001 (its rule 1: weather=rain & market_day=yes, +12 percent).
  expect: sales above the usual by more than the bar. readings: weather, market_day. kill if: no gain over the usual
  on the counted weeks.
