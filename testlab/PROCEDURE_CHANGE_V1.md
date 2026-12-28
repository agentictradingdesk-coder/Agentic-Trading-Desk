# How a procedure changes (V1, 9 Dec 2026)

Why: the lab owns every procedure, so a procedure changes only through this lab procedure.

## Who owns what
- **The lab owns every procedure**: the procedure pages (docs/procedures/*.md), the procedure keeper and its checks (tools/proc/*.py,
  tools/proc/seats/*.py), the procedure lists (tools/proc/procedures/*.toml) and Archie's tools (tools/archie/*.py), as well as the
  lab's own programs (testlab/keeper/*.py).
- **Anyone may ask** for a change: Archie (a rule broken twice: the change goes to the step, never a new program), Maestro, Sleuth,
  any seat. They write a request from `testlab/templates/PROCEDURE_CHANGE_REQUEST.md` and send it to the lab owner.
- **Maestro keeps its own small changes** to the wording of duty texts, role files and the start message through
  `tools/crew_change.py` (already checked, and taken back when the day after is worse). Adding or removing a procedure, a check or
  a guard goes through the lab.

## The steps
1. The request: from, file, why, evidence (paths that exist), what changes, how we will know it works.
2. The lab owner writes the test first, and runs it on the file as it is: it must FAIL.
3. The lab owner changes a copy, never the live file, and runs the test on the copy: it must PASS. Then the file's drill, whole.
4. The proof file: what was run, its result, and the live file's name.
5. The install, from the team folder:
   `STAGED=<copy> python3 testlab/keeper/lab_install.py install <copy> <live file> <proof> <label> --request <request.md> -- <test>`
   It refuses when the request is missing a line or names evidence that is not there, when the test passes on the old file (it
   shows nothing), when the test fails on the copy, or when the proof is older than the copy. It keeps the old file as
   `<file>.pre_TESTLAB_<UTC>_<label>` and writes a row to testlab/keeper/INSTALLS.tsv (the request, the failing-before result).
   For a test that needs the rest of the folder, `testlab/keeper/run_staged.py <live file> -- <command with {COPY}>` runs it on a
   copy of the folder with the staged file in place.
6. The lab owner tells the requester what changed, and Archie's next sweep reads the change.

## Changes made outside the gate
The flow guard checks every minute (S16) that each watched file is as its last install says. A file changed by hand is written to
testlab/keeper/LIVE_EDITS.tsv and is a lab owner case until it is put back or installed through the gate.

## Checks
testlab/keeper/run_procgate_test.py (G1-G10, proof testlab/proofs/PROCEDURE_GATE_20261209T074205Z.txt).
