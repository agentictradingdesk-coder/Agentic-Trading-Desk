"""The keeper: leads one piece of work through the steps of an ability, and lets nobody jump over one.

The steps of a program it runs itself. After a step of an agent it looks at what was left behind, sentence by sentence. Right: on to the next
step. Not right: the agent hears what is wrong and tries again. Too often wrong, or a program that fails: a person is asked.
Every line of the log carries the fingerprint of the line before it, and every file that was found right carries its own. A changed file sends
the work back to the step that made it.
"""
import contextlib
import csv
import datetime
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

from . import sentences
from .settings import Ability, READY

LOG, END = "_log.jsonl", "_log.end"


class Refused(Exception):
    """The keeper says no, and why."""


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for part in iter(lambda: fh.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def is_ready(ability):
    """was this ability tried, and is it still exactly the same?"""
    try:
        with open(os.path.join(ability.folder, READY), encoding="utf-8") as fh:
            return json.load(fh).get("fingerprint") == ability.fingerprint()
    except (OSError, ValueError):
        return False


class Work:
    """One piece of work: a folder with its files and its log. What stands in the log is the truth, everything else follows from it."""
    door = False                                                             # True for an agent without a terminal: it hears the names of its tools
    room = False                                                             # True for an agent that is started in a folder of its own: see many.py
    called = ""                                                              # how somebody in a terminal calls it, when that is not the name of its folder: reports/harbour_glass

    def __init__(self, folder):
        self.folder = os.path.abspath(folder)
        self.lines, self.last = [], ""
        try:
            with open(os.path.join(self.folder, LOG), encoding="utf-8") as fh:
                raw = fh.read().splitlines()
        except FileNotFoundError:
            raise Refused(f"There is no work in {folder}.") from None
        for k, line in enumerate(raw, 1):
            try:
                e = json.loads(line)
            except ValueError:
                raise Refused(f"Line {k} of the log cannot be read. Somebody changed it by hand. Begin this work again.") from None
            if e.get("before") != self.last or e.get("n") != k:
                raise Refused(f"The log was changed: line {k} does not fit the line before it. Begin this work again.")
            self.lines.append(e)
            self.last = hashlib.sha256(line.encode()).hexdigest()
        self.look_at_the_end()
        self.ability = Ability(self.lines[0]["ability"])
        self.names = {**{k: str(v) for k, v in self.ability.set.items()}, **{k: "" for k in self.ability.maybe}, **self.lines[0]["words"], **self.lines[0]["given"], "here": self.ability.folder}
        self.replay()

    # ------------------------------------------------ the log
    @classmethod
    def begin(cls, ability, given, who, runs, tried=True, name=""):
        """a new piece of work. given = {name: file or words}. Without a name of its own it gets a number"""
        if tried and not is_ready(ability):
            raise Refused(f"{ability.name} was not tried since it was last changed. First: python3 ability.py try {ability.name}")
        want = [*ability.given, *ability.words]
        given = {k: v for k, v in given.items() if v or k not in ability.maybe}
        miss, more = [k for k in want if k not in given and k not in ability.maybe], [k for k in given if k not in want]
        if miss or more:
            raise Refused("; ".join([f"{k} is missing ({ability.given.get(k) or ability.words.get(k)})" for k in miss] + [f"I do not know {k}" for k in more])
                          + f". It is begun like this: python3 ability.py start {ability.name} " + " ".join(f"{k}=..." for k in want if k not in ability.maybe))
        files = [k for k in ability.given if k in given]
        for k in files:
            if not os.path.isfile(given[k]):
                raise Refused(f"{k}: there is no file {given[k]}. It has to be: {ability.given[k]}")
            if tried:                                                        # in an exam the program itself has to notice it
                cls.columns_of(ability, k, given[k])
        os.makedirs(runs, exist_ok=True)
        for n in range(1, 100000):
            folder = os.path.join(runs, name or f"{ability.name}-{n}")
            if name:
                os.makedirs(folder, exist_ok=True)                           # it has no log yet: the power went off before the first line
                break
            with contextlib.suppress(FileExistsError):
                os.mkdir(folder)
                break
        names = {}
        for k in files:                                                      # a copy, so that nobody changes it while the work goes on
            names[k] = k + (os.path.splitext(given[k])[1] or ".txt")
            shutil.copyfile(given[k], os.path.join(folder, names[k]))
        w = cls.__new__(cls)
        w.folder, w.lines, w.last, w.ability = os.path.abspath(folder), [], "", ability
        w.write("begin", who=who, ability=ability.folder, name=ability.name, fingerprint=ability.fingerprint(), given=names,
                words={k: str(given[k]) for k in ability.words}, files={f: sha(os.path.join(folder, f)) for f in names.values()})
        return cls(folder)

    @staticmethod
    def columns_of(ability, k, path):
        """has this table the columns that the ability needs? If your system calls them something else, there is an ability for that"""
        want = ability.columns.get(k)
        if not want:
            return
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            head = fh.readline()
        head = "" if head.startswith("PK") else head                         # an Excel file
        have = [c.strip() for c in next(csv.reader([head], delimiter=max(",;\t|", key=head.count)), []) if c.strip()]
        miss = [f"{c}{f' ({what})' if what else ''}" for c, _, gone, _, what in want if not gone and c.lower() not in [h.lower() for h in have]]
        if miss:
            raise Refused(f"{k}: {os.path.basename(path)} has no column {', '.join(miss)}. It has: {', '.join(have) or 'no titles that I can read'}.\n"
                          f"Is that the export of your own system, with its own titles? This turns it into what {ability.name} needs:\n"
                          f"   python3 ability.py start bring-your-file file={path} need={ability.name}.{k}")

    def write(self, what, **more):
        line = json.dumps({"n": len(self.lines) + 1, "time": now(), "what": what, **more, "before": self.last}, ensure_ascii=False)
        self.last = hashlib.sha256(line.encode()).hexdigest()
        for name, how, text in ((END, "w", f"{len(self.lines) + 1} {self.last}"), (LOG, "a", line)):        # first what the end will be, then the line itself
            with open(os.path.join(self.folder, name), how, encoding="utf-8", newline="\n") as fh:
                fh.write(text + "\n")
                fh.flush()
                os.fsync(fh.fileno())
        self.lines.append(json.loads(line))

    def look_at_the_end(self):
        """nothing stands behind the last line, so its fingerprint stands in a file of its own. One line less is fine: the power went off between the two"""
        try:
            with open(os.path.join(self.folder, END), encoding="utf-8") as fh:
                n, last = fh.read().split()
        except (OSError, ValueError):
            n, last = "0", ""
        if not self.lines or (int(n), last) != (len(self.lines), self.last) and int(n) != len(self.lines) + 1:
            raise Refused("The log was changed: its last line is not the one the keeper wrote. Begin this work again.")

    def replay(self):
        """where the work stands, read from the log"""
        self.at, self.wrong, self.state, self.files, self.agents = 0, 0, "open", {None: dict(self.lines[0]["files"])}, []
        self.second, self.looked = None, False                               # what the second one left when the two did not agree, and whether the first one looked again
        for e in self.lines[1:]:
            if e["what"] == "right":
                self.files[self.at] = e.get("files", {})
                self.at, self.wrong, self.state = self.at + 1, 0, "open"     # also after a question: a person said that the first one is right
                if e["by"] in ("agent", "another agent"):
                    self.agents.append(e["who"])
            elif e["what"] == "wrong":
                self.wrong += 1
                if e["by"] == "program" or self.wrong >= self.ability.tries:
                    self.state = "asks"
            elif e["what"] == "differ" and e["next"] != "the first one":
                self.second, self.state = e, "asks" if e["next"] == "a person" else "open"
            elif e["what"] in ("back", "differ"):
                self.second, self.looked = (e, True) if e["what"] == "differ" else (self.second, self.looked or e.get("by") == "person")
                self.at, self.wrong, self.state = (e["back"] if e["what"] == "differ" else e["step"]) - 1, 0, "open"
                self.files = {k: v for k, v in self.files.items() if k is None or k < self.at}
                self.agents = [x["who"] for x in self.lines[1:e["n"]] if x["what"] == "right" and x["by"] in ("agent", "another agent") and x["step"] <= self.at]
            elif e["what"] == "again":
                self.state, self.wrong = "open", 0
            elif e["what"] in ("no", "end"):
                self.state = {"no": "stopped", "end": "finished"}[e["what"]]

    @contextlib.contextmanager
    def alone(self):
        """one hand at a time"""
        lock, end = os.path.join(self.folder, "_lock"), time.time() + 10
        while True:
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                break
            except FileExistsError:
                age = 0
                with contextlib.suppress(OSError):                           # it may just have gone
                    age = time.time() - os.path.getmtime(lock)
                if age > self.ability.minutes * 60 + 60:
                    with contextlib.suppress(OSError):
                        os.unlink(lock)
                elif time.time() > end:
                    raise Refused("Somebody else is working on this right now. Try again in a moment.") from None
                time.sleep(0.05)
        try:
            self.__init__(self.folder)                                       # read again: the log may have grown
            yield
        finally:
            with contextlib.suppress(OSError):
                os.unlink(lock)

    # ------------------------------------------------ the steps
    @property
    def step(self):
        return self.ability.steps[self.at] if self.at < len(self.ability.steps) else None

    def fill(self, text):
        return self.ability.fill(text, self.names)

    def to_see(self):
        """the files that whoever does this step may look at"""
        later = {f for s in self.ability.steps[self.at + 1:] for f in s.leaves}                                # we went back: what others left after this step stays hidden
        have = sorted(f for f in os.listdir(self.folder) if not f.startswith(("_", ".")) and f not in later)
        step = self.step
        may = [self.fill(f) for f in step.sees] + step.leaves if step and step.sees else have
        return [f for f in have if f in may]

    def may_write(self, who, file):
        """says no when this file is not one that this agent has to leave right now"""
        self.open_()
        step = self.step
        if step.by not in ("agent", "another agent"):
            raise Refused(f"Nothing is to be written now. This step belongs to a {'person' if step.by == 'person' else 'program'}.")
        if step.by == "another agent" and who in self.agents:
            raise Refused(f"{who} did an earlier step of this work. This one needs another pair of eyes.")
        if file not in step.leaves:
            raise Refused(f"In this step only {' and '.join(step.leaves)} can be written, not {file}.")

    def still_the_same(self):
        """the ability and every file that was found right, exactly as they were"""
        if self.ability.fingerprint() != self.lines[0]["fingerprint"]:
            raise Refused(f"{self.ability.name} was changed while this work was open. Begin it again, so that everything is done by the same rules.")
        for at, files in sorted(self.files.items(), key=lambda x: -1 if x[0] is None else x[0]):
            for f, was in files.items():
                path = os.path.join(self.folder, f)
                if not os.path.isfile(path) or sha(path) != was:
                    if at is None:
                        raise Refused(f"{f} was changed. It was given at the beginning and has to stay as it is. Begin this work again.")
                    self.write("back", step=at + 1, why=f"{f} was changed after it was found right")
                    self.replay()
                    return f"{f} was changed after it was found right. We go back to step {at + 1}."
        return ""

    def call(self, command, step):
        """runs a program of the ability: (did it work, its last words)"""
        args = [self.fill(a) for a in shlex.split(command)]
        if args[0] in ("python3", "python"):
            args[0] = sys.executable
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
        try:
            r = subprocess.run(args, cwd=self.folder, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=self.ability.minutes * 60)
            said, good = (r.stdout + r.stderr).decode("utf-8", "replace"), r.returncode == 0
        except subprocess.TimeoutExpired:
            said, good = f"it ran longer than {self.ability.minutes} minutes and was stopped", False
        except OSError as e:
            said, good = f"it could not be started: {e}", False
        with open(os.path.join(self.folder, f"_said_{self.at + 1}.txt"), "w", encoding="utf-8") as fh:
            fh.write(said)
        return good, [w for w in said.splitlines() if w.strip()][-6:]

    def faults(self, step):
        """what is wrong with what this step left behind"""
        miss = [f for f in step.leaves if not os.path.isfile(os.path.join(self.folder, f))]
        if miss:
            return [f"{', '.join(miss)} {'is' if len(miss) == 1 else 'are'} not there"]
        folder, out = sentences.Folder(self.folder), []
        out += [f"{f} is empty" for f in step.leaves if not os.path.getsize(os.path.join(self.folder, f))]
        for w in step.right_if if not out else []:
            w = self.fill(w)
            bad = sentences.faults(folder, w)
            out += [f"{w}:  {bad[0]}"] + [f"      {b}" for b in bad[1:]] if bad else []
        if not out and step.check:
            good, said = self.call(step.check, step)
            out += [] if good else said or ["the check says no, without a word"]
            self.differ = bool(out and step.if_not)
        return out

    def judge(self, who, again=False):
        """looks at the step that was just done, and writes down what it found. again = the first one looked again, and what the second one left is still there"""
        step, bad, self.differ = self.step, None, False
        if step.by == "program":
            for f in step.leaves:                                            # what is lying around there was not made by the program
                with contextlib.suppress(OSError):
                    os.unlink(os.path.join(self.folder, f))
            good, said = self.call(step.run, step)
            bad = None if good else said or ["the program failed without a word"]
            touched = [f for files in self.files.values() for f, was in files.items() if not os.path.isfile(os.path.join(self.folder, f)) or sha(os.path.join(self.folder, f)) != was]
            bad = bad or ([f"the program changed {', '.join(touched)}. An earlier step left that, and it has to stay as it is"] if touched else None)
        bad = bad or self.faults(step)
        if bad and self.differ:                                              # nobody is told that they are wrong here: one of the two is, and the keeper does not know which
            self.write("differ", step=self.at + 1, by=step.by, who=who, why=bad, files={f: sha(os.path.join(self.folder, f)) for f in step.leaves},
                       next="the second one" if again else "a person" if self.looked else "the first one", back=self.ability.number[step.if_not])
        elif bad:
            self.write("wrong", step=self.at + 1, by=step.by, who=who, why=bad)
        else:
            self.write("right", step=self.at + 1, by=step.by, who=who, files={f: sha(os.path.join(self.folder, f)) for f in step.leaves})
        self.replay()
        return bad

    def go_on(self):
        """does everything that programs can do, up to the next step of an agent or a person. Gives back the words for whoever is next"""
        first = self.still_the_same() if self.state in ("open", "asks") else ""
        bad = []
        while self.state == "open" and self.step and (self.step.by == "program" or self.compare()):
            bad = self.judge("program") if self.step.by == "program" else self.judge(self.second["who"], again=True) and []
        if self.state == "open" and not self.step:
            self.write("end", result=self.ability.result)
            self.replay()
        return (first + "\n\n" if first else "") + self.words(bad)

    def compare(self):
        """the first one looked again, and what the second one left is still there. Maybe the two agree now, and nobody has to be asked"""
        e = self.second
        return (bool(e) and e["step"] == self.at + 1 and e["who"] not in self.agents and any(x["what"] == "right" and x["step"] == e["back"] for x in self.lines[e["n"]:])
                and all(os.path.isfile(os.path.join(self.folder, f)) and sha(os.path.join(self.folder, f)) == was for f, was in e["files"].items()))

    def done(self, who):
        """an agent says: my step is done. The keeper looks"""
        with self.alone():
            self.open_()
            back = self.still_the_same()
            if back:
                return back + "\n\n" + self.go_on()
            step = self.step
            if step.by not in ("agent", "another agent"):
                raise Refused("This step belongs to a person." if step.by == "person" else "This step belongs to a program.")
            if step.by == "another agent" and who in self.agents:
                raise Refused(f"{who} did an earlier step of this work. This one needs another pair of eyes.")
            bad = self.judge(who)
            return self.words(bad) if bad and not self.differ else self.go_on()

    def next(self):
        with self.alone():
            return self.go_on()

    def drop(self, who, why):
        """whoever began a work may end it, because of a wrong file perhaps. Nothing of it may be used"""
        with self.alone():
            self.open_()
            if who != self.lines[0]["who"]:
                raise Refused(f"{self.lines[0]['who']} began this work. Only {self.lines[0]['who']} can drop it, or a person.")
            if not why.strip():
                raise Refused("Say why, so that the next one knows.")
            self.write("no", step=self.at + 1, who=who, why=why)
            self.replay()
            return f"{os.path.basename(self.folder)} is dropped. Nothing of it may be used. If the job is still to be done, begin it again."

    def open_(self):
        if self.state == "finished":
            raise Refused("This work is finished.")
        if self.state == "stopped":
            raise Refused(f"This work was stopped by {self.lines[-1]['who']}.")
        if self.state == "asks":
            raise Refused(f"This work waits for a person ({self.ability.then_ask}).")

    def person(self, says, who, why="", step=None):
        """yes, no or again: only a person says these. Whoever calls this has to make sure that it is one. again can go back to an earlier step"""
        with self.alone():
            if self.state in ("finished", "stopped"):
                self.open_()
            if says == "no":
                self.write("no", step=self.at + 1, who=who, why=why)
                self.replay()
                return self.words()
            if says == "again":
                if self.state != "asks" and (not self.step or self.step.by != "person"):
                    raise Refused("Nothing waits for a person here.")
                step = step or self.own_step()
                if not 1 <= step <= self.at + 1 or self.ability.steps[step - 1].by == "person":
                    raise Refused(f"Again from which step? One from 1 to {self.at + (self.state == 'asks')} that is not a person's.")
                self.write("again" if step == self.at + 1 else "back", step=step, by="person", who=who, why=why)
            elif self.state == "asks" and self.lines[-1]["what"] == "differ":
                self.write("right", step=self.at + 1, by="person", who=who, why=why or "the first one is right", files={f: sha(os.path.join(self.folder, f)) for f in self.step.leaves})
            elif self.state == "asks" or not self.step or self.step.by != "person":
                raise Refused("There is no question to say yes to. If a step did not work out, a person says: again, or no.")
            else:
                back = self.still_the_same()
                if back:
                    return back + "\n\n" + self.go_on()
                self.write("right", step=self.at + 1, by="person", who=who, why=why, files={})
            self.replay()
            return self.go_on()

    def finished(self):
        """where the result lies, if the work is finished and nobody changed the result after that"""
        if self.state != "finished":
            raise Refused(f"{os.path.basename(self.folder)} is not finished.")
        path = os.path.join(self.folder, self.ability.result)
        was = next(files[self.ability.result] for files in self.files.values() if self.ability.result in files)
        if not os.path.isfile(path) or sha(path) != was:
            raise Refused(f"{self.ability.result} was changed after the keeper found it right. Do not use it. Begin this work again.")
        return path

    def own_step(self):
        """the step that a person sends back when they name none: the one that did not work out, or the last one an agent did"""
        if self.state == "asks":
            return self.second["back"] if self.lines[-1]["what"] == "differ" else self.at + 1
        return next((k + 1 for who in ("agent", "another agent") for k in range(self.at - 1, -1, -1) if self.ability.steps[k].by == who), 1)

    def wish(self):
        """what a person wants to be different, or where another one does not agree, until an agent has done it"""
        for e in reversed(self.lines):
            if e["what"] == "right" and e["by"] in ("agent", "another agent"):
                return ""
            if e["what"] == "differ":                                        # only where they differ. What the other one says is for a person's eyes
                return (f"\n\nSomebody else did this too, and the two of you do not agree about: {', '.join(b.split(':')[0] for b in e['why'])}. One of you is wrong, and nobody knows who."
                        " Look at that again, with care. If you are sure, stay with what you have.")
            if e["what"] in ("again", "back") and e.get("by") == "person":
                return f"\n\n{e['who']} wants it once more: {e['why']}" if e.get("why") else f"\n\n{e['who']} wants it once more."
        return ""

    # ------------------------------------------------ in words
    def words(self, bad=()):
        a, name = self.ability, self.called or os.path.basename(self.folder)
        if self.state == "finished":
            return f"DONE. {a.result} is right by every rule of {a.name}.\nIt lies here: " + (f"runs/{name}/{os.path.basename(self.finished())}" if self.door else self.finished())
        if self.state == "stopped":
            e = self.lines[-1]
            return f"STOPPED by {e['who']}{': ' + e['why'] if e.get('why') else ''}. Nothing of this may be used."
        step, n = self.step, f"Step {self.at + 1} of {len(a.steps)}: {self.step.name}"
        two = self.lines[-1]["what"] == "differ"
        why = "".join(f"\n   - {b}" if not b.startswith("      ") else f"\n{b}" for b in bad or (self.lines[-1].get("why") or [] if self.lines[-1]["what"] == "wrong" or two and self.state == "asks" else []))
        call = (lambda what: what) if self.door else (lambda what: f"python3 ability.py {what} {name}")
        if self.state == "asks" and two:
            return (f"STOP. {n}: the two do not agree, and both looked again. This is a question for a person now: {a.then_ask}.{why}\n\n"
                    f"The person looks at it and says, in a terminal of their own:\n   python3 ability.py yes {name}                 the first one is right\n"
                    f"   python3 ability.py again {name} {self.own_step()} \"what is right, and where it stands\"\n   python3 ability.py no {name} \"why\"")
        if self.state == "asks":
            first = f" (or {self.at} to go back one step)" if self.at and a.steps[self.at - 1].by != "person" else ""
            return (f"STOP. {n} did not work out{f' in {self.wrong} tries' if step.by != 'program' else ''}. This is a question for a person now: {a.then_ask}.{why}\n\n"
                    f"The person looks at it and says, in a terminal of their own:\n   python3 ability.py again {name} {self.at + 1} \"what should be different\"{first}\n   python3 ability.py no {name} \"why\"")
        if step.by == "person":
            return (f"{n}. This one belongs to a person.\n\n   {self.fill(step.ask)}\n\nThe person says, in a terminal of their own:\n   python3 ability.py yes {name}\n"
                    f"   python3 ability.py again {name} {self.own_step()} \"what should be different\"\n   python3 ability.py no {name} \"why\"")
        if bad:
            return f"NOT YET. {n}, try {self.wrong} of {a.tries}.{why}\n\nRepair it, then again: {call('done')}\nThe whole task once more: {call('next')}"
        whose = f" Another agent does this one. {', '.join(sorted(set(self.agents)))} did a step before." if step.by == "another agent" else " This one is yours."
        if two:
            whose = f" This one belongs to {self.second['who'] if self.second['step'] == self.at + 1 else next(e['who'] for e in reversed(self.lines) if e['what'] == 'right' and e['step'] == self.at + 1)}."
        head = (f"This is {name}. " if self.door else "") + f"{n}." + whose
        ask = "\n".join(("   " + line).rstrip() for line in self.fill(step.ask).splitlines())
        eyes = f"\n\nYou may look at {' and '.join(self.fill(f) for f in step.sees)}, and at nothing else that lies there." if step.sees else ""
        rules = "".join(f"\n   - {self.fill(w)}" for w in step.right_if) + ("\n   - and a program looks at it too" if step.check else "")
        last = f"\n\nThe last try was not right:{why}" if why else ""
        put = f"Files to read: {', '.join(self.to_see())}\nWrite: {', '.join(step.leaves)}" if self.door else f"Put {', '.join(step.leaves)} into {self.folder}"
        if self.room:
            old = [f for f in step.leaves if f in self.to_see()]
            return (f"{n}.{self.wish()}\n\n{ask}\n\nIt is right when:{rules}{last}\n\nEverything you need lies in the folder you are in: {', '.join(f for f in self.to_see() if f not in old)}\n"
                    f"Write {' and '.join(step.leaves)} into the same folder{' (it is there already from last time: look at it, and write it again)' if old else ''}. Then you are finished.")
        return (f"{head}{self.wish()}\n\n{ask}{eyes}\n\nIt goes on when:{rules}{last}\n\n{put}\nThen: {call('done')}" + (" --as <your name>" if step.by == "another agent" and not self.door else ""))

    def story(self):
        """what happened, line by line"""
        out = []
        for e in self.lines:
            step = f"step {e['step']}, {self.ability.steps[e['step'] - 1].name}" if "step" in e and e["step"] <= len(self.ability.steps) else ""
            why = e.get("why") or ""
            why = "; ".join(re.sub(r"\s+", " ", w).strip() for w in why) if isinstance(why, list) else why
            out.append(f"{e['time'][:10]} {e['time'][11:19]}  {e['what']:<6} {step}{' by ' + e['who'] if e.get('who') else ''}{': ' + why if why else ''}")
        return "\n".join(out)
