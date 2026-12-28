# Procedure change request: <short name>
Written by whoever needs a procedure changed (Archie after a rule is broken twice, Maestro, Sleuth, any seat). The lab makes the
change (testlab/PROCEDURE_CHANGE_V1.md). The install gate refuses it unless every line below with a colon is filled.

from: <seat>, <date UTC>
file: <the procedure file to change, from the team folder, e.g. tools/proc/seats/tidy.py or docs/procedures/TIDY_PROCEDURES.md>
why: <one or two sentences: what went wrong, or what is missing, without this change>
evidence: <paths, from the team folder, of what shows it: an incident, a keeper case, a repeat in lessons/REPEATS.tsv, a record>
what changes: <in plain words: the step, check or guard to add or change>
how we will know it works: <the test that must fail on the file as it is now and pass after the change>
