# x1_chains: tool card (Metric_Production)

Edition: X1_CHAINS_V1_0_6. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## Part-day mode (X1_CHAINS_V1_0_6, opt-in; the nightly never calls it)
`bash x1_chains.sh partday <settings> <D> <HH> [chains]` runs the chains on a part day: D may be today (UTC). Guards, all before any output
(exit 2): HH 01..23, the cut not in the future; LAB_DAYS, WORK, RECEIPTS, R6 and PACKS must not resolve to the nightly's own roots (this
home's settings/SETTINGS_MAC_MINI.env); LAB_DAYS/day=D a real folder, not inside the nightly's lab days, holding `PART_DAY.json` {day: D,
cut_hour: HH}. The chains carry state day to day in WORK/X1_<chain>: the part day's WORK must hold a copy of D-1's carry (the caller makes
it; never the nightly's WORK). TARDIS should be the part day's feed root (feed_day partday). The run folder is `x1_<D>_H<HH>_*`; INPUTS.txt
and RESULT.txt name the cut. `run` is unchanged: it still refuses today.

## In one line
The add-on producers of the nightly build: X1.BOOKX, X1.COST, X1.VOLX, X1.POSX, X1.FLOWX, X1.LIQX and X1.RETX of one day [README.md].

## Use it when
- you need these parts of a day made, filed the nightly way, or compared with a reference.

## Do not use it for
- BASE parts: `layer0`; the Context readings: `context_producer`; Hyperliquid parts: `hl_live_day_tool`.

## Run it (as runner jobs)
```
bash x1_chains.sh check settings/SETTINGS_MAC_MINI.env
bash x1_chains.sh units settings/SETTINGS_MAC_MINI.env
bash x1_chains.sh run settings/SETTINGS_MAC_MINI.env <D> [COMBO3,LIQX,RETX,POSX1,FLOWX]
bash x1_chains.sh file settings/SETTINGS_MAC_MINI.env plan COMBO3 <D> <D> --tardis <root> --quota 3
bash x1_chains.sh same settings/SETTINGS_MAC_MINI.env <D> <reference lab_days>
bash x1_chains.sh submit settings/SETTINGS_MAC_MINI.env <claim> <D> [chains]
```

## Read it right
- POSX runs before FLOWX [README.md].
- To rebuild a lost day D, its state of D-1 must be in WORK; then `run D` [README.md].
- `current` here is behind the held edition listed in `INDEX.md`.

## Where things are
Each producer's card: `producers/`. State by chain: `WORK/X1_<chain>`. Dev home: `team/LAYERS/homes/x1_chains`.

## How to change it
The steps are in `README.md`, "How to change this tool".
