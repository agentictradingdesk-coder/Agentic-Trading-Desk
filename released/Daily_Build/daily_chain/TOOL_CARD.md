# daily_chain: tool card (Daily_Build)

Edition: DAILY_CHAIN_V1_0_2. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
The machinery that builds each finished day: the hourly tick, the supervisor of day D and its job maker [README.md].

## Use it when
- you need to know how the nightly build runs, or why a day's jobs were filed;
- you want to see day D's job texts without filing anything (`dry`).

## Do not use it for
- making one part of a day alone: use that part's own tool (`Metric_Production/AGENTS.md`);
- the downloads or the feed day alone: `downloads`, `hl_download`, `feed_day`, `roster` in this area.

## Run it (as runner jobs; the LaunchAgent com.volat.layers_daily runs `tick`)
```
bash daily_chain.sh check <settings>
bash daily_chain.sh units <settings> [<D>]
bash daily_chain.sh tick <settings>
bash daily_chain.sh supervise <settings> <D> <J>
bash daily_chain.sh dry <settings> <D>
```
Settings: `settings/SETTINGS_MAC_MINI.env`; keys in `settings/SETTINGS_EXAMPLE.env`.

## Exit codes
0 done; 2 refused before any output; 3 a check failed; 4 units red; 7 a pin or an install missing [README.md].

## What you get
`dry` writes day D's job texts to `OUT/dry_<D>_<stamp>/texts`. `supervise` runs units, installs, the 24 seals (420 s) and build_day_r1 [README.md].

## Read it right
- The steps call the tools listed in `TOOLS_R1.tsv`, each read once from its `current` when the job starts. A current that differs from the release the chain was proven with is said on the board and followed.
- A day the recorder has not sealed by D+1 06:00Z waits; the data seller fallback is retired [README.md].

## Where things are
Run folders: OUT in the settings. Dev home: `team/LAYERS/homes/daily_chain`. Way back to the dev tick: `README.md`.

## How to change it
The steps are in `README.md`, "How to change this tool".
