"""Proof: test_real_every_built_reading_is_read asks for readings that the store does not hold.

Reads the register and the PCT index of the three census days. Exit 0 when the claim is true: on every day the same
register rows marked BUILT name a column of PCT24 or PCTX that the table does not have. Exit 1 when it is false.
"""
import json
import pathlib
import sys

REGISTER = pathlib.Path("${HOME_DIR}/volat_release/Metric_Register/register/current/METRICS_V2.tsv")
STORE = pathlib.Path("${HOME_DIR}/volat_store/lab_days")
DAYS = ("20251010", "20260315", "20260531")


def built_percent_codes():
    lines = [x for x in REGISTER.read_text(encoding="utf-8").split("\n") if x and not x.startswith("#")]
    head = lines[0].split("\t")
    rows = [dict(zip(head, x.split("\t"), strict=True)) for x in lines[1:]]
    return [r for r in rows if r["build"] == "BUILT" and r["code"].startswith("PCT") and "." in r["code"]]


def absent(rows, day):
    tables = json.loads((STORE / f"day={day}" / "PCT" / "index.json").read_text(encoding="utf-8"))["tables"]
    for name, table in sorted(tables.items()):
        print(f"{day} {name} columns: {' '.join(table['columns'])}")
    return [r["code"] for r in rows
            if r["code"].split(".", 1)[1] not in tables.get(r["code"].split(".", 1)[0], {"columns": []})["columns"]]


def main():
    rows = built_percent_codes()
    per_day = {day: absent(rows, day) for day in DAYS}
    for day, codes in per_day.items():
        print(f"{day}: {len(rows)} BUILT percent readings in the register, not a stored column: {' '.join(codes) or 'none'}")
    lists = list(per_day.values())
    true = bool(lists[0]) and all(x == lists[0] for x in lists)
    print("The test wants every BUILT reading read; no code can read a column the store does not hold." if true
          else "Claim false: the store holds every BUILT percent column.")
    return 0 if true else 1


if __name__ == "__main__":
    sys.exit(main())
