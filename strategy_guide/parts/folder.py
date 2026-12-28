"""The strategy folder: the pages of the person, the prices, what the programs found, and every try.

    PERSON.toml, RULE.toml        written by the person and the agent
    open/prices.csv               the part of the prices that may be studied (prices.fast: the same, for the programs)
    closed_until_the_final_test/  the part nobody looks at before the rule is ready
    evidence/*.json               what a program found, with the fingerprint of the rule and the prices it was made with
    TRIES.tsv                     every rule whose result was looked at
    DATA.md, MAP.md, MAP.html     written by the programs from the files above
"""
import csv
import datetime as dt
import gzip
import hashlib
import json
import os
import shutil

from . import pages, prices as px
from .trades import Rule

CLOSED = "closed_until_the_final_test"
FORMS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "forms")
SEARCH = ("trade.direction", "event.if", "when.if", "which.if", "enter.at", "leave.after_steps", "leave.stop_percent", "leave.target_percent")
WHOLE = SEARCH + ("cost.percent_per_side", "cost.borrow_percent_a_year")
MONEY = WHOLE + ("size.percent_of_money_per_trade", "size.at_once", "person.money", "person.loss_percent", "person.worth_it_percent")
NEEDS = {"event": ("event.if", "leave.after_steps"), "after": SEARCH, "why": WHOLE + ("why.then_also_if",), "when": WHOLE, "which": WHOLE,
         "try": WHOLE, "luck": WHOLE, "doubts": WHOLE, "size": MONEY, "stop": MONEY, "final": WHOLE, "data": (), "can": ("person.hold_steps",)}
TRY_LINE = ["number", "when", "rule_id", "counts_as", "rule", "leaves", "trades", "separate_times", "average_percent", "why_this_try"]


class Refused(Exception):
    """The program will not do this; the message says why and what to do."""


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def short_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


class Folder:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        if not os.path.isfile(self.at("RULE.toml")):
            raise Refused(f"{path} is not a strategy folder yet. Make one: python3 guide.py start {path}")
        self._prices = self._person = self._rule = None

    def at(self, *names):
        return os.path.join(self.path, *names)

    @staticmethod
    def start(path):
        if os.path.exists(os.path.join(path, "RULE.toml")):
            raise Refused(f"{path} is a strategy folder already.")
        os.makedirs(os.path.join(path, "evidence"), exist_ok=True)
        for form in ("PERSON.toml", "RULE.toml"):
            shutil.copyfile(os.path.join(FORMS, form), os.path.join(path, form))
        return Folder(path)

    # ---------------------------------------------------------------- the pages
    @property
    def person(self):
        self._person = self._person or pages.against_form(self.at("PERSON.toml"), os.path.join(FORMS, "PERSON.toml"))["person"]
        return self._person

    @property
    def page(self):
        self._rule = self._rule or pages.against_form(self.at("RULE.toml"), os.path.join(FORMS, "RULE.toml"))
        return self._rule

    def rule(self):
        if not self.page["event"]["if"].strip():
            raise Refused("RULE.toml has no event yet: write the condition under [event] if. The words it may use: python3 guide.py words")
        try:
            return Rule(self.page)
        except ValueError as e:
            raise Refused(f"RULE.toml {e}")

    def value(self, name):
        part, key = name.split(".")
        v = (self.person if part == "person" else self.page.get(part, {})).get(key, "")
        return " ".join(v.split()) if isinstance(v, str) else float(v)

    def rule_id(self, names=WHOLE):
        return short_hash("|".join(f"{n}={self.value(n)}" for n in names))

    # ---------------------------------------------------------------- the prices
    def prices(self):
        """The open part. It must be the file the program wrote."""
        if self._prices is None:
            made = self.evidence("data")
            if not made:
                raise Refused("There are no prices yet: python3 guide.py data <folder> <price file>")
            path, fast, right = self.at("open", made["result"]["open_file"]), self.at("open", "prices.fast"), made["result"]["open_hash"]
            if file_hash(path) != right:
                raise Refused(f"{path} was changed after it was read in. Read the original in again: python3 guide.py data")
            self._prices = px.read_fast(fast, right)
            if self._prices is None:
                self._prices = px.read(path)
                px.keep_fast(self._prices, fast, right)
        return self._prices

    def put_prices(self, whole, first_closed, source, result):
        """Writes the open part and locks the rest away."""
        for d in ("open", CLOSED):
            os.makedirs(self.at(d), exist_ok=True)
            for f in os.listdir(self.at(d)):
                os.remove(self.at(d, f))
        big = whole.count() > 400_000
        result["open_file"] = "prices.csv.gz" if big else "prices.csv"
        px.write(whole, self.at("open", result["open_file"]), last=first_closed - 1)
        px.write(whole, self.at(CLOSED, "prices.csv.gz"), first=first_closed)
        with open(self.at(CLOSED, "READ_ME_FIRST.txt"), "w") as fh:
            fh.write("Nobody reads this folder, no person and no agent, until the rule is ready.\n"
                     "The one program that opens it is: python3 guide.py final\nA rule that was changed after a look in here proves nothing.\n")
        with open(self.at(CLOSED, "source.txt"), "w") as fh:
            fh.write(os.path.abspath(source) + "\n")
        result["open_hash"], result["closed_hash"] = file_hash(self.at("open", result["open_file"])), file_hash(self.at(CLOSED, "prices.csv.gz"))

    def all_prices(self):
        """Open and closed part together. Only the final test calls this."""
        made = self.evidence("data")["result"]
        closed = self.at(CLOSED, "prices.csv.gz")
        if file_hash(closed) != made["closed_hash"]:
            raise Refused("The closed part was changed after it was locked. It proves nothing any more: take newer prices.")
        joined = self.at(CLOSED, "joined.csv.gz")
        with gzip.open(joined, "wt", newline="") as out:
            opener = gzip.open if made["open_file"].endswith(".gz") else open
            with opener(self.at("open", made["open_file"]), "rt", newline="") as fh:
                shutil.copyfileobj(fh, out)
            with gzip.open(closed, "rt", newline="") as fh:
                next(fh)
                shutil.copyfileobj(fh, out)
        try:
            return px.read(joined)
        finally:
            os.remove(joined)

    # ---------------------------------------------------------------- what the programs found
    def evidence(self, check):
        try:
            with open(self.at("evidence", check + ".json"), encoding="utf-8") as fh:
                return json.load(fh)
        except FileNotFoundError:
            return None

    def save(self, check, result, says, marks):
        """marks: {question number: [mark, one sentence]}"""
        data = result.get("open_hash") if check == "data" else (self.evidence("data") or {"result": {}})["result"].get("open_hash")
        page = {"check": check, "made": now(), "rule": self.rule_id(NEEDS[check]), "prices": data, "tries": sum(int(t["counts_as"]) for t in self.tries()), "marks": marks, "says": says, "result": result}
        with open(self.at("evidence", check + ".json"), "w", encoding="utf-8") as fh:
            json.dump(clean(page), fh, indent=1, ensure_ascii=False)
            fh.write("\n")

    def fresh(self, check):
        """What the check found, if it was made with the rule and the prices of now."""
        e = self.evidence(check)
        data = (self.evidence("data") or {"result": {}})["result"].get("open_hash")
        return e if e and e["rule"] == self.rule_id(NEEDS[check]) and (check == "final" or e["prices"] == data) else None

    # ---------------------------------------------------------------- every try
    def tries(self):
        try:
            with open(self.at("TRIES.tsv"), encoding="utf-8", newline="") as fh:
                return list(csv.DictReader(fh, delimiter="\t"))
        except FileNotFoundError:
            return []

    def count_of_tries(self):
        """Every try, counted as what it is worth. Lines that were taken out of TRIES.tsv still count: the evidence remembers."""
        before = [(self.evidence(c) or {}).get("tries", 0) for c in NEEDS]
        return max(1, sum(int(t["counts_as"]) for t in self.tries()), *before)

    def note_try(self, trades, separate, average):
        """One line for every rule whose result was looked at. A rule that is in the list already gets no second line."""
        opened, tries, this = self.evidence("final"), self.tries(), self.rule_id(SEARCH)
        if any(t["rule_id"] == this for t in tries):
            return
        if opened:
            raise Refused(f"The closed part was opened on {opened['made']}. A new rule needs prices nobody has seen: "
                          "start a new folder with newer prices.")
        counts, chosen = 1, {}
        for part in ("when", "which"):
            text, table = self.value(part + ".if"), self.evidence(part)
            chosen[part] = text
            if text and table and all(text not in t["rule"] for t in tries):
                counts = max(counts, table["result"]["groups"])
        whole = " and ".join(f"({x})" for x in (self.value("event.if"), chosen["when"], chosen["which"]) if x)
        line = [len(tries) + 1, now(), this, counts, f"{self.value('trade.direction')} at {self.value('enter.at')}: {whole}",
                f"after {self.value('leave.after_steps'):g}, stop {self.value('leave.stop_percent'):g}, target {self.value('leave.target_percent'):g}",
                trades, separate, f"{average:.3f}", self.value("event.why_this_try")]
        new = not os.path.exists(self.at("TRIES.tsv"))
        with open(self.at("TRIES.tsv"), "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            if new:
                w.writerow(TRY_LINE)
            w.writerow(line)


def file_hash(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for part in iter(lambda: fh.read(1 << 20), b""):
                h.update(part)
    except FileNotFoundError:
        raise Refused(f"{path} is missing. Read the prices in again: python3 guide.py data")
    return h.hexdigest()


def clean(x):
    """Numbers short enough to read, and no "not a number" in a JSON file."""
    if isinstance(x, float):
        return None if x != x or x in (float("inf"), float("-inf")) else round(x, 6)
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x
