"""test_r15b.py (TESTLAB 8 Dec 2026): R15b in scan_speed lets a json read pass when its function names a store's metadata or a tool's
report (index.json, REFILL_REPORT_<day>.json), and still flags json or csv read as data. Args: <keeper dir> <scratch>."""
import os, sys, tempfile
sys.path.insert(0, sys.argv[1]); import keeper as K
ok = []
def check(n, c): ok.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
h = tempfile.mkdtemp(dir=sys.argv[2]); os.makedirs(os.path.join(h, "src"))
open(os.path.join(h, "src", "t.py"), "w").write('''import json, os
import polars as pl


def read_index(folder):
    with open(os.path.join(folder, 'index.json'), 'rb') as f:
        return json.load(f)


def read_report(out, day):
    with open(os.path.join(out, 'REFILL_REPORT_%s.json' % day)) as f:
        return json.load(f)


def read_prices(p):
    with open(os.path.join(p, 'prices.json')) as f:
        return json.load(f)


def read_any(p):
    with open(p) as f:
        return json.load(f)


def read_table(p):
    return pl.read_csv(os.path.join(p, 'index.json'))
''')
m = [x for x in K.scan_speed(h) if "R15b" in x]
line = lambda n: any(x.startswith(f"src/t.py:{n}:") for x in m)
check("a part's index.json read as stored passes (old_day_part_swap l.62)", not line(7))
check("feed_refill's REFILL_REPORT_<day>.json passes (feed_fill_before_build l.139)", not line(12))
check("a json of prices is still flagged", line(17))
check("a json read whose name the function never says is still flagged", line(22))
check("a csv read is still flagged, even next to an index.json name", line(26))
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}"); sys.exit(0 if all(ok) else 1)
