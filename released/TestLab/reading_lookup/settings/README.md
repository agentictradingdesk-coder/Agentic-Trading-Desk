# The settings of reading_lookup

`settings.parquet` is not in the public copy, because it holds the lab's own folders. It has one row with three columns, all text:

| column | what stands in it | in the lab |
|---|---|---|
| `register` | the list of all readings, one line each | `${HOME_DIR}/volat_release/Metric_Register/register/current/METRICS_V2.tsv` |
| `reader` | the program that opens a stored day | `${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CANDIDATES_ONEFMT_20261210/onefmt_open.py` |
| `census_coin` | the coin that the census reads | `HYPE` |
