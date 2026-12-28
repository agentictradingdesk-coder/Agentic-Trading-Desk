# REQUIREMENTS: pct (Metric_Production; its version is the name of the one RELEASE_PCT_V<x>_<y>.json beside it)

- python3 3.11 with numpy, polars and pyarrow (the analyst venv on the Mac mini: numpy 2.2.6, polars 2.0.0, pyarrow 25.0.1).
- bash, xargs (-P), shasum or sha256sum, ps (the RSS guard), BSD or GNU date.
- Memory: PAR x MEM_MB at most (the nightly: 6 x 16,000 MB guard; the job admits 24,000 MB).
