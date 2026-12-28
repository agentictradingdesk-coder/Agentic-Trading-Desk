# Building a tool that can be trusted

One way to build or change a tool, the way safety-critical software is built: requirements before code, what
could go wrong before code, every requirement proved by a test, and a check by someone who did not build it, more of
it the more harm a fault could do. A program (tools/check_trace.py) checks the parts a program can check.
why: book chapter 8 (aviation DO-178C, medical
IEC 62304, the Federal Reserve's model risk guidance, MiFID II RTS 6, the SEC's Knight Capital order, Leveson's STPA)

## The levels
| level | a fault can ... | examples | what it needs |
|---|---|---|---|
| C | cost money, or give the owner a false finding to act on | the referee, the owner's count, the walk, the score, the luck check, the money count, paper trading, size, the stop rule, the seal, the final test, the guard | everything below, and a review by someone who did not build it, for the exact version in use |
| B | mislead a study, with a level C check standing behind it | the autopsy, the check_ programs, the plan, the findings register, blinding, the world maker | everything below, and a second agent's review |
| A | inconvenience only; no decision rests on it | figures, tidying, reports | purpose, requirements, tests |
A tool without a card counts as level C until the owner sets its level (the medical standard's rule: unclassified is
the highest class). Only the owner sets or lowers a level.

## Reviews and tests end by a rule
An adversarial reviewer always finds something: the first level C tools of the lab this kit comes from went through seven
rounds of 18, 14, 12, 11, 11, 12 and 9 findings, each round finer than the last. So every review and every test has a pass
rule written before it starts, and every finding is classed:
- **Class 1, always fixed with a test:** a finding that could let the future in, let something false pass or something
  true fail, lose money beyond a known bound, spend a held-back opening, or let a record be changed unseen.
- **Class 2, fixed if cheap, otherwise named and logged:** everything narrower (a format, a message, a test that could be
  stricter, a case no input of the lab can produce). Each one not fixed is written in docs/KNOWN_RISKS.md with its review,
  why it is not fixed and what would make it class 1, and the owner accepts it by name.
- **The pass:** a level C tool passes its review when a round finds no class 1 finding; its review line is then written
  with the tool's fingerprint, naming the class 2 findings accepted.

## The ten steps (a new tool, or a change to one)
1. **Purpose and level.** One paragraph: what decision the tool serves, and the worst a fault could do. The owner sets
   the level. File: tools/cards/<tool>.md, from tools/cards/_TEMPLATE.md.
2. **Requirements.** Numbered sentences, R1, R2 ..., each "the tool shall ..." and each testable, including what the
   tool must refuse. Written before any code.
3. **What could go wrong.** For every action the tool takes (it reads, it decides, it writes, it opens, it refuses), the
   four ways it can be unsafe: done when it should not be; not done when it should; too early or too late (or in the
   wrong order); too long or too short. Each that matters is a hazard, H1, H2 ..., with the harm and a guard, and the
   guard is a requirement. (STPA, the unsafe control actions; Leveson.)
4. **Design.** Inputs (exact files and columns), outputs, what it may read and write, which time each value is known at
   (the clock), and which existing tools it reuses. Reuse first: a new tool that repeats an existing one is refused in review.
5. **Tests before code.** At least one test per requirement in tools/tests/run_tests.py, each named with the
   requirements it proves, in brackets: "TR2 one trade worked out by hand [trade R2, R3]". Answers worked out by hand,
   bad input refused, every guard tried with a planted fault. A test that cannot fail is not a test.
6. **Code.** The smallest version that passes. Then python3 tools/check_trace.py <test output>: every requirement of a
   level B or C tool has a passing test, every test names a real requirement, every hazard has a guard that exists.
7. **Independent review, with a pass rule.** Level C: Skeptic (tools/run_skeptic.sh) or a seat outside the build reviews
   the card, the code and the tests, and the review line is added to the card with the tool's fingerprint. Level B: a
   second agent. Every finding is put in one of two classes, by the rule below, and a review ends by the rule, not by
   the reviewer running out of things to say.
8. **Trial where the answer is known.** In the simulator, against pass rules written first (book chapter 42).
9. **Release.** python3 tools/check_trace.py --run --release <tool>.py runs the tests itself and refuses the release unless
   the tool, and every tool it runs, has a card, every requirement is proved, and every level C one has a PASS review of
   this version of its code, card, tests and dependencies. Any change
   starts again at step 2: the requirement first, then its test, then the code, then a new review.
10. **In use.** Every fault found becomes a requirement and a test (and a line in docs/KNOWN_RISKS.md if it cannot be
   closed), so the same fault cannot come back. A warning that matters stops the run; it is never only a message.
