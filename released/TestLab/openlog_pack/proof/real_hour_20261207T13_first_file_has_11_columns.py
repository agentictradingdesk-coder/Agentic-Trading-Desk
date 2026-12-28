"""Proof for the dispute on tests/test_openlog_pack.py::test_real_generic_hours_20261208T14_20261207T13.

The test packs the real hour 20261207T13 and then runs check_hour_packed, whose own recount reads, for each of the 13
guard columns, rec[0]["table"].schema.field(c): the schema of the hour's FIRST file by name. The keeper's run
(.keeper/real_run.log, the test's real_names listing) shows that first file is
-c_20261207T130444Z_88384_1796648684999926000_1.parquet ('-' sorts before every letter and digit). It holds 11 columns
(no run_id, no guard: an older guard wrote it), so schema.field("run_id") raises KeyError inside the test's helper for
any code. This reads that one file (no listing of the whole log, which takes minutes) and prints the KeyError.
"""
from pathlib import Path

import pyarrow.parquet as pq

REAL_LOG = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/"
                "MODEL1/tool_v4/OPENLOG_V9")  # the test's REAL_LOG
FIRST = "-c_20261207T130444Z_88384_1796648684999926000_1.parquet"  # real_names of 20261207T13, first by name
GUARD_COLS = ["utc", "program", "program_sha16", "pid", "file", "coin", "day", "allowed", "refused", "reason", "via",
              "run_id", "guard"]  # the test's GUARD_COLS


def main() -> None:
    schema = pq.read_schema(REAL_LOG / FIRST)
    print("first file of hour 20261207T13 by name: %s" % FIRST)
    print("%d columns: %s" % (len(schema.names), schema.names))
    print("guard columns it lacks: %s" % [c for c in GUARD_COLS if c not in schema.names])
    try:
        schema.field("run_id")
        print("run_id present: no dispute")
    except KeyError as e:
        print("schema.field('run_id') -> KeyError %s, so check_hour_packed fails in the test for any code" % e)


if __name__ == "__main__":
    main()
