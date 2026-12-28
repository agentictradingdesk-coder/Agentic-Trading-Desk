# roster: tool card (Daily_Build)

Edition: ROSTER_V1_0_3. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
The week's two coin lists of Monday M: the build roster and the year roster [README.md].

## Use it when
- you need the weekly roster job, or a test of it on a Monday.

## Do not use it for
- changing which coins are kept: the rule and the owner's drops decide that.

## Run it (as runner jobs)
```
bash roster.sh check settings/SETTINGS_MAC_MINI.env
bash roster.sh units settings/SETTINGS_MAC_MINI.env
bash roster.sh run settings/SETTINGS_MAC_MINI.env <Monday> [publish]
bash roster.sh same settings/SETTINGS_MAC_MINI.env <run folder>
```
Without `publish` both lists go to a new run folder. `same` compares a run with the published files, byte for byte.

## Exit codes
0 `RUN <M> PASS`; 2 refused; 3 a step or a check failed; 4 `WAIT`: LIVE4's live list of M is not there yet, run again later [README.md].

## Read it right
Each file is written once; a file already there is ALREADY. A written week never changes [README.md].

## Where things are
Writes `BUILD_DIR/ROSTER_<M>.csv` and `YEAR_DIR/ROSTER_<M>.csv` with publish; run folders and `ROSTER_LEDGER_V1.tsv` in OUT. Dev home: `team/LAYERS/homes/roster`.

## How to change it
The steps are in `README.md`, "How to change this tool".
