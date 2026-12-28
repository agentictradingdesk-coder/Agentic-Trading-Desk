# hl_live_day_tool: tool card (Metric_Production)

Edition: HL_LIVE_DAY_TOOL_V1_0_3. Owner: QUANT. TEST, not reviewed, per its README. Research only; nothing trades. Design: `ARCHITECTURE.md`.

## In one line
For one closed UTC day, the Hyperliquid parts X1.HLPX, HLLIQX, HLFLOWX, HLPOSM, HLPOSX (prices, liquidations, flows by account size, positions), from the node files into the live store [README.md].

## Use it when
- you need the same night's Hyperliquid parts for the daily report.

## Do not use it for
- downloading the node files: `Daily_Build/hl_download`.

## Run it (as runner jobs)
```
bash hl.sh check <settings>
bash hl.sh units <settings>
bash hl.sh init <settings>
bash hl.sh run <settings> <YYYYMMDD>
bash hl.sh read <settings> <run folder>
```

## Exit codes
0 done; 2 refused before any output; 3 failed; 4 wait: raw hours missing, nothing written [README.md].

## Where things are
Reads HL_RAW, LAB_DAYS, GATE. Writes LIVE_HL, HL_COLS, HL_RUNS. Every run: a new folder in OUT, one ledger line, ISOLATION OK or FAILED.

## How to change it
The steps are in `README.md`, "How to change this tool".
