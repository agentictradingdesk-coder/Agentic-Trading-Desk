# Shared metric preparation

This package is the common preparation path used by the HL day and period builders. It does not define metric meaning, introduce a raw reader, skip validation or grant release approval.

## Public API

- `required_families(selected)` / `required_streams(selected)`: declare and expand dependencies before reading or computing. HLPOSM needs price and liquidation; HLPOSX needs price. HLFLOWX retains positions for its admission check. Single-family requests do not execute unrelated families.
- `ConvertedInputs(canonical_reader, max_bytes=2<<30).read(...)`: call the existing authenticated reader once for a binding/window, then reuse covered lookback on the next day. Binding includes path, day, stream, columns and coins. Changed manifest/part identities refuse reuse. `retain(days)` drops unneeded days; no persistent trust cache.
- `with PreparedInputs(max_bytes=1<<30)`: scope immutable Arrow-column and dictionary reuse. `column(table,name)` and `dictionary(table,name)` work without a scope too. Mutable planted dictionaries are never cached. An LRU budget bounds retained arrays; objects receive a conservative memory charge. Exit clears all references, including exceptions.
- `parallel.run_jobs(fn, jobs, workers=1|2|3|4, weights=..., gate=..., deadline=...)`: caller plus at most three spawned workers. Use independent coin calculation groups or jobs with disjoint canonical output parts. Calculation jobs return declared metric outputs; writer jobs return small receipts. Include both directions of data transfer in runtime and memory measurements. The parent authenticates and prepares inputs; raw tables are never reloaded in output workers. Worker startup, serialization and writes count toward elapsed time. The caller maintains its build watchdog; the child checks the same gate/deadline every250ms. Failure terminates/joins the owned child and prevents a completed-day receipt. Root FORMAT is initialized once by the parent before concurrent writes.

## Packages and resource contract

Use the analyst Python interpreter, installed NumPy and PyArrow versions pinned in the producer release; standard-library contextvars and collections implement lifecycle/bounds. No install, pandas conversion or new storage format is needed. One to four processes, each with one Arrow CPU/I/O thread and one BLAS thread under the recorder gate. One remains the default; use the existing launcher's `--workers 4` to opt into measured coin calculations and parallel writing. Inputs stay Arrow until a kernel needs NumPy. String dictionaries and NumPy columns are reused, not materialized inside coin/minute loops. PyArrow kernels and NumPy vectorized grouping/search are preferred; do not rewrite a correct existing aggregation without a measured reason.

These are cache budgets, not total RSS limits: source tables, calculation scratch and outputs also consume memory. Report peak process RSS independently.

The HL builder prepares its common snapshot/account/fill indexing once for HLPOSM, compatible HLPOSX inputs and HLPOSM admission. Different available-history bindings keep separate preparation. Admission arithmetic still runs separately. Sharing indexing does not turn admission into an independent source-preparation oracle; the separate LAB4 reference remains necessary. Previous-day source windows are clipped to their actual day so the period cache can reuse authenticated inputs. Receipts disclose reads/reuses/evictions, preparation/kernel timing and per-writer time/RSS. Parent RSS is not aggregate parallel RSS; sum of per-process high-water marks is only a conservative upper bound, not measured simultaneous peak.

Every metric output uses the existing `lab3.write.write_part` and `lab3.days` format and readback. The30s/60s targets are aspirations until measured with the full roster, all requested fields, admission, serialization, write and readback. Preserve source-availability and native-unit caveats; a missing coin's EMPTY output does not count as verified data coverage.

## Adding or changing a metric

Declare its source fields, history, family dependencies, card, clocks, missing-data rule and output. Extend the existing producer and shared preparation; do not give it a new source scan or batch launcher. Use the existing `chains_v9.py launch --only/--metric --from/--to` interface and canonical lab3 writer/readback. Family selection is computational; selection within a family still shares that family's kernel. Do not claim every unselected formula is skipped.

Run a small literal arithmetic/clock test, a real-source spot check, one wrong-answer check and only affected regressions. For performance changes compare the same roster/day/settings and all affected values, clocks, EMPTY and coverage. Include source-read and cache-hit counters; unit tests require one reader call for a reused window, isolation between bindings, refusal on source mutation and bounded cleanup. Full-day timing is a final capacity measurement, not the edit/test loop. Record validation failures as failures; do not remove checks to obtain a faster PASS.

The per-metric delivery TSV, cards, standard discovery and LAB4 computation/meaning/raw routes remain mandatory. Candidate timing is not independent approval or market usefulness.
