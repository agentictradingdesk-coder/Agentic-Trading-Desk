"""One hour of a made-up exchange, and the same hour with each of its four faults.

usage: LAB_PYTHON=<a Python with pyarrow, pandas and numpy> python3 examples/data_hour/test_data_hour.py [DataHour.<one test>]
why: book chapters 27 to 33
Plays the hour five times, three side by side (two to three minutes), and looks at what each step left behind. One test alone plays only
the hours that it looks at.
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASED = os.path.join(os.path.dirname(os.path.dirname(HERE)), "released")
HOMES = ("Live/feed", "Live/feed_refill", "Daily_Build/feed_day", "Metric_Production/price")
COINS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
WHOLE, FAULTS = "whole", ("outage", "silent_coin", "not_published", "bad_checksum")


def read(*path):
    with open(os.path.join(*path), encoding="utf-8") as fh:
        return fh.read()


def finger_prints():
    out = {}
    for home in HOMES:
        for d, _, files in os.walk(os.path.join(RELEASED, home)):
            for name in files:
                path = os.path.join(d, name)
                if os.path.isfile(path) and "__pycache__" not in path:
                    with open(path, "rb") as fh:
                        out[os.path.relpath(path, RELEASED)] = hashlib.sha256(fh.read()).hexdigest()
    return out


class DataHour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="data_hour_")
        cls.before = finger_prints()
        cls.pool, cls.hours = ThreadPoolExecutor(max_workers=3), {}
        if len(sys.argv) == 1:                              # the whole test: all five at once
            for name in (WHOLE, *FAULTS):
                cls.start(name)

    @classmethod
    def start(cls, name):
        def play():
            fault = [] if name == WHOLE else ["--fault", name]
            r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "example.py"), os.path.join(cls.tmp, name), *fault],
                               capture_output=True, text=True, timeout=900)
            if r.returncode:
                raise AssertionError(f"{name}: {(r.stdout + r.stderr)[-3000:]}")
            return r.stdout
        if name not in cls.hours:
            cls.hours[name] = cls.pool.submit(play)
        return cls.hours[name]

    def said(self, name):
        """What the example printed for this hour; it is played now if it was not yet."""
        return self.start(name).result()

    @classmethod
    def tearDownClass(cls):
        cls.pool.shutdown()
        for d, _, _ in os.walk(cls.tmp):                    # the market locks its sealed files
            os.chmod(d, 0o755)
        shutil.rmtree(cls.tmp)

    def marks(self, name):
        self.said(name)
        return read(self.tmp, name, "1_record", "recorder_root", "marks", "marks_2026-01-01.tsv")

    def refill(self, name):
        self.said(name)
        rep = json.loads(read(self.tmp, name, "2_refill", "refill", "REFILL_REPORT_20260101.json"))
        return rep["rows"], rep["ids"], rep["open_ids"], rep["unfillable_ids"]

    def test_the_recording_says_what_the_market_did(self):
        for name in (WHOLE, *FAULTS):
            silent = "DIFFERENT" if name == "silent_coin" else "the same"        # its last ten minutes never arrived
            self.assertIn(f"BTCUSDT the same; ETHUSDT the same; SOLUSDT {silent}", self.said(name), name)

    def test_a_hole_stays_a_hole_in_the_price(self):
        """The refill brings back single trades. The price is made from the exchange's bundled ones, and nobody brings those back."""
        for name, rows in ((WHOLE, 357), ("outage", 321), ("silent_coin", 337), ("not_published", 357), ("bad_checksum", 357)):
            self.assertIn(f"PRICE rows {rows} ", self.said(name), name)

    def test_the_hour_is_sealed_and_every_kind_is_there(self):
        self.said(WHOLE)
        day = os.path.join(self.tmp, WHOLE, "1_record", "recorder_root", "sealed", "day=20260101")
        self.assertTrue(os.path.exists(os.path.join(day, "SEALED_2026010100.ok")))
        for kind in ("aggTrade", "trade", "bookTicker", "depth", "depthSnapshot", "markPrice", "kline1m", "openInterest", "hl_ctx", "hl_trade", "hl_book"):
            self.assertIn(kind, os.listdir(day))

    def test_a_hole_is_marked_and_filled_when_somebody_can_be_asked(self):
        marks = self.marks(WHOLE)
        self.assertIn("GAP\taggTrade\tBTCUSDT\t10081\t10083", marks)
        self.assertIn("FILLED\taggTrade\tBTCUSDT\t10081\t10083", marks)      # the recorder filled it itself
        self.assertIn("GAP\ttrade\tETHUSDT\t100091\t100092", marks)          # nobody to ask at once: left to the refill
        self.assertNotIn("FILLED\ttrade", marks)
        self.assertEqual(self.refill(WHOLE), (2, 2, 0, 0))

    def test_day_files_and_the_price_of_every_three_seconds(self):
        self.said(WHOLE)
        files = os.path.join(self.tmp, WHOLE, "3_day_files")
        self.assertTrue(os.path.exists(os.path.join(files, "PART_UNION_20260101_H01.tsv")))
        self.assertEqual(len(glob.glob(os.path.join(files, "binance-futures", "*_2026-01-01.csv.gz"))), 18)
        self.assertEqual(len(glob.glob(os.path.join(files, "hyperliquid", "*_2026-01-01.csv.gz"))), 3)
        self.assertTrue(os.path.isdir(os.path.join(self.tmp, WHOLE, "4_price", "day=20260101", "PRICE")))

    def test_what_can_be_built_and_why_not_the_rest(self):
        self.said(WHOLE)
        self.assertEqual(read(self.tmp, WHOLE, "5_CAN_BUILD.tsv"), read(HERE, "example", "5_CAN_BUILD.tsv"))
        rows = {x.split("\t")[0]: x.split("\t")[2:] for x in read(self.tmp, WHOLE, "5_CAN_BUILD.tsv").splitlines()[1:]}
        self.assertEqual(rows["PRICE"][0], "CAN BUILD")
        self.assertIn("needs 14 days before it; 0 there", rows["USUAL_VOLUME"][1])
        self.assertIn("needs USUAL_VOLUME first", rows["LOUD_OR_QUIET"][1])
        self.assertIn("nobody records", rows["NEWS"][1])
        self.assertEqual(rows["OLD_SCRIPT"][0], "UNKNOWN")

    def test_drill_nothing_arrives_for_six_minutes(self):
        marks = self.marks("outage")
        for coin in COINS:
            for kind in ("trade", "aggTrade", "kline1m"):
                self.assertIn(f"GAP\t{kind}\t{coin}", marks)
            self.assertIn(f"RESYNC\tdepth\t{coin}", marks)
        self.assertEqual(self.refill("outage"), (38, 38, 0, 0))

    def test_drill_one_coin_goes_silent(self):
        marks = self.marks("silent_coin")
        self.assertIn("RESYNC\tdepth\tSOLUSDT", marks)
        self.assertIn("GAP\ttrade\tSOLUSDT", marks)
        for coin in ("BTCUSDT", "ETHUSDT"):
            self.assertNotIn(f"RESYNC\tdepth\t{coin}", marks)
        self.assertEqual(self.refill("silent_coin"), (22, 22, 0, 0))

    def test_drill_the_daily_file_is_not_there_yet(self):
        self.assertEqual(self.refill("not_published"), (0, 2, 2, 0))

    def test_drill_a_file_with_a_wrong_check_sum_is_refused(self):
        self.assertIn("checksum mismatch", self.said("bad_checksum"))
        self.assertIn("this program stopped, as it should", self.said("bad_checksum"))
        self.assertFalse(glob.glob(os.path.join(self.tmp, "bad_checksum", "2_refill", "refill", "REFILL_REPORT_*.json")))

    def test_the_answer_stands_outside_the_folder(self):
        for name in FAULTS:
            self.said(name)
            self.assertEqual(json.loads(read(self.tmp, name + ".answer.json"))["fault"], name)
            self.assertFalse([f for _, _, files in os.walk(os.path.join(self.tmp, name)) for f in files if f.endswith("answer.json")])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, WHOLE + ".answer.json")))

    def test_the_released_programs_are_untouched(self):
        self.said(WHOLE)
        now = finger_prints()
        self.assertEqual([p for p in sorted(set(now) | set(self.before)) if now.get(p) != self.before.get(p)], [])


if __name__ == "__main__":
    unittest.main()
