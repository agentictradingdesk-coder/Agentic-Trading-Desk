"""One ability for a whole pile: three hundred reports in one night, on one computer.

  python3 ability.py many read-a-report report="reports/*.txt" wanted=wanted.csv year=2026 --ask claude

The star stands for every file there. Each of them becomes a piece of work of its own, and the keeper leads it through the steps as always. Where an agent
is needed, it starts your AI in a folder that has only the files which this step may see. What the AI leaves there comes back, and the keeper looks at it.
If something breaks, or a limit is reached, type the same line again: what is done stays done.

  --ask claude             Claude Code. It may read and write in that folder, and nothing else: no terminal, no internet
  --ask "my-ai --x"        any other program that reads a question, and writes files into the folder it is started in
  --prints                 ... or one that only prints its answer. The files are then part of the question
  --second "other-ai"      another AI for the second pair of eyes
  --at-once 4              so many at the same time
  --until 07:00            asks nobody any more after this time
  --most 900               asks your AI at most so many times
  --as reports-2026        the name of the pile, for its folder in ./runs. Without it: the name of the folder with the files

Every row its own files and words? Give a table instead: python3 ability.py many read-a-report list.csv --ask claude
It has the columns work, report, wanted, year.
"""
import csv
import datetime
import glob
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .settings import NotRight
from .work import LOG, Refused, Work

GIVE_UP, WAIT = 3, (2, 20)                                                   # so many times without an answer, and the seconds in between
KNOWN = {"claude": 'claude -p --tools "Read,Write,Edit" --strict-mcp-config --permission-mode acceptEdits'}
BEAT = 5                                                                     # seconds. A pile that did not say "I am alive" for a minute is not being worked on


def pile(ability, words):
    """(the name of the pile, [(name of the work, what it is given)])"""
    if len(words) == 1 and "=" not in words[0]:
        path = words[0]
        try:
            with open(path, encoding="utf-8-sig", newline="") as fh:
                rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
        except OSError:
            raise Refused(f"There is no file {path}. See: python3 ability.py help many") from None
        here, first = os.path.dirname(os.path.abspath(path)), next(iter(ability.given))
        jobs = [(clean(r.pop("work", "")) or name_of(r.get(first, "")), {k: os.path.join(here, os.path.expanduser(v)) if k in ability.given and v else v for k, v in r.items()}) for r in rows]
        called = name_of(path)
    else:
        given = dict(w.split("=", 1) if "=" in w else (w, "") for w in words)
        stars = [k for k in given if k in ability.given and glob.has_magic(given[k])]
        if len(stars) != 1:
            raise Refused(f"One of {', '.join(ability.given)} needs a star that stands for many files, like {next(iter(ability.given))}=\"files/*.txt\". See: python3 ability.py help many")
        files = sorted(f for f in glob.glob(os.path.expanduser(given[stars[0]])) if os.path.isfile(f))
        jobs = [(name_of(f), {**given, stars[0]: f}) for f in files]
        called = os.path.basename(os.path.dirname(os.path.abspath(os.path.expanduser(given[stars[0]])))) or ability.name
    if not jobs:
        raise Refused(f"There is nothing in {words[0]}.")
    seen = set()
    for name, _ in jobs:
        if not name or name in seen:
            raise Refused(f"Two of them are called {name}. Give each one a name of its own: in a table, in a column called work" if name else "One of them has no name.")
        seen.add(name)
    return called, jobs


def clean(name):
    """a name that can be the name of a folder"""
    return re.sub(r"[^\w.-]+", "_", name).strip("._")


def name_of(path):
    return clean(os.path.splitext(os.path.basename(path))[0])


def clock(text):
    m = re.fullmatch(r"(\d{1,2}):(\d\d)", text)
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        raise Refused(f"until is {text!r}. A time looks like 07:00")
    now = datetime.datetime.now()
    end = now.replace(hour=int(m[1]), minute=int(m[2]), second=0, microsecond=0)
    return end if end > now else end + datetime.timedelta(days=1)


def answer(printed):
    """what an AI prints around its answer goes away: ``` and the friendly words before and after"""
    m = re.search(r"```[\w-]*\n(.*?)\n?```", printed, re.S)
    return (m[1] if m else printed).strip() + "\n"


class Many:
    def __init__(self, ability, words, runs, ask="", second="", at_once=4, until="", most=0, prints=False, called="", say=print):
        name, self.jobs = pile(ability, words)
        self.ability, self.called, self.say = ability, clean(called) or name, say
        self.top = os.path.join(runs, self.called)
        self.ask = {"agent": KNOWN.get(ask, ask), "another agent": KNOWN.get(second, second) or KNOWN.get(ask, ask)}
        self.at_once, self.most, self.prints, self.end = at_once, most, prints, clock(until) if until else None
        self.calls, self.silent, self.stop, self.last, self.lock = 0, 0, "", "", threading.Lock()
        if not 1 <= at_once <= 64:
            raise Refused("at-once is a number from 1 to 64.")
        if not ask and any(s.by in self.ask for s in ability.steps):
            raise Refused("Which AI does it? For Claude Code: --ask claude. For another one: python3 ability.py help many")

    def go(self):
        os.makedirs(self.top, exist_ok=True)
        lock, over = os.path.join(self.top, "_many"), threading.Event()
        try:
            if time.time() - os.path.getmtime(lock) < 60:
                raise Refused(f"Somebody is working on {self.called} already. If the computer went off: wait a minute, then try again.")
        except FileNotFoundError:
            pass

        def alive():
            while not over.is_set():
                with open(lock, "w") as fh:
                    fh.write("somebody works on this pile\n")
                over.wait(BEAT)
        beat, began, rows, before = threading.Thread(target=alive, daemon=True), time.time(), {}, 0
        beat.start()
        try:
            with ThreadPoolExecutor(self.at_once) as pool:
                all_ = {pool.submit(self.one, name, given): name for name, given in self.jobs}
                try:
                    for n, f in enumerate(as_completed(all_), 1):
                        name = all_[f]
                        rows[name] = row = f.result()
                        if row["new"]:
                            self.say(f"{n:>4} of {len(self.jobs)}  {name}: {row['state']}" + (f": {row['why']}" if row["why"] else ""))
                        before += not row["new"]
                except KeyboardInterrupt:
                    self.stop = "You stopped it."
                    raise
        finally:
            over.set()
            beat.join()
            os.unlink(lock)
            rows = {name: rows[name] for name, _ in self.jobs if name in rows}
            self.write(rows)
        return self.words(rows, before, time.time() - began)

    def one(self, name, given):
        """leads one work as far as it goes without a person"""
        row = {"state": "open", "step": "", "tries": 0, "asked": 0, "seconds": 0, "why": "", "new": True}
        began, folder = time.time(), os.path.join(self.top, name)
        try:
            w = Work(folder) if os.path.isfile(os.path.join(folder, LOG)) else Work.begin(self.ability, given, "the pile", self.top, name=name)
            w.room, w.called, lines = True, f"{self.called}/{name}", len(w.lines)
            words = w.next() if w.state == "open" else ""
            while w.state == "open" and w.step and w.step.by in self.ask:
                if not self.may_ask():
                    break
                why = self.ask_ai(w, words, row)
                if why:
                    row["why"] = f"your AI left nothing{': ' + why if why != 'nothing' else ''}"
                    break
                w.done("the second pair of eyes" if w.step.by == "another agent" else "the agent")
                words = w.next() if w.state == "open" else ""                # the whole task once more, with what was wrong: an AI that is started again remembers nothing
            person = w.state == "asks" or w.state == "open" and w.step and w.step.by == "person"
            row["state"] = {"finished": "done", "stopped": "stopped"}.get(w.state) or ("a person is asked" if person else "open")
            row["step"] = w.step.name if w.step and w.state != "finished" else ""
            row["tries"] = sum(e["what"] in ("wrong", "differ") for e in w.lines)
            row["new"] = len(w.lines) > lines or w.state == "open"
            if row["state"] in ("a person is asked", "stopped"):
                e = w.lines[-1]
                why = e.get("why") or "" if e["what"] in ("wrong", "differ", "no") else w.fill(w.step.ask)
                row["why"] = " ".join((why if isinstance(why, str) else "; ".join(why)).split())[:400]
        except (Refused, NotRight, OSError) as e:
            row["why"] = " ".join(str(e).split())[:400]
        row["seconds"] = round(time.time() - began, 1)
        return row

    def may_ask(self):
        """is there time and money left?"""
        with self.lock:
            if not self.stop and self.end and datetime.datetime.now() >= self.end:
                self.stop = f"It is {self.end:%H:%M}, so it asked nobody any more."
            if not self.stop and self.most and self.calls >= self.most:
                self.stop = f"Your AI was asked {self.calls} times. That is the most you allowed."
            if not self.stop and self.silent >= max(5, 2 * self.at_once):
                self.stop = f"Your AI did not answer {self.silent} times in a row, so it stopped.{' It said: ' + self.last if self.last else ''}"
            self.calls += not self.stop
            return not self.stop

    def ask_ai(self, w, words, row):
        """one question to the AI, in a folder that has only what this step may see. Gives back why it left nothing, or "" when it did its work"""
        step, last = w.step, ""
        for n in range(GIVE_UP):
            if n:
                time.sleep(WAIT[n - 1])
                if not self.may_ask():
                    break
            row["asked"] += 1
            room = tempfile.mkdtemp(prefix="room_")
            try:
                see = w.to_see()
                for f in see:
                    shutil.copyfile(os.path.join(w.folder, f), os.path.join(room, f))
                before = {f: os.stat(os.path.join(room, f)).st_mtime_ns for f in step.leaves if f in see}
                text = words
                if self.prints:
                    for f in see:
                        with open(os.path.join(room, f), encoding="utf-8", errors="replace") as fh:
                            text += f"\n\n----- {f}\n{fh.read()}"
                    text += f"\n\n-----\nYour answer is the text of {step.leaves[0]}, and nothing else."
                good, said = self.start(self.ask[step.by], room, text)
                last = " ".join(said.split())[-200:]
                if good and self.prints and said.strip():
                    with open(os.path.join(room, step.leaves[0]), "w", encoding="utf-8") as fh:
                        fh.write(answer(said))
                left = [f for f in step.leaves if os.path.isfile(os.path.join(room, f)) and os.stat(os.path.join(room, f)).st_mtime_ns != before.get(f)] if good else []
                for f in left:
                    shutil.copyfile(os.path.join(room, f), os.path.join(w.folder, f))
                stays = good and w.lines[-1]["what"] == "differ" and len(before) == len(step.leaves)        # it looked again, and stays with what it had
            finally:
                shutil.rmtree(room, ignore_errors=True)
            with self.lock:
                self.silent, self.last = (0, "") if left or stays else (self.silent + 1, last)
            if left or stays:
                return ""
        return last or "nothing"

    def start(self, command, room, text):
        """(did it end well, what it printed)"""
        args = shlex.split(command)
        args[0] = sys.executable if args[0] in ("python3", "python") else os.path.expanduser(args[0])
        try:
            r = subprocess.run(args, cwd=room, input=text.encode(), capture_output=True, timeout=self.ability.minutes * 60)
        except subprocess.TimeoutExpired:
            return False, f"it took longer than {self.ability.minutes} minutes"
        except OSError as e:
            raise Refused(f"Your AI could not be started: {e}") from None
        said = r.stdout.decode("utf-8", "replace")
        return r.returncode == 0, said if r.returncode == 0 else said + " " + r.stderr.decode("utf-8", "replace")

    def write(self, rows):
        """what became of each work, and all results in one table"""
        cols = ("state", "step", "tries", "asked", "seconds", "why")
        with open(os.path.join(self.top, "many.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["work", *cols])
            w.writerows([name, *(row[k] for k in cols)] for name, row in rows.items())
        head, all_, self.table = None, [], ""
        for name, row in rows.items():
            if row["state"] == "done" and self.ability.result.endswith(".csv"):
                with open(Work(os.path.join(self.top, name)).finished(), encoding="utf-8-sig", newline="") as fh:
                    mine = list(csv.reader(fh))
                head = head or mine[0]
                all_ += [[name, *r] for r in mine[1:]]
        if head:
            self.table = os.path.join(self.top, "all_" + self.ability.result)
            with open(self.table, "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, lineterminator="\n")
                w.writerow(["work", *head])
                w.writerows(all_)

    def words(self, rows, before, seconds):
        count = {s: [n for n, r in rows.items() if r["state"] == s] for s in ("done", "a person is asked", "stopped", "open")}
        took = f"{seconds:.0f} seconds" if seconds < 120 else f"{seconds / 60:.0f} minutes" if seconds < 7200 else f"{seconds / 3600:.1f} hours"
        out = [f"\n{len(count['done'])} of {len(self.jobs)} are done{f', {before} of them from before' if before and count['done'] else ''}. It took {took}, and your AI was asked {self.calls} times."]
        ask = count["a person is asked"]
        if ask:
            out += [f"\n{len(ask)} {'needs' if len(ask) == 1 else 'need'} a person:", *(f"   {n}: {rows[n]['why']}" for n in ask[:20])] + ([f"   ... and {len(ask) - 20} more"] if len(ask) > 20 else [])
            out += [f"   What to say to one: python3 ability.py next {self.called}/{ask[0]}", "   Afterwards the same line once more, and they are in the table too."]
        if count["stopped"]:
            out += [f"\n{len(count['stopped'])} {'was' if len(count['stopped']) == 1 else 'were'} stopped by a person."]
        if count["open"]:
            why = next((rows[n]["why"] for n in count["open"] if rows[n]["why"]), "")
            out += [f"\n{len(count['open'])} {'is' if len(count['open']) == 1 else 'are'} still open{': ' + why if why and not self.stop else ''}. The same line once more, and it goes on there."]
        return "\n".join(out + ([f"\n{self.stop}"] if self.stop else []) + ([f"\nAll results in one table: {self.table}"] if self.table else []) + [f"What became of each: {os.path.join(self.top, 'many.csv')}"])
