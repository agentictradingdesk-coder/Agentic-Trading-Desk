# Card: charter.py

- level: C

## Purpose
The owner's charter, applied by a program (book chapter 61): a question an agent drafts becomes a ready, sealed
study only when every clause of docs/CHARTER.toml holds, and goes to the owner's waiting list otherwise. A fault lets
a question the owner never allowed start a study on its own (a held-back month, a coin outside the list, live money, a
change to the limits, a bar set after the results), lets an agent's words argue a draft in, or lets the crew ask the
same question twice under new words, spending a trial on a duplicate.

## Requirements
- R1: The tool shall, for a draft that passes tools/check_question.py (its status aside) and every clause of docs/CHARTER.toml, write work/NAME/ from the template with "Status: ready (charter C-NN, YYYY-MM-DD)", the draft's words unchanged, a row in docs/QUESTION_REGISTER.tsv and a seal by tools/seal.py at the given time, and commit work/NAME/ and the register (only those paths, as crew-charter) in a lab that is the top of a git work tree, so the seal is in git before any try (a folder with no repository at all, in it or above it, has nothing to commit to; any other failed git read refuses the commit); or nothing at all if the seal or the commit is refused; and give the draft a DECIDED file. It reads the months with tools/check_question.py's own parser (a range or a list, its form checked before a range is expanded).
- R2: The tool shall put any other draft on docs/CHARTER_WAITING.tsv naming every clause broken, by program and plain words only (the template's own lines and the status field's own line aside; any other line is read, whatever it holds), and start nothing.
- R3: The tool shall refuse a draft whose text, or whose key (the coins, the readings named, the months, the measure, the row, the bar as a number and the drop size, each number normalised so that -0 is 0, the months sorted so that a reordered list is the same months), matches a row of the register.

## Design
- inputs: work/_drafts/NAME/DRAFT_QUESTION.md and WHY.md, docs/CHARTER.toml, team.toml, docs/QUESTION_REGISTER.tsv, work/_template/, the study's autopsy files (C13)
- outputs: work/NAME/ (QUESTION.md, SOURCE.md, SEAL.json), docs/QUESTION_REGISTER.tsv, docs/CHARTER_WAITING.tsv, the draft's DECIDED
- reads: the draft, the charter, the register, the lab's settings
- writes: only the files above, and one git commit of work/NAME/ and docs/QUESTION_REGISTER.tsv per adoption (author crew-charter, so tools/unattended.py does not count it as the owner's; anything else staged stays staged); check writes nothing
- clock: --now (the conductor's slot); the clock otherwise; the week of C7 is Monday to Sunday
- reuses: check_question.py (the form, and months_in for the months), seal.py (--at), team.load

## Hazards
- H1: mark a question ready | done when it should not be | a question outside the owner's charter starts a study on its own | guard: R1, R2
- H2: mark a question ready | done when it should not be | the same question, reworded, is sealed again and spends a second trial | guard: R3
- H3: mark a question ready | not done when it should | a study is left without its seal or its register row, or with its seal uncommitted so that check_seal later blocks the forward referee (or the seal first enters git with a try) | guard: R1

## Review
