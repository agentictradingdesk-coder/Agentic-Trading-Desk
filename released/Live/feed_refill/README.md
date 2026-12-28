# Live/feed_refill: the next-day gap refill's home (V1.2, TEST)

Edition: LIVE_FEED_REFILL_V1_3_1 (pages only; code byte-identical to LIVE_FEED_REFILL_V1_3).

LIVE4, 31 Oct 2026 (V1.0 30 Oct). The architecture is ARCHITECTURE.md (made from ARCHITECTURE_TEMPLATE_V1). Built to the team's tool protocol V4.13.
Run and update rules: PROTOCOL_LIVE_V1.md (Live/ in GitHub; team/LIVE4/homes/ in the dev tree).

## What it does
Fills the recorder's trade and aggTrade holes of one UTC day (named by FEED_ROOT/marks/marks_<day>.tsv) from Binance's published daily files (data.binance.vision), into REFILL_OUT as parts plus REFILL_REPORT_<D>.json: rows filled, still open, unfillable (ids Binance does not publish).

## How it runs
not a service: one run per day after Binance publishes (from about 08:00Z the next day), as a runner job: `bash feed_refill.sh submit settings/SETTINGS_<machine>.env refill <YYYYMMDD>` (the 28 and 29 Oct refills: J20263848, J20264301)

From the installed edition `~/volat_release/Live/feed_refill/current` (V1.1 since 31 Oct 00:31Z), never from the dev tree.

## The one command
```
bash feed_refill.sh check  settings/SETTINGS_<machine>.env
bash feed_refill.sh units  settings/SETTINGS_<machine>.env                        # tests, guards, mutants, the planted run twice EQUAL
bash feed_refill.sh equal  settings/SETTINGS_<machine>.env <old edition folder>   # the change gate: old vs this home, every file EQUAL
bash feed_refill.sh refill settings/SETTINGS_<machine>.env <YYYYMMDD>
bash feed_refill.sh read   settings/SETTINGS_<machine>.env <run folder>
bash feed_refill.sh submit settings/SETTINGS_<machine>.env units|refill <YYYYMMDD>
```
Exit 0 done, 2 refused, 3 a check or suite failed. Outputs only in OUT; one ledger line per run.

## Data and settings (inputs checked first; data never copied)
| key | what | read/write | rebuild |
|---|---|---|---|
| FEED_ROOT | the recorder's root (marks/) | read | see Live/feed |
| CACHE_TRADES, CACHE_AGG | Binance's daily zips once downloaded | write (cache) | yes: downloaded again |
| REFILL_OUT | refill parts and reports | write | yes: run the day again |
| OUT, FORBID, QUEUE, MAX_JOB_MIN | this command's outputs, the isolation proof's forbidden roots, the runner queue | - | - |

## Where things are
- `code/`: the refill's own code by layer (fr_l0_base, fr_l2_inputs, fr_l3_rules, fr_l4_store) and its two runners
  (run_vision_refill_v1: trades; run_vision_aggrefill_v1: aggTrades). This home is the code's only source (V1.2).
- `tree/team/FEED/`: the recorder's signed library (release_v17_2/feed_v16_refill.py, pin 15699ac599a971e2) and gate wait
  (code/gate_wait_v1.py, 1 patch), exact copies. `bin/`: the home kit. `docs/`: the V1.1 vision_refill notes.
- `tests/`: the runners' 19 tests, the structure guards, the mutants, the change gate, this home's own tests and the kit's.
