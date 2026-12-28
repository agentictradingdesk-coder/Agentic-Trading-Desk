# scripts (EDGE2; copied into Metric_Production / price V1.1; no README at the source, this one written by LAYERS)

relief_run_v1.py: runs a Python script in this process (runpy) with a thread asking macOS malloc to give freed pages back every 0.25 s
and an RSS watchdog that ends the process at once (exit 3) above --lim GiB. Off macOS: NO RELIEF, the watchdog only. Exact copy.
