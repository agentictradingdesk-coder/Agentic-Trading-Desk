---
name: next-round
description: Plays one round of a question that takes many tries. Reads what is known already, chooses the test that could change it, says beforehand what it expects, measures against the yardstick and on shuffled cases, and hands the numbers to somebody else who says what they mean. Use when a try is about something that was tried before, before it runs, and when two rounds in a row have changed nothing.
---

# The next round

Status: DRAFT, not adopted (book chapters 12, 18 and 41). Nobody has yet played it against rounds without it. Only the owner adopts a
skill, after its trial (tools/evals/).

## Required steps
1. **Read what is known.** python3 tools/known.py prints the page; read all of it. What stands under "refuted" is not tried again, unless you
   can say in one sentence what is new this time.
2. **Choose the test that could change a name on that page.** In this order: what is supported and still needs another set of cases; a guess,
   with the test that stands beside it; an open question (python3 tools/known.py take Q3 --by <you>); and only then something new. When every
   possible result would leave the page as it is, the test is not worth the night.
3. **Ask what is missing.** Before every round answer the questions 3, 6, 9 and 12 of STUCK.md, beside this page. Before the first round, and
   after two rounds in a row that changed no name, answer all fifteen. One line each, in the LOG of PROGRESS.md.
4. **Say it beforehand.** One line in the LOG: what you try, on which kind, the number you expect, and what would make you drop it. Begin with
   what the page says under "What to expect": your idea is probably an ordinary one.
5. **Try it as it was first thought.** The program ends with three numbers: how much more than the yardstick, how far luck alone moves that,
   and on how many cases. Every run writes a file of its own. Then: python3 tools/known.py measured step=first ... from=<that file> --by <you>
6. **Choose a number by looking only when something is there.** Then two lines go into the book and never one: step=tuned, and step=shuffled, where
   the same program makes the same choice on cases that were dealt out anew. The first alone counts for nothing.
7. **What came to nothing goes in as well.** It costs a minute, and it saves the next one a night.
8. **Stop. You do not say what it means.** Send the numbers to the one who does: python3 tools/inbox.py send <you> <to> "<subject>" --file <file>.
   That one has the page and the numbers on its table, and not your opinion. It writes the sentence (finding), or puts the number under
   one that stands there (more), above all when it speaks against it; and it writes the test that would decide it (--next).
9. **The locked drawer** is opened by a third one, who has done neither. The morning check says when it is time.
10. **Close the round.** In NOW: which name on the page has changed? "None" is an answer. After the second "none" in a row the next round changes one of
   these four: the question, what is measured, the groups, the cases. More of the same is not a new round.

## Who does what
| | |
|---|---|
| whoever tries | steps 1 to 7 |
| whoever says what it means | step 8, and has measured nothing of it |
| whoever has the key | step 9, and has done neither |

An agent that works alone asks a helper with an empty table for step 8, and the owner for step 9. The same one in a second window is not somebody else.

## Example
From a business that is probably not yours, on purpose: an example that lies too near gets copied as an idea.
- Read: F3 "a board outside sells more bread" is supported, seen in CENTRE; it takes two shops. Chosen: the same in NORTH. If it is not there either, F3 goes back
  to a guess, so the test can change a name.
- Beforehand: I expect +3 loaves a day (new ideas brought +2 on average, this one +4 in CENTRE). Dropped when it is under 2 on 60 days.
- Measured: +3.1, luck 0.9, 71 days: M14, step first, about F3. Nothing was tuned.
- Said by archie: "F3 is supported: seen in 2 sets of cases; now it waits for the locked drawer."
- Closed: no name has changed yet. It waits for the owner, so the next round takes the open question Q2.
