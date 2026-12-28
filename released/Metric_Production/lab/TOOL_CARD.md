# lab: tool card (Metric_Production)

Edition: LAB_V1_0_3. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
Parts LAB (47 lab readings) and LABTOP (4 split top-coin codes) of one lab day, exactly as the nightly LAB sweep runs them [README.md].

## Use it when
- you need these two parts made, or compared with what is published.

## Do not use it for
- BASE or PCT, its inputs: `layer0` and `pct` remake them.

## Run it (as runner jobs)
```
bash lab.sh check settings/SETTINGS_MAC_MINI.env
bash lab.sh units settings/SETTINGS_MAC_MINI.env
bash lab.sh run settings/SETTINGS_MAC_MINI.env <DAY> [publish]
bash lab.sh same settings/SETTINGS_MAC_MINI.env <run folder>
```
Without `publish` the parts go to a new run folder. With it they go to LAB_DAYS, and the writer refuses a part that exists. `same` writes `BASELINE.tsv` in the run folder.

## Read it right
Neither producer has a producer card yet: rows of `Metric_Register/register/current/MISSING_LOG.tsv` [README.md].

## Where things are
Reads `LAB_DAYS/day=<D-1>/BASE.<G>`, `LAB_DAYS/day=<D>/BASE.<G>` and `LAB_DAYS/day=<D>/PCT`. Outputs only in OUT, or LAB_DAYS with publish. Dev home: `team/LAYERS/homes/lab`.

## How to change it
The steps are in `README.md`, "How to change this tool".
