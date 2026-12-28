# intel_day_tool: tool card (Metric_Production)

Edition: INTEL_DAY_TOOL_V1_0_3. Owner: QUANT. TEST, not reviewed, per its README. Research only; nothing trades. Design: `ARCHITECTURE.md`.

## In one line
For one closed UTC day, what happened in the crypto perpetuals market and in each of about 50 coins, as one JSON file the UI2 "Market Intelligence" page reads [README.md].

## Use it when
- you need one day's report built or rebuilt.

## Do not use it for
- the readings themselves: it reads them from LAB_DAYS, LIVE_HL and NEWS_ROOT.

## Run it (as runner jobs)
```
bash intel.sh check <settings>
bash intel.sh units <settings>
bash intel.sh run <settings> <YYYYMMDD> [rebuild] [<out dir>]
bash intel.sh read <settings> <run folder>
```

## Exit codes
0 done; 2 refused before any output; 3 a step or check failed [README.md].

## Where things are
Writes INTEL_OUT. Every run: a new folder in OUT, one ledger line, ISOLATION OK or FAILED.

## How to change it
The steps are in `README.md`, "How to change this tool".
