"""Proof: the released row_count V1_0's own read and count, with none of this tool's code, write to stderr here.

tests/test_row_count_print.py, test_known_one_command, asks stderr == b"" of a fresh process. The tool must call V1_0's
load_column and count_values, so no code of the tool can give that here. Exit 0 = shown, 1 = not shown.
"""
import subprocess
import sys

SRC = "${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src"
TABLE = "${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet"
LOAD = f"import sys; sys.path.insert(0, {SRC!r}); import row_count; from pathlib import Path\n"
READ = LOAD + f"t = row_count.load_column(Path({TABLE!r}), 'coin')\n"
STAGES = (("import V1_0", LOAD), ("V1_0 load_column", READ),
          ("V1_0 count_values", READ + "row_count.count_values(t, 'coin')\n"))

noisy = False
for name, code in STAGES:
    done = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, check=False)
    text = done.stderr.decode("utf-8", "replace")
    sys.stdout.write(f"{name}: exit {done.returncode}, {len(done.stderr)} bytes on stderr\n{text}\n")
    noisy = noisy or (done.returncode == 0 and bool(done.stderr))
if not noisy:
    sys.stdout.write("NOT SHOWN: V1_0 alone is silent here, so the test may be right\n")
    sys.exit(1)
sys.stdout.write("SHOWN: the test fails on the words V1_0's pyarrow writes by itself, whatever the tool does\n")
