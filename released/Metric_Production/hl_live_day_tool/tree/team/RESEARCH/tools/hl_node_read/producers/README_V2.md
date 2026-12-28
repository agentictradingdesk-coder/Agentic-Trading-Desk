# Hyperliquid producer candidate V2

Owner-authorized successor for 41 existing readings and 11 additions: 4 price,
14 liquidation, 13 flow, 12 hourly-position and 9 minute-position readings.
This candidate is unsigned. Independent design/release approval and shared-store
adoption are pending. It makes no trading-value or live-arrival claim.

`build_hl_day_v2.py` is the public full-day builder. It reads corrected conversion
tables through `hl_node_read.read`, prepares the required preceding history,
computes dependencies, runs admission checks, and writes canonical `lab3` parts
into a configured new isolated proof directory. There is no second metric storage format.
The published converted tables and raw archives are unchanged.

The existing LAYERS producer launcher has an opt-in successor, `chains_v9.py`.
Legacy requests delegate to the unchanged `chains_v8.py`; the live scheduler is
not switched. Select a producer with `--only HLLIQX`, several with a comma list,
or exactly one reading with `--metric X1.HLLIQX.S07`. Unknown and mixed selections
fail. The selected reading is written with its quality companions. The current
adapter computes the selected families and their shared dependencies once;
it does not promise metric-proportional CPU savings.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
taskpolicy -b nice -n10 ${HOME_DIR}/dev/venvs/analyst/bin/python3 -B \
  team/LAYERS/scripts/producers_v6/chains_v9.py launch \
  --from 20250928 --to 20250929 --coins BTC \
  --metric X1.HLLIQX.S07 \
  --cols-root /Volumes/SEAGATE8/volat_archive/hl_cols_rebuild_78fa56c5 \
  --out team/OUTSIDE/DATA/my_hl_period_proof \
  --stage-root ${DATA_DRIVE}/judge_scratch/work_OX-DATA/my_hl_stage
```

Read the gate and reserve the resource slot before execution. `--dry` validates
the date/selection plan without writing. Omit `--stage-root` to read the archive
in place. Each selected day writes `<out>/day=<D>/store/day=<D>/X1.<producer>/`.
`PERIOD_COMPLETE.json` is required for the whole range. Failed attempts retain
partial output and staging, with `PERIOD_FAILED.json`; retry uses fresh roots.
The internal range adapter is not a second public command.

The staging lifecycle follows `addon_raw_v1.py` and `DAY_BUILD_FLOW_V1.md`:
prepare, authenticate, build, canonical readback, release verified copies.
The HL binding stages converted fills/positions bundles for D and D-1 (the
reader retains the preceding7,261 seconds of fills and the whole preceding
positions day for absence evidence). It keeps D for D+1 and
releases older copies after success; at range end it releases all verified copies.
It does not stage three days blindly or reconvert raw files. Archive paths and
hashes stay in output provenance after staging is deleted. Any missing/changed
original, corrupt copy or failed build prevents cleanup. Raw archives and
converted archive originals are never deleted. Staging and checks are serial.

`METRIC_COMPLIANCE_V2.tsv` is the52-row delivery checklist: each requirement has
its own status and evidence, with source fields/paths, producer home, exact build
command and output location. `team/LAB3/METRICS_HL_CANDIDATE_V2.tsv` is harvested
from the generated card JSONL and searched by the standard `where_v2` command.
These are discoverable unsigned candidates; promotion into the frozen in-force
METRICS_V1 requires the labcore release/adoption cycle. The frozen catalogue is
not silently changed. No monthly producer build is launched by this delivery.

## Inputs and preparation

- Analyst Python: `${HOME_DIR}/dev/venvs/analyst/bin/python3`.
- Corrected columns: `/Volumes/SEAGATE8/volat_archive/hl_cols_rebuild_78fa56c5`.
  Each requested fills/positions day requires its own `manifest.json` and
  authenticated `part.parquet`. Do not point at the old flawed build.
  Both current-day and preceding-day manifests must name either the current
  pinned converter or the explicitly reviewed generation78fa56c57aaf2ab9.
  Other generations are refused; matching bytes alone do not admit them.
- Independent raw proof uses `/Volumes/SEAGATE8/volat_archive/hl_node_data` and
  exactly the raw files named by those manifests. Missing/corrupt input refuses
  the check. No substitute data is generated.
- Choose a converted BUILD day from September 2025 through February 2026 and
  explicit native PERP names, for example `BTC` or `BTC,ETH`. Roster/native aliases are resolved by the A45 policy below; spot/HIP3 support or thousand-coin rescaling is not promised.
- The builder authenticates complete input parts, then uses the requested day
  and the preceding day's last7,261 seconds of fills plus its full positions
  day. Missing preceding history stays
  unknown. Global position-snapshot clocks are retained before selecting coins.
- Confirm the machine gate is RUN and reserve the agreed numerical process/thread budget.
  The converter must not compete with this bounded trial. During this delivery
  its owner pauses and reliably resumes its own process group around each trial;
  other operators must arrange the same resource slot, not kill another job.
- Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
  PYTHONDONTWRITEBYTECODE=1`; invoke under `taskpolicy -b nice -n10`.
  Both public commands check the gate repeatedly and enforce a default60s budget.

All commands below run from
`${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics`.
Use a new output directory for every attempt; an existing attempt is refused.

## Build a complete day

```bash
cat team/FEED/stops/BACKFILL_GATE.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
taskpolicy -b nice -n10 ${HOME_DIR}/dev/venvs/analyst/bin/python3 -B \
  team/RESEARCH/tools/hl_node_read/producers/build_hl_day_v2.py \
  --day 20250929 --coins BTC,ETH \
  --cols-root /Volumes/SEAGATE8/volat_archive/hl_cols_rebuild_78fa56c5 \
  --out team/OUTSIDE/DATA/my_hl_proof_20250929
```

`ADMISSION.json` records day aggregate and reconstruction checks. They are
developer admission checks, not independent raw approval. `store/` holds the
canonical family parts. Only `COMPLETE.json` means the complete requested build
finished. `FAILED.json` or missing completion means an incomplete attempt;
retain it, correct the cause and use a new output directory. Never stitch
partial attempts together. Family writes are atomic; a five-family build is
not a multi-part transaction. Consumers must require its completion receipt.

The default60s limit is an acceptance budget for the declared small trial, not
a full-roster capacity guarantee. Measured development examples: BTC Sept28
17.47s; BTC+ETH Sept29 33.59s, peak2.69GB RSS. Final pinned timing receipts are
listed in the handoff. No monthly producer build is part of this release.

## Check actual stored values against raw data

```bash
cat team/FEED/stops/BACKFILL_GATE.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
taskpolicy -b nice -n10 ${HOME_DIR}/dev/venvs/analyst/bin/python3 -B \
  team/LAB3/LAB4/proposals/weekly_routes/code/check_hl_candidate_v2.py \
  --day 20250929 --coin ETH --start-s 36060 --minutes 1 \
  --store team/OUTSIDE/DATA/my_hl_proof_20250929/store \
  --cols-root /Volumes/SEAGATE8/volat_archive/hl_cols_rebuild_78fa56c5 \
  --raw-root /Volumes/SEAGATE8/volat_archive/hl_node_data \
  --out team/OUTSIDE/DATA/my_hl_check_20250929_ETH
```

Change day, coin and minute through arguments, never source edits. A check
accepts1..10 minute points, minute-aligned start>=7260 seconds, and must end
before midnight. It reads two hours of warmup and authenticates the required
raw hour files. Remove `--store` only for candidate in-memory development checks;
that mode does not prove a stored build. A short proof is not whole-day proof.

`CHECKS.tsv` contains52 readings x3 checks: computation, meaning and raw. Each
has its own verdict and positive comparison count. `receipt.json` binds cards,
code, source manifests/raw files, sample population, actual and expected values,
clocks and empty/stale metadata. `ERROR.json` plus156 NOT_CHECKED rows identifies
a failed attempt; it is not a pass. Nonzero exit also identifies a difference.
`ok` means no observed failure in the declared sample; `complete_sample` also
requires every automated meaning check to have a valued example. All-empty
cases remain NOT_CHECKED for valued meaning, even when missingness is correct.

Float comparison uses the predeclared absolute-plus-relative bound
`abs(actual-expected)<=1e-9+1e-9*abs(expected)` in the card unit. Counts, row keys,
clocks and reasons are exact. Canonical CLOCK stores NUMBER/WORD, with stale
encoded in reason text; count semantics come from the bound card and are
checked for integer values and exact arithmetic. It does not store a per-cell
WHOLE tag. The independent parser/oracle imports no converter/producer arithmetic.
Author-written independent arithmetic is distinct from independent-person review.

## Meaning, clocks and diagnostics

`CARD_BINDINGS_V2.json` binds all52 definitions, units, input fields, clocks and
empty rules to23 current unsigned source cards. Historical stress/thin-coin
trial plans are retained as unrun; they are not silently certified by the small
acceptance examples. Automated domain/relation tests supplement the prose audit.

Fills use `(u-6s,u-1s]` or `(u-61s,u-1s]` as carded. Snapshot availability is
`max(funding_time,containing_block_time)+1s`; snapshots are admissible through
3900s, stale after3600s. These are MODEL_AVAILABLE_AT clocks, not measured feed
arrival. Missing-hour/tail spans remain unknown. First-minute new prior-cohort
readings are explicitly HOLE; the builder does not invent prior cohort state.
Opening flow is account-side position opening, not deposits. Turnover ratios
can exceed one. Fixed-cohort change is separate from price-driven membership
change. The recorded backstop method does not establish a liquidity cause.

Twelve diagnostic companions accompany the52 readings (64 stored codes):

| Family | Companions |
|---|---|
| HLPX | Q01 flags, Q02 source age, Q03 unmapped direction count |
| HLLIQX | Q01 flags and pairing quality |
| HLFLOWX | Q01 flags, Q03 unmapped count, Q04 direction disagreement count |
| HLPOSX | Q01 flags, Q02 snapshot age |
| HLPOSM | Q01 flags, Q02 snapshot age, Q05 active account count |

Q01 is categorical WORD JSON. Ages and counts are numeric, preventing text
dictionary overflow. Missing age is EMPTY NO_SOURCE_AGE; unknown counts retain
the relevant coverage reason. Reconciliation is a diagnostic receipt known at
the next snapshot, never a feature available in the preceding minute.

## LAB4 integration and release boundary

`team/LAB3/LAB4/proposals/weekly_routes/WEEKLY_ROUTES_HL_V2.tsv` supplies156
candidate routes to `code/weekly_build_v5.py`. The planner makes one shared job
per day; configure `HL_COIN`, `HL_START_S`, `HL_STORE`, `HL_COLS` and `HL_RAW`
in the job environment using the same values as the checker command. The planner
only resolves a Tardis root when a template actually requests it. ROUTED means
callable, not proven. Shared default routes and global registry are unchanged.

`RELEASE_hl_producers_V2_CANDIDATE.json` pins the executable, checks, cards,
manual, direct dependencies and labcore child release. Public day-build and
raw-check commands run `labcore.release.check` and extra runtime checks before
work. Drift refuses execution. Acceptance results and mutable status files are
outside the software manifest and bind its exact identity in their receipts.

Independent design/prose review, a different operator's input trial and exact
release approval remain open. Do not publish the candidate to shared research
stores or call it production-approved until those gates close. The implementation
plan and handoff distinguish this external approval from the engineering work.


## Shared runtime and bounded parallel writing

The common package is [producer_runtime](../../../../PRODUCERS/code/producer_runtime/README.md); metric_runtime retains compatibility imports and HL dependency planning. The existing launcher accepts `--workers 1`, `2`, `3` or `4`, with one as the default. The parent authenticates inputs once and prepares shared position indexes; coin groups run all required calculation dependencies in parallel. Whole-input admission precedes disjoint canonical writes. Each process has one numeric thread. Gate, deadline, memory budgets and canonical readback remain mandatory.

Performance evidence: team/OUTSIDE/DATA/performance_20261024/REVIEW_WEEK_P13d.md and correctness_P14/REVIEW.md. P13d completed seven52-name capacity days in480.720s (68.674s/day), day calls59.756–72.541s and mean transitions2.539s. Best historical single day54.067s is not sustained throughput. P13d214tests passed; P14 matched832raw-to-stored comparisons across52readings with at least one valued example each, not every cell/coin/branch. Current A45 delta tests and one-day20251010 receipts are in team/OUTSIDE/DATA/hl_v2_fixes. The speed target remains missed, independent approval open.

## A45 configurable operation and release

--out is an explicit fresh isolated proof root: DATA or another owned scratch folder such as ${DATA_DRIVE}/judge_scratch/work_LEAD/example_NEW. Raw/converted archives, inputs and ${HOME_DIR}/volat_store are refused. No wrapper or release bypass is needed. --coins accepts BTC, BTC,SOL or ROSTER:20261019 (also ROSTER:ROSTER_20261019.csv), resolved from knowledge/roster with a recorded sha16. Only the coin column is used. Explicit native aliases map PEPE/SHIB/BONK/FLOKI/LUNC to k-prefixed contracts; native units stay unchanged. Output names follow the requested roster names. Unknown/duplicate native selections refuse before manifests or payloads. The same selection applies to all five families. A selected reading still computes its shared dependencies.

For the historical year52 build, pass `--rosters ${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics --coins ROSTER:AUTO`.
The same public launcher chooses each day's exact Monday roster, records its hash
and output/native mapping per day, and refuses a missing week without substituting
today's roster. A roster directory itself is also accepted. Explicit coins with
this setting are checked against that day's roster. A fixed `ROSTER:YYYYMMDD`
selects that exact file for an explicitly fixed-universe capacity trial; it does
not claim historical membership. Sep2025–Feb2026 has52distinct names, with50,
then51, then52 in the dated files. Membership is not proof of an HL listing.

No-row position coins are NOT_LISTED when both days' position inputs and global snapshot support exist; that label denotes source absence in D/D-1 support, not an independently established exchange listing date. The full prior positions day is retained once for this evidence; fills retain their bounded warmup tail. Missing prior inputs do not prove absence. S07–S09 inherit unavailable position reasons, while a known zero current stock does not erase valid prior-cohort changes. Signed card amendments are proposals in DATA/hl_v2_fixes/CARD_PROPOSALS_STRATEGY.md, not signed by the author.

All public date guards consult lab3.law and intersect it with the owner's stricter A45 Sep2025–Feb2026 authorization. March–May being open in central law does not authorize this task to read them. The reviewed78fa56c57aaf2ab9 input generation remains accepted explicitly; editing converter code must not invalidate already independently checked data merely because software provenance changes.

HLPOSX now runs raw snapshot-sum/account/rate/availability checks before writing. Any admission failure prevents publication. The shared-runtime candidate is re-cut on labcore V2_6; the producer candidate binds the successor files and new checks. A release-drift refusal means inspect the exact mismatch and obtain a reviewed re-cut, never skip the check.

Cold archive reads can dominate: LEAD's different-input BTC/SOL trial took43s to read,47s total,2.88GB peak; a120s budget failed under colder conditions and concurrent disk copying starved a background read for over7minutes. Choose a measured per-day --budget-s and an uncontended slot; A45's crash-day trial uses900s, one numerical process/thread. This is a timeout budget, not relaxation of the speed acceptance bar. Keep taskpolicy -b and the recorder gate for this assignment.

### A45 real acceptance checkpoint,25October2026

On20251010, the public launcher built all52numeric readings and12quality codes
for BTC,SOL,PEPE in58.243s; period completion with canonical readback took59.173s.
Peak process memory was5.810GiB. All five admissions passed. Independent raw
arithmetic matched all52readings for each coin at20:30UTC, including clocks and
empty reasons. Automated meaning-domain checks passed140of156coin/readings;
16had no valued sample (liquidation S06–S10 for all three, and PEPE price S02).
Those remain NOT_CHECKED for valued real meaning; this is not whole-day proof
or independent-person approval. Receipts: team/OUTSIDE/DATA/hl_v2_fixes/.

The same-day current84-name roster trial was stopped after32s at13,609,232KiB RSS,
above its declared12GiB ceiling. No completion receipt was produced. Full-roster
capacity and the sub-minute goal remain unproven. This was the wrong population
for September–February; it does not establish a memory failure of the historical
52-name universe. Run that population on the same scratch date before drawing
capacity conclusions. Do not start a whole-period production build from this
checkpoint or extrapolate the three-coin timing. The converter/archive verification
passed separately and does not require reconverting existing days.

Final A45 historical-universe trial: candidate d1d50918ed82ed72 completed all52
readings+12quality codes for52names on20251010. One worker:280.024s build,
282.771s including period readback,14.114GiB peak RSS. The owner authorized
measuring actual memory and removed the provisional12GiB cap; this is not a
pass under that old ceiling. All5admissions passed.8,328,960canonical cells on
BTC/SOL/PEPE matched the earlier three-coin output exactly. Shared dictionary
strings and consumer-local liquidation-array lifetimes avoid needless allocation;
297synthetic tests pass, including failures-before for both memory controls and
historical roster handling. Formulas and contract units are unchanged.

YEAR52_RESULT.json and YEAR52_SOURCE_COVERAGE.tsv in DATA/hl_v2_fixes record the
full result. XMR,DASH,ICP,LIT have no source rows in D/D-1; position readings are
NOT_LISTED. Mapping is not listing history. Earlier valued raw proofs for the
six readings without valued samples today have unchanged formula/reference/card
hashes (INHERITED_VALUED_EVIDENCE.json); they remain explicitly inherited evidence.
Independent inside review/cards and the promised A45b review remain pending.
No whole-period build or sub-minute throughput is claimed. The final manual
re-cut changes documentation only; receipts retain the tested numerical identity.


## Weekly validation policy (owner,25Oct2026)

Scope: change validation cadence only; metric arithmetic, input authentication,
canonical format and release/adoption gates remain unchanged. The public range
launcher defaults to `--validation weekly`. The first requested day in each ISO
calendar week runs all existing independent producer admission checks. Remaining
days run basic family/coin/reading completeness, full grid, shape, EMPTY, finite
value and count checks. Every day authenticates inputs and retains producer
refusals, coverage diagnostics, canonical writer checks and range readback/hash.
Basic checks do not prove arithmetic. Full admission is the existing converted-
source check suite, not a fresh exhaustive raw-archive or human meaning review.

A partial week validates its first requested day; a Sunday-to-Saturday range
crosses two calendar weeks and therefore has two full days. Each new invocation
starts fresh; one-day calls conservatively run full validation. No pass is reused
across releases, selections or separate invocations. `--validation full` checks
every day, and is required for release/correctness benchmarks that claim this.
A failed check stops the range; there is no automatic downgrade or skipped full
day. Retry uses a fresh output root. The first day also checks every new release
before later basic days in that invocation.

`VALIDATION.json` and `COMPLETE.json.validation` name BASIC/FULL via `level`, the
policy version and weekly full-day receipt. Skipped arithmetic in ADMISSION.json
has `ok: null`, `status: NOT_RUN_WEEKLY_POLICY`, never PASS. PERIOD_COMPLETE.json
and public `--dry` contain the exact per-day validation plan. Production approval
remains separate. This owner-authorized schedule supersedes the earlier wording
that every day must execute all arithmetic admission checks. Cards remain
unchanged pending STRATEGY adoption of this operational-policy proposal.


## Owner-authorized historical build on the Mac (25Oct2026)

The owner now requests Sep2025-Feb2026 production in the normal producer store.
Use the same `chains_v9.py launch` with `--store-root ${HOME_DIR}/volat_store/lab_days`
and a fresh `--out` for receipts. Code home remains this registered producer
folder (prod_HLPX_v2.py, prod_HLLIQX_v2.py, prod_HLFLOWX_v2.py, prod_HLPOSX_v2.py,
prod_HLPOSM_v2.py). Binary outputs go directly to the normal canonical path
`${HOME_DIR}/volat_store/lab_days/day=YYYYMMDD/X1.<family>/`, through the existing
shared writer. The output option without store-root remains scratch proof mode.

Only those selected HL parts are written/read back; existing parts refuse the
build rather than being overwritten. Other producers and FORMAT.json stay
unchanged. The canonical writer commits each part atomically; the range is not
one transaction. Require the corresponding day receipt and range PROGRESS or
PERIOD_COMPLETE for verified completion; failures retain honest partial outputs.
This is explicit owner authorization to produce the data, not independent-person
approval or a live scheduler switch. Use historical --rosters and ROSTER:AUTO.
