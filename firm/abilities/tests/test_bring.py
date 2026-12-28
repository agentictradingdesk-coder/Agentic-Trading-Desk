"""Does bring-your-file read what other systems write, and does it stop where it could only guess?"""
import csv
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(TOP, "ready", "bring-your-file")
ORDERS = "what-orders-cost.orders"


def excel(path, rows):
    """the smallest Excel file there is, with a page in front that is no table. A day is a number, and style 1 says so"""
    def cell(v):
        return f'<c s="1"><v>{v[1]}</v></c>' if isinstance(v, tuple) else f"<c><v>{v}</v></c>" if isinstance(v, (int, float)) else f'<c t="inlineStr"><is><t>{v}</t></is></c>'
    sheet = lambda rows: "<worksheet><sheetData>" + "".join(f'<row r="{n}">{"".join(map(cell, r))}</row>' for n, r in enumerate(rows, 1)) + "</sheetData></worksheet>"     # noqa: E731
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", '<workbook xmlns:r="x"><sheets><sheet name="Cover" r:id="a"/><sheet name="Positions" r:id="b"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships><Relationship Id="a" Target="worksheets/1.xml"/><Relationship Id="b" Target="/xl/worksheets/2.xml"/></Relationships>')
        z.writestr("xl/styles.xml", '<styleSheet><numFmts><numFmt numFmtId="170" formatCode="dd/mm/yyyy"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="170"/></cellXfs></styleSheet>')
        z.writestr("xl/worksheets/1.xml", sheet([["Our fund"]]))
        z.writestr("xl/worksheets/2.xml", sheet(rows))


class Bring(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.TemporaryDirectory()
        self.addCleanup(self.top.cleanup)

    def put(self, name, text):
        with open(os.path.join(self.top.name, name), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return name

    def go(self, *words):
        r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "bring.py"), *words], cwd=self.top.name, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr).strip()

    def ready(self, file, need, *how):
        """the rows of ready.csv, or what it said"""
        code, said = self.go("write", file, need, self.put("map.csv", "column,theirs,how\n" + "\n".join(how)))
        if code:
            return said
        with open(os.path.join(self.top.name, "ready.csv"), encoding="utf-8") as fh:
            return list(csv.reader(fh))[1:]

    def test_an_excel_file(self):
        excel(os.path.join(self.top.name, "book.xlsx"), [["As of", ("day", 46384)], ["Ticker", "Value", "Weight", "Since"], ["OAK", 1200.5, 0.25, ("day", 46384)], ["ELM", 3601.5, 0.75, ("day", 46385.5)], ["Total", 4802, 1]])
        book = "count-the-bets.book"
        self.assertEqual(self.go("look", "book.xlsx", book)[0], 0)
        with open(os.path.join(self.top.name, "first_rows.csv"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().splitlines()[1:3], ["3,OAK,1200.5,0.25,2026-12-28", "4,ELM,3601.5,0.75,2026-12-29 12:00:00"])
        want = [["OAK", "25"], ["ELM", "75"]]
        self.assertEqual(self.ready("book.xlsx", book, "name,Ticker,as it is", 'share,Weight,"1,234.56, times 100"', "(leave out),Ticker,is Total"), want)
        self.assertEqual(self.ready("book.xlsx", book, "name,Ticker,as it is", 'share,Value,"1,234.56, percent of all"', "(leave out),Ticker,is total"), [["OAK", "25"], ["ELM", "75"]])
        self.assertIn("not about 100", self.ready("book.xlsx", book, "name,Ticker,as it is", 'share,Weight,"1,234.56"', "(leave out),Ticker,is Total"))

    def test_one_column_for_each_name(self):
        self.put("wide.csv", "Date,OAK,ELM\n2026-01-05,10,20\n2026-01-06,11,\n")
        how = ["date,Date,year month day", "name,(the titles),as it is", 'close,(the cells),"1,234.56"']
        self.assertIn("row 3, ELM, close: it is empty", self.ready("wide.csv", "count-the-bets.prices", *how))
        self.assertEqual(self.ready("wide.csv", "count-the-bets.prices", *how, "(leave out),(the cells),empty"), [["2026-01-05", "OAK", "10"], ["2026-01-05", "ELM", "20"], ["2026-01-06", "OAK", "11"]])

    def test_one_file_for_each_name(self):
        a, b, c = self.put("OAK.csv", "Date,Close\n28-Dec-26,10\n"), self.put("ELM.csv", "Close,Date\n20,28-Dec-26\n"), self.put("ASH.csv", "Date,Last\n28-Dec-26,10\n")
        self.assertEqual(self.go("join", "all.csv", a, b)[0], 0)
        self.assertEqual(self.ready("all.csv", "count-the-bets.prices", "date,Date,day month year", "name,file,as it is", 'close,Close,"1,234.56"'), [["2026-12-28", "ELM", "20"], ["2026-12-28", "OAK", "10"]])
        self.assertIn("is there already", self.go("join", a, b)[1] + self.go("join", "all.csv", a, b)[1])
        self.assertIn("other titles", self.go("join", "more.csv", a, c)[1])

    def test_where_it_stops_instead_of_guessing(self):
        good = {"nr": "nr,Id,as it is", "date": "date,Day,day month year", "name": "name,Share,as it is", "side": 'side,Way,"B = buy, S = sell"', "wanted": 'wanted,Qty,"1,234.56"', "got": 'got,Done,"1,234.56"',
                "decided": 'decided,Mid,"1,234.56"', "paid": 'paid,Px,"1,234.56"', "fee": 'fee,Fee / Done / Px,"1,234.56, times 100"'}
        rows = ["Id,Day,Share,Way,Qty,Done,Mid,Px,Fee"] + [f"{k},{d:02d}/{m:02d}/2026,OAK,{'BS'[k % 2]},{100 * k},{100 * k},10.5,10.50{k},1.05" for k, (d, m) in enumerate([(5, 1), (6, 1), (2, 2), (3, 2), (9, 3), (11, 3), (1, 4), (12, 4)], 1)]

        def said(change=None, line=None, **how):
            self.put("export.csv", "\n".join([*rows, *([line] if line else [])]).replace(*(change or ("", ""))) + "\n")
            return self.ready("export.csv", ORDERS, *(v for v in {**good, **how}.values() if v))
        self.assertEqual(said()[2], ["3", "2026-02-02", "OAK", "sell", "300", "300", "10.5", "10.503", f"{1.05 / 300 / 10.503 * 100:.10f}".rstrip("0")])
        for says, change, line, how in (
                ("days jump back and forth", None, None, {"date": "date,Day,month day year"}),
                ("has not come yet", ("12/04/2026", "12/04/2126"), None, {}),
                ("'X': what does it mean", (",B,", ",X,"), None, {}),
                ("everything would be a buy", None, None, {"side": 'side,Qty,"1,234.56, minus is sell"'}),
                ("has a minus", (",100,100", ",-100,-100"), None, {}),
                ("is no number", (",10.5,", ",n/a,"), None, {}),
                ("is no price", (",10.5,", ",0,"), None, {}),
                ("decided is missing: the price when you wanted it", None, None, {"decided": "decided,,not there"}),
                ("1 stands there 2 times", None, rows[1], {}),
                ("it is empty", None, "Total,,,,3600,3600,,,8.4", {}),
                ("how are the days written?", None, None, {"date": "date,Day,as it is"}),
                ("how are the numbers written?", None, None, {"got": "got,Done,as it is"}),
                ("I do not know how = 'percent'", None, None, {"fee": "fee,Fee,percent"}),
                ("is not needed", None, None, {"more": "colour,Id,as it is"})):
            self.assertIn(says, said(change, line, **how), says)

    def test_what_nobody_can_know_is_shown_to_the_person(self):
        self.put("few.csv", "Day,Share,Price\n05/01/2026,OAK,1.200\n06/01/2026,OAK,1.250\n")
        self.ready("few.csv", "count-the-bets.prices", "date,Day,day month year", "name,Share,as it is", 'close,Price,"1,234.56"')
        with open(os.path.join(self.top.name, "facts.csv"), encoding="utf-8") as fh:
            facts = fh.read()
        self.assertIn('date: can be read two ways,"05/01/2026 is taken as 2026-01-05, and could be 2026-05-01"', facts)
        self.assertIn('close: can be read two ways,"1.200 is taken as 1.2, and could be 1200"', facts)

    def test_an_ability_says_what_is_missing_and_who_helps(self):
        self.put("theirs.csv", "Datum,Titel,Kurs\n05.01.2026,OAK,10\n")
        for f, t in (("book.csv", "name,share\nOAK,100\n"), ("about.csv", "name,text\nOAK,It makes tables.\n")):
            self.put(f, t)
        r = subprocess.run([sys.executable, "-B", os.path.join(TOP, "ability.py"), "start", "count-the-bets", "book=book.csv", "about=about.csv", "prices=theirs.csv"], cwd=self.top.name, capture_output=True, text=True)
        said = r.stdout + r.stderr
        self.assertIn("theirs.csv has no column date, name, close (the price at the end of the day). It has: Datum, Titel, Kurs", said)
        self.assertIn("start bring-your-file file=theirs.csv need=count-the-bets.prices", said)


if __name__ == "__main__":
    unittest.main()
