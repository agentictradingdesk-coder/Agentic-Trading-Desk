# Hyperliquid node conversion — A45 successor candidate

Convert exchange node archives into input-shaped Parquet tables: fills, positions and ledger. This is research input preparation, not a metric producer or a trading model. Existing independently reviewed Sep2025–Feb2026 tables remain the reader input; no historical rebuild is required by this software repair. Candidate release approval remains pending.

## Run one scratch day

From `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics`, read `team/FEED/stops/BACKFILL_GATE.txt` and run only on RUN. Stop owned work on PAUSE. Use analyst Python, taskpolicy -b, nice10 and one numerical thread; coordinate disk work with the recorder.

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
taskpolicy -b nice -n10 ${HOME_DIR}/dev/venvs/analyst/bin/python3 -B \
 team/RESEARCH/tools/hl_node_read/run_hl_convert_v1.py \
 --first 20251010 --last 20251010 \
 --out ${DATA_DRIVE}/judge_scratch/work_OX-DATA/A45_example_NEW \
 --run A45_example_NEW
```

Use a fresh isolated output and owned run ID. Default raw input is `/Volumes/SEAGATE8/volat_archive/hl_node_data`; default stage area is `${DATA_DRIVE}/judge_scratch/work_HL`. Optional --raw, --work, --streams change settings, not code. The task authorization is one scratch date, never a year producer rebuild. No March2026+ input for this task.

Expected terminal line: `ONE COMMAND HL END ok=1 failed=0`, exit0. Any failed/unprocessed requested day counts in failed and returns exit1. Missing gate import refuses with NO_GATE; it is never skipped. An exception or missing terminal acceptance is not successful completion.

## Data and definitions

`node_fills_by_block/YYYYMMDD/H.lz4` contains account-side fill rows. Keep both sides and exact px_text/sz_text; block time partitions the day, not local arrival time. `misc_events_by_block` contains positions/funding and ledger events. `convert_many` parses each misc block once for both tables. Native PERP, spot and HIP3 remain distinct; a dex:COIN name is HIP3 before direction-based classification. Unmapped words are retained/named.

Output: `<out>/<fills|positions|ledger>/day=YYYYMMDD/{part.parquet,manifest.json}`. Schema and field semantics: CATALOG_V1.tsv. Reader: `hl_node_read.read(day,stream,columns,coins,purpose='research',root=...)`. It checks lab3 law and authenticates the part. Producers use `/Volumes/SEAGATE8/volat_archive/hl_cols_rebuild_78fa56c5`, not the historical flawed build or a fresh incomplete trial.

The required next-day hour0 prefix supplies blocks whose block_time still belongs to D. No later-day value is retained. A missing/cut/unreadable hour is dropped whole and named HOLE. Tail completeness and actual own_last_block_time_us are explicit. Preflight is called before source payload reads; it checks real dates, streams, raw-store law, task permission, protected output paths, decoder and gate.

Ledger limits: only the first account of a multi-account event is retained; amount follows the catalogue's amount/usdc fields, so vaultWithdraw/liquidation amounts can be null; token defaults to USDC if omitted. No current producer consumes ledger. Do not reinterpret it as complete external capital flows. The historical partial flag names Sep27's startup; hole/tail metadata, not that flag alone, determine coverage.

## Lifecycle and receipts

The public runner stages authenticated copies, converts, verifies part hashes and cleans eligible owned staging copies only. Failed days retain staging. Never delete raw archives or published table roots. Paired misc conversion preserves per-table row-group ordering. New software changes code_sha16 in manifests; Parquet bytes and remaining semantic manifest fields must match the reviewed generation on the one-day comparison.

`verify_vintage(first,last,root,receipt)` checks every existing part hash and manifest identity, then atomically writes COMPLETE_VERIFIED_VINTAGE with stream/day/part/manifest/code sha16. It does not rebuild data. The181-day vintage is Sep1–Feb28,543parts, generation78fa56c57aaf2ab9. LEAD's independent review reports all181 complete; BUILD1 completed Feb7ledger and Feb8–28 after the outside driver stopped. That driver's stale159-day checkpoint is not the whole-store status. Its stop cause is unknown; no evidence supports inventing one.

A45 verification and release evidence: `team/OUTSIDE/DATA/hl_v2_fixes/`. The release manifest pins source, runner, catalogue, tests, runtime dependencies and the verified-vintage receipt. labcore V2_6 is the shared dependency. Run labcore.release.check before accepting this exact candidate.

## Troubleshooting

- BAD_DAY: invalid/reversed date; use real YYYYMMDD.
- BAD_STREAM: select fills,positions,ledger exactly once each.
- NO_DECODER: install/restore the approved lz4 executable through the owning seat; do not produce an all-hole day as a substitute.
- STORE_REFUSED: lab3 law or the task's stricter permission disallows the date.
- OUT_IS_STORE: choose an isolated scratch output, outside inputs/shared stores.
- NO_GATE: restore gate availability or wait for RUN; never bypass it.
- VINTAGE_MISMATCH / PART_MISMATCH: preserve evidence and investigate; do not certify the range.
- Failed day: inspect RUN.log and RECEIPT.tsv, preserve partial artifacts, correct cause and use a fresh scratch attempt.

## Performance and release limits

The original60-minute whole-history target was missed. Independent LEAD replay on20251123:65s/day and1.43GB peak memory. These are quiet-day measurements, not a crash-day or concurrent-disk guarantee. A45 declares a6000MiB peak process memory ceiling and900s one-day test budget for20251010; actual receipt controls the verdict. Cold reads under competing archive I/O can take much longer. Shared hashing uses labcore.ids.sha16_file, which reads each file in memory; include that cost in peak RSS.

A45's real20251010 trial passed after archive contention was removed:308.964s conversion,317.105s total including reference authentication,5570.6875MiB peak process memory. All three Parquet parts were byte-identical to generation78fa56c57aaf2ab9; strict canonical JSON comparison matched all manifest fields except software code_sha16. Receipt: team/OUTSIDE/DATA/hl_v2_fixes/CONVERTER_DAY_20251010.json and STRICT_MANIFEST_COMPARISON.json. This crash day is not a one-minute conversion guarantee.

The read-only181-day verification also passed:543existing parts,659.054s,4352.75MiB peak; CONVERSION_181_COMPLETE.json is pinned in this release. This verifies the recorded inventory and fingerprints, not independent raw arithmetic on every day. No existing converted day was rewritten. Final reviewer signoff, broader input proof and the speed bar remain separate. No live arrival or predictive-value claim.
