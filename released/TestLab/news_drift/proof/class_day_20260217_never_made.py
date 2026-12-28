"""Proof: the real tests' day 20260217 is not in the class store and the store's history run will not make it.

tests/test_real_news_drift.py runs the tool on --days 20260217 against
NEWS_CLASS_HISTORY/sealed. The history run that fills that store has ended
(run.log ends 'ALL DONE'), and its receipt for 20260214-20260217 says every
one of those days was STOPPED_QUIET_WINDOW with 0 rows. So day=20260217 does
not exist, and any correct tool must refuse (exit 3) rather than invent the
day's classes: no code can make the real tests pass on that day.
"""
import json
import os
import sys

HIST = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY"
DAY = "20260217"


def main() -> int:
    sealed = os.path.join(HIST, "sealed")
    days = sorted(os.listdir(sealed))
    print(f"sealed holds {len(days)} day folders, last {days[-3:]}")
    print(f"day={DAY} listed: {('day=' + DAY) in days}")
    with open(os.path.join(HIST, "run.log"), encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    print(f"run.log last line: {lines[-1]}")
    rec = os.path.join(HIST, "receipts", "HISTORY_RUN_20260214_20260217_class_r805d1aa7_cdc523713.json")
    with open(rec, encoding="utf-8") as fh:
        receipt = json.load(fh)
    for day, status, rows, _secs in receipt["per_day"]:
        print(f"receipt: {day} {status} rows {rows}")
    missing = ("day=" + DAY) not in days
    done = lines[-1].startswith("ALL DONE")
    stopped = any(str(d) == DAY and s != "MADE" for d, s, _r, _t in receipt["per_day"])
    if missing and done and stopped:
        print(f"PROVEN: the class store will not hold {DAY}, so test_real_* on {DAY} cannot pass for any correct code;"
              " the real tests need a day the store holds (one of the sealed days above).")
        return 0
    print("NOT PROVEN: the store state has changed")
    return 1


if __name__ == "__main__":
    sys.exit(main())
