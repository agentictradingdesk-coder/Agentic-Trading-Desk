# Conventions: what a question means where it says nothing

Every QUESTION.md inherits these. A question may change any of them by saying so in "What the words mean". Agents use
them as they use the question's own meanings, and stop to ask only about what neither settles (AGENTS.md, "The question").
why: live test N2 (1 Dec 2026): three Doc sessions rightly stopped on an unclear question, and each also asked about
window edges, month boundaries and random draws that no owner should have to spell out in every question. Live test N2b
(same day): with this file in place, the same sessions asked only about the question's real gap, and found two points
this file left open (items 6 and 8, now settled).

1. **Windows before a moment.** "The last w minutes" at moment t runs from t - w to t, both ends included.
2. **Windows after a moment.** "Within w minutes after" moment t runs from just after t to t + w, t + w included.
3. **Waiting.** "Only when w minutes have passed" since t means at t + w or later.
4. **Which month, which hour.** An event belongs to the month, day and clock hour in which it is seen.
5. **Edges of the data.** An event whose windows would reach outside the months under Data is not counted. The report
   says how many were left out this way.
6. **Missing readings.** A window works on the readings it has. If more than one reading in ten is missing in any one
   window the event uses (each window counted on its own), the event is not counted and the report counts it as
   unknown, with the reason.
7. **Ties.** When two moments share the highest or the lowest value, the earlier one counts.
8. **Random draws.** One generator per run, Python's random.Random(seed) with the question's seed; draws in time order,
   subject by subject in the order listed under Data. Several items drawn from one pool are drawn without repeats
   (rng.sample). The command saved with the results records the seed.
9. **Percent.** pct means percent of the reference the meaning names; a share is written as pct unless the question asks
   for a ratio.
