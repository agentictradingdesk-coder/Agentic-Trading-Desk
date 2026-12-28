# Shared producer runtime — candidate V1

One maintained home for reusable metric-build optimizations. HL's five producers use this package through compatibility imports; other producers can opt in without copying an engine. Existing frozen releases are unchanged. Candidate execution is not independent production approval.

Add `team/PRODUCERS/code` to the launch environment's Python path. Use analyst Python and the pinned NumPy/PyArrow versions; no installation or extra service is needed.

```python
from producer_runtime import PreparedInputs, column, dictionary
from producer_runtime.prepared import words, select_where
from producer_runtime.grouping import grouped_indices, signed_group_sums
from producer_runtime.inputs import ConvertedInputs
from producer_runtime.parallel import run_jobs
from producer_runtime.checks import run_checks
from producer_runtime.canonical import write_part
```

## Interfaces and ownership

- `PreparedInputs(max_bytes=1<<30)`: scoped immutable Arrow-column/dictionary/filter cache. Repeated callers share one implementation and one context, including old HL imports. Mutable dict fixtures are uncached. Exit and exceptions clear retained references. A bounded cache can evict; do not promise unconditional zero rereads.
- `column`, `dictionary`, `words`: numeric, nonnull categorical and nullable text preparation respectively. `words` preserves actual None, empty strings and defaults. All callers still define the source population and meaning.
- `grouped_indices`: stable grouping; `signed_group_sums`: positive/negative group totals using the original within-group order and NumPy sum. No tolerance changes or cumulative-sum substitution.
- `ConvertedInputs(reader, max_bytes=2<<30)`: invocation-local cache for authenticated `root/stream/day=YYYYMMDD/{manifest.json,part.parquet}` bundles with a `block_time_us` column and the standard day/stream/columns/coins/window reader API. It reuses only covered windows with unchanged bindings and file identities. Other source layouts need an explicit adapter; this is not a universal arbitrary-file reader. `retain(days, from_us=...)` can retain only the explicitly declared next-day lookback. The canonical reader remains responsible for authentication.
- `run_jobs(fn, jobs, workers=1..4, weights=..., gate=..., deadline=...)`: bounded spawn execution, caller plus up to three children, one numeric thread each. No nested pools, reader work in jobs or shared-memory segments. Use disjoint canonical part ownership for writes. Calculation results may be larger than receipts: startup and both transfer directions count in the benchmark. Parent must maintain its own watchdog; children check gate/deadline. Failure terminates and joins owned children.
- `run_checks([(name, fn, args, kwargs), ...], guard)`: measured serial admission, explicit boolean verdicts, duplicate-name refusal. It returns failed reports unchanged; caller records them and refuses publication when any required check fails. Whole-input checks must remain global when their population spans coin partitions.
- `canonical.write_part`: the versioned `lab3.write_v2.write_part` API, same arguments and lab_days format. Complete regular CLOCK grids are checked before using dense encoding; irregular, delayed, tied, null-clock or unsupported rows retain the frozen general implementation. ROWS, catalogue validation, locks, commit, provenance, dictionary limits and readback retain their canonical contracts. `lab3.write` is preserved for old frozen releases.

## How every producer adopts it

Keep its card, formula, source-reader binding, source fields, lookback, missing-data rule and independent admission checks. Declare family dependencies in that producer's adapter, not in this package. Prepare authenticated inputs once, share immutable preparation, schedule only independent work, run all required checks, then call the canonical writer. Keep outputs and final readback on the existing format. HL demonstrates all five families and individual metric/family selection via the existing `chains_v9.py launch` command. Historical non-HL frozen producers are not silently migrated; their next release can use these same interfaces and must run its affected checks.

No private output format, persistent trust cache, broker, speculative plugin framework or alternate public day launcher. The attempted text-array transport compaction was removed after the full-day benchmark failed to show a speed benefit; retained experimental evidence is in the report.

## Evidence and limits

`team/OUTSIDE/DATA/performance_20261024/REVIEW_PACKAGES.md` binds the final versions, work-package results, timings and remaining approval/coverage limits. Writer proof includes generic NUMBER, WORD, ROWS, dense/fallback and refusal cases plus LAB4's 25 original checks. Full-roster equality checks every canonical field, reason, text and source binding. The 52-name universe includes five names without valued price on the benchmark day; capacity is not source availability or an approved symbol map. Single-day latency and consecutive-day throughput are reported separately.

Cache budgets are not total RSS limits. Inputs, scratch, outputs and spawned processes also use memory. Honor the recorder gate and current shared CPU/RAM budget; the owner permits four total processes for these bounded trials. The converter is paused during capacity benchmarks and resumed afterward. No full-year producer run or automatic adoption is authorized by this package.
