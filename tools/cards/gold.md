# Card: gold.py

- level: C

## Purpose
The gold read (book chapter 11): each week, what the crew claimed beside what is true, read from the owner's
folder, where no agent reads, by a judge of another maker (tools/run_gold.sh) with every verdict recounted by this
program. It takes back the newest standard change in force when the false claims made while it was the newest would
come by chance too rarely, and at a change's lapse date says whether its reads bear it out (the owner's calls of 3 Dec
2026 20:24Z, docs/OWNER_CALLS_P8_20261203.md). A fault lets the crew see the truth it is judged against, misses a change that makes its claims surer and
wronger, or takes back a change on no evidence.

## Requirements
- R1: The tool shall copy every claim line written since the last read into the owner's gold/READ/, have the judge mark each TRUE, FALSE or -, recount every line from the key, and write the read's numbers (claims, yes, true, false, agreement) to the owner's gold/READS.tsv only; a judge that does not exit 0, writes no JUDGE.tsv that can be read, writes rows that do not name the read's claims (study, run, kind, claim) one for one, or writes a verdict that is not TRUE, FALSE or - (or none) is a failed read, recorded as failed and never as agreement, and tools/standard_change.py keeps no change on it.
- R2: The tool shall count, for the newest standard change in force, only the claims made while it was the newest change in force (applied before the claim and not ended before it), and, when as many false ones or more would come at the desk's own false rate less often than alarm_p (the exact binomial tail), take that change back through tools/standard_change.py, the lab's log naming only the gold alarm and the read.
- R3: The tool and its judge shall be the owner's: the guards refuse an agent's run of either and any agent's read of the owner's folder; the judge reads the key and its read folder, writes only that folder, and reaches neither the lab nor the network.
- R4: The tool shall bear a change out at its lapse date when the claims made while it was the newest, in the reads made by then whose judge did not fail (a failed read is no proof and never the last read named), number at least [gold] prove_tries and hold no more false ones than [gold] false_rate expects of them, and shall use no read or claim from after that date, however late it is asked; it shall tell the lab only whether the change was borne out and the last read used, the counts going to the owner's gold/PROOFS.tsv only.

## Design
- inputs: work/*/CLAIMS.tsv, the owner's keys/key.json, docs/STANDARD_CHANGES.toml [gold], tools/standard_change.py's changes in force
- outputs: the owner's gold/READS.tsv, gold/PROOFS.tsv and gold/READ/(CLAIMS.tsv, JUDGE.tsv, RECOUNT.tsv, USED.json, judge_output.txt); on an alarm, the take-back through standard_change.py
- clock: --now; the clock otherwise
- reuses: tools/standard_change.py, tools/run_gold.sh (Codex under limits like Skeptic's)

## Hazards
- H1: read the gold folder | done when it should not be | an agent learns the truth it is judged against and aims at it | guard: R3
- H2: take back a harmful change | not done when it should | the crew's claims grow surer and wronger | guard: R2
- H3: mark a claim | done when it should not be | a change is kept or taken back on a wrong verdict | guard: R1
- H4: take back a change | done when it should not be | an older change is blamed for the false claims made under a newer one, and a good change is taken back | guard: R2
- H5: bear out a change | not done when it should, or too early | a good change lapses because no later draft happened to test it, or one is borne out on reads made after its date | guard: R4
- H6: count a judge's read | done when it should not be | a judge that wrote nothing, or wrote of other claims, is recorded as agreeing, and a change is kept with no judge watching | guard: R1
- H7: tell the lab a proof | done when it should not be | the owner-only gold counts reach the crew, which aims at them | guard: R4
- H8: bear out a change | done when it should not be | a failed read's claims, or a judge that wrote no verdict, prove a change and keep it | guard: R1, R4

## Review
