# REQUIREMENTS: x1_chains (Metric_Production V1.0)

- PYTHON: python3 3.11 with numpy and pyarrow (the analyst venv); PYTHON_MAIN: a python3 for chains_v10 (standard library only).
- macOS for the readers' .dylib (snapfast_v1, snaprules_v1: copied exactly; the .c sources beside them).
- bash, shasum or sha256sum, cp, awk, date (BSD: `date -j -v`), /usr/bin/time; the job runner for `file`.
- Memory: an a part of COMBO3 peaks near 14 GB (chains_v10 A_MEM); `run` holds PAR parts at once.
