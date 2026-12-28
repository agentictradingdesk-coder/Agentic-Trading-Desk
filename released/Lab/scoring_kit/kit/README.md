# Scoring kit 0.3

The anchor card answers “Should I skip this minute?” It evaluates a forecast of a qualifying offer in either direction. The onset card evaluates the first warning before a qualifying move starts. A card produces measurements. The existing model process owns decisions about keeping an offer model. Onset selection and power at the real event count are open.

## Run

Use Python 3.11. The release verification used 3.11.3. Install the exact distributions in requirements.txt in the intended interpreter. Use a copy of SETTINGS_EXAMPLE.env, with paths relative to that settings file or absolute. PYTHON is the executable used to launch the command. SEAL_UTC is an exclusive UTC boundary and can be narrowed within the approved period. REPLAY_ROOT is the directory containing the published H05, H15, H30, H45, H60 and FINAL folders. It is needed only for replay. RECORDER_STATE points to the local recorder state on a shared recorder machine. The first line must read RUN. An empty value is for an isolated or expressly authorized verification environment.

From the kit directory, examples with new output directories are

```sh
python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env check
python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env selftest --out ../runs/plants
python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env run --card anchor --cases fixtures/cases.parquet --pred fixtures/p.parquet --out ../runs/anchor
python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env run --card onset --cases ../runs/plants/events.parquet --pred ../runs/plants/perfect.parquet --tape ../runs/plants/tape.parquet --out ../runs/onset
python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env read --out ../runs/onset
```

For release verification, set REPLAY_ROOT first. Use the same settings file for selftest and replay. Then run `replay --plants ../runs/plants/PLANTED_RECEIPT.json --out ../runs/replay` with the same interpreter, script and settings options. The reference scores are pinned in replay_roster.json. The nine comparisons test every column, row and missing value. units is an alias for selftest. A successful check prints OK. A successful run prints its identity. Input or contract failures print REFUSED with a code to stderr and exit 2. Unexpected internal failures exit 3. Use a fresh destination after a failed write.

## Read the result

Start with REPORT.md. Anchor SCORES.tsv gives separate monthly-budget and prior-month-cut rows. Compare the counted share of qualifying offers skipped, fair loss, its two terms, calibration and available cases. Lower loss is better. A qualifying offer may arrive on either side. The score defines no trade.

For onset, cap_5pct shows each method at up to 5 false alerts per 100 negative events. The achieved rate can be lower, including zero. matched_5pct reports each method at exactly 5% in months where it can reach that rate. paired_5pct gives the three methods on the same eligible months. If a candidate abstains throughout, both benchmarks retain their individual 5% measurements, and the common comparison has zero supported events. A perfect predictor can have useful lead and zero false alerts under the cap. The literal one-third rule and the thresholds fixed on earlier months have separate rows. Zero denominators stay missing. Read event counts and achieved burden before interpreting averages.

[Input contract](INPUT_CONTRACT.md) · [Data dictionary](DATA_DICTIONARY.tsv) · [Offer score](OFFER_SCORING_STANDARD.md) · [Onset score](ONSET_SCORING_STANDARD.md) · [Design skill](design-the-scoring-first/SKILL.md)
