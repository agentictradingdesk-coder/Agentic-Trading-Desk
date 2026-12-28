# Inputs and outputs

Run the public commands in [README.md](README.md). The settings file supplies the exclusive cutoff. All declared input clocks on every Parquet row group must pass the metadata check before any rows are loaded.

## Common requirements

Flat Parquet files, UTC Unix seconds, no missing, fractional or post-seal clock. The latest approved boundary is 2026-06-01 00:00 UTC, exclusive, including outcome and publication clocks. Each file needs min/max and null-count statistics on all specified clocks in every row group. Mixed sealed files are refused from metadata before materializing rows. Chances are finite numbers in [0,1], including endpoints. An empty or unsupported statistic stays unavailable. Case ownership belongs to the evaluator: pin one roster independently before accepting any predictions. The kit checks equality to that supplied roster, so a candidate may not choose its own cases file.

### Anchor forecast

One evaluator record per case_id. Required fields:

```
case_id coin month decision_ts anchor_t known_ts h cls first_hit visible
predictable warn_at history_end deadline_left fresh_left path_complete
```

One prediction per case_id with asof_ts and p. Require the same complete set of IDs. The clock and class conventions are the registered FAIR_SCORING_V1 schema: h is one registered horizon per invocation; cls=1 qualifies and the two other admitted classes count as non-offers. known_ts equals anchor_t + 60h seconds; decision lies in the anchor minute; publication precedes or equals decision; comparison history ends before the scoring month. The evaluator supplies retrospective metadata. Only ID, asof_ts and p come from the forecast file. See the [pinned implementation](fair_score_v0_3.py) for the case fields' optionality and [offer standard](OFFER_SCORING_STANDARD.md) for their uses.

A fresh recheck whose derived endpoint reaches or exceeds the seal has an EMPTY `fresh_left` in the decision ledger. The scorer keeps the admitted original label and discards any supplied fresh result for that window. An input clock at the seal still refuses the file.

### Repeated warning

| File | One row per | Required columns and meaning |
|---|---|---|
| cases | event | event_id, coin, event_t (minute-aligned UTC origin), event_asof_ts (facts and frozen bar available by origin), known_ts (complete label available at or after +60), need_bp (positive registered event-time cost requirement), anchor_p (60-minute offer chance), anchor_asof_ts (available at origin) |
| tape | event × minute 0…60 inclusive | event_id, minute, observed_ts (origin + 60 × minute), asof_ts (published at that close), mid (finite positive reference price) |
| pred | event × observable open minute | event_id, minute, decision_ts, asof_ts (forecast issued), feature_asof_ts (latest input), fit_end_ts (model training information cutoff), p1, p3, p5, p10 (conditional start chances over the next 1, 3, 5 and 10 minutes) |

Every table must cover the evaluator's event roster. Refuse duplicate keys and missing forecasts, including post-onset, pre-confirmation forecasts. Forecast minute 0 is obligatory. A full-bar hit at +j ends issuance after minute j−1. An event without a hit requires all 60 emissions, through +59. Features must be known by forecast issue and forecast issue by decision. Model training must end before the event cohort's scoring month begins. Do not give retrospective risk status to the forecaster. Chances must increase weakly with horizon and coincide for identical clipped deadlines.

## Reading output

* REPORT.md starts with the model question. SCORES.tsv reports overall, month, coin and month × coin. Each cohort keeps its own counts. The source hashes in COMPLETE.json bind a run to its exact stored inputs.
* DECISIONS.parquet preserves anchor decisions and diagnostic attribution. For repeated warnings, EVENTS.parquet records threshold, tie fraction, first alert and alternative first alert on a tie, credit, false-event and support information by policy. MINUTES.parquet retains the evaluator's retrospective risk set and all forecast/benchmark probabilities. This is judge-side material.
* PROBABILITY.tsv gives observed/expected outcomes, hazard and within-k scores and coverage. PAIRED_PROBABILITY.tsv restricts all policies to identical complete event histories. At an unsupported operating point or without enough prior history, read the counts before comparing averages. Fractional event counts are expectations under one shared tie decision per event.
* For a formal follower comparison, carry the frozen reference roster and bar source, overlap mapping, all seed forecasts and the null/uncertainty evidence in the selection study. A completed kit run establishes a measurement under its declared inputs.

For historical follower selection, give the evaluator the predeclared calendar and keep historical reference months available for estimation. The generic measurement report aggregates the supplied events, including warm-up months if supplied. The selection study must aggregate the score and probability ledgers over the predeclared scored months only and use the exact same cohort for every comparator.
