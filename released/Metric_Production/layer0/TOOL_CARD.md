# layer0: tool card (Metric_Production)

Edition: LAYER0_V1_2_4. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
The 38 layer-0 producers (`producers/LIST.txt`) build one day's `BASE.<G>` and `TAIL.<G>` parts, then the day is published into the lab days [README.md].

## Use it when
- you need the nightly's layer-0 pass;
- you need one published day, or one producer, made again and compared (`remake`, `compare`).

## Do not use it for
- add-on parts: `x1_chains`; PRICE: `price`; PCT: `pct`; LAB: `lab`.

## Run it (as runner jobs)
```
bash layer0.sh check settings/SETTINGS_MAC_MINI.env
bash layer0.sh units settings/SETTINGS_MAC_MINI.env
bash layer0.sh run settings/SETTINGS_MAC_MINI.env <J> <CAP> [NPASS] [SWAP_LOG] [GAPS]
bash layer0.sh remake settings/SETTINGS_MAC_MINI.env <J> <DAY> <TAG r<n>> test|test-noaside|real [G,G,..]
bash layer0.sh compare settings/SETTINGS_MAC_MINI.env <J>
```
One producer alone: `remake ... <DAY> <TAG> test-noaside <G>` builds G into a test root on the day's packs as they are [README.md].

## Read it right
- Exit 9, 'STOPPED by a signal': the runner's stop or watchdog stopped it [README.md].
- A run ends `ISOLATION OK` or `FAILED` [README.md].
- `current` here is behind the held editions listed in `INDEX.md`.

## Where things are
Each producer's card and readings: `producers/<G>/`. Data and paths: `settings/SETTINGS_EXAMPLE.env`.

## What the arguments mean
`<J>` is the job's claim number; the run folder is `RUNS/y_<J>`. `<TAG>` is the remake's tag, r<n>. `remake ... test` writes into `TEST_ROOT/remake_test_<TAG>` and compares it with the version in force. `compare <J>` reads that remake's `REMAKE_COMPARE.tsv`: every member EQUAL is exit 0, anything else is 3 [layer0.sh header].

## How to change it
The steps are in `README.md`, "How to change this tool".
