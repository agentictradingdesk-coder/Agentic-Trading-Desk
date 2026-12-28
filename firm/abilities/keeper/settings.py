"""Reads the settings page of an ability and says in plain words what is not right about it."""
import difflib
import hashlib
import os
import re
import shlex

from . import sentences
from .pages import PageError, read

PAGE, READY = "ability.toml", "READY.json"
WHO = ("program", "agent", "another agent", "person")
TOP = ("name", "does", "use_when", "result", "given", "columns", "words", "set", "keeper", "step")
KEEPER = ("tries", "then_ask", "minutes")
STEP = ("name", "by", "run", "ask", "sees", "leaves", "right_if", "check", "if_not")
MAYBE = "(can be missing)"                                                   # so begins the text of a file under [given] that not everybody has
KINDS = ("name", "text", "day", "number", "price", "percent", "side")


class NotRight(Exception):
    def __init__(self, faults):
        super().__init__("\n".join(f"- {f}" for f in faults))
        self.faults = faults


class Step:
    def __init__(self, page):
        self.name, self.by = page.get("name", ""), page.get("by", "")
        self.run, self.ask, self.check = page.get("run", ""), page.get("ask", "").strip(), page.get("check", "")
        self.if_not = page.get("if_not", "")                                 # the check says that two do not agree: the step whose agent looks again first
        self.sees, self.leaves, self.right_if = ([page[k]] if isinstance(page.get(k), str) else list(page.get(k, [])) for k in ("sees", "leaves", "right_if"))


class Ability:
    def __init__(self, folder):
        self.folder = os.path.abspath(folder)
        try:
            page = read(os.path.join(folder, PAGE))
        except PageError as e:
            raise NotRight([str(e)]) from None
        bad = strange(page, TOP, "on the page")
        for part in ("given", "columns", "words", "set", "keeper"):
            if not isinstance(page.get(part, {}), dict):
                raise NotRight([f"{part} has to be a part of its own: [{part}]"])
        if not isinstance(page.get("step", []), list) or not all(isinstance(s, dict) for s in page.get("step", [])):
            raise NotRight(["every step begins with [[step]], with two brackets"])
        self.name, self.does, self.use_when, self.result = (str(page.get(k, "")).strip() for k in ("name", "does", "use_when", "result"))
        self.given, self.words, self.set = page.get("given", {}), page.get("words", {}), page.get("set", {})
        self.maybe = {k for k, v in self.given.items() if str(v).startswith(MAYBE)}
        self.columns = {}                                                    # {given: [(column, kind, may it be missing, may a cell be empty, what it means)]}
        for g, text in page.get("columns", {}).items():
            if g not in self.given or not isinstance(text, str):
                raise NotRight([f"[columns] speaks of {g!r}. It has to be a name from [given], with one line for each column between three quotation marks"])
            self.columns[g] = []
            for line in filter(None, map(str.strip, text.splitlines())):
                m = re.fullmatch(r"(\[?)([\w ]+?)(\]?)\s{2,}(\w+)(\??)(?:\s+(.+))?", line)
                if not m or m[4] not in KINDS or bool(m[1]) != bool(m[3]):
                    raise NotRight([f"[columns] {g}: I do not understand {line!r}. A line is: column, two spaces, kind, what it means. The kind is one of {', '.join(KINDS)}. A ? behind it: a cell can be empty. [column]: it can be missing"])
                self.columns[g].append((m[2], m[4], bool(m[1]), bool(m[5]), m[6] or ""))
        k = page.get("keeper", {})
        bad += strange(k, KEEPER, "under [keeper]")
        self.tries, self.then_ask, self.minutes = k.get("tries", 3), str(k.get("then_ask", "")).strip(), k.get("minutes", 10)
        steps = page.get("step", [])
        for n, s in enumerate(steps, 1):
            bad += strange(s, STEP, f"in step {n}")
            for key in ("name", "by", "run", "ask", "check", "if_not"):
                if key in s and not isinstance(s[key], str):
                    raise NotRight([f"step {n}: {key} has to be words between \"quotation marks\""])
            for key in ("sees", "leaves", "right_if"):
                if not all(isinstance(w, str) for w in (s.get(key, []) if isinstance(s.get(key, []), list) else [s[key]])):
                    raise NotRight([f"step {n}: {key} has to be words between \"quotation marks\", or a list of them: [\"one\", \"two\"]"])
        self.steps = [Step(s) for s in steps]
        self.number = {s.name: n for n, s in enumerate(self.steps, 1)}
        bad += self.look()
        if bad:
            raise NotRight(bad)

    def names(self):
        return {**{k: f"{k}.txt" for k in self.given}, **{k: "2026-01-02" for k in self.words}, **{k: str(v) for k, v in self.set.items()}, "here": self.folder}

    def look(self):
        """everything that is not right, all at once"""
        bad = []
        if self.name != os.path.basename(self.folder) or not re.fullmatch(r"[a-z][a-z0-9-]{1,40}", self.name):
            bad.append(f"name is {self.name!r}. It has to be the name of its folder ({os.path.basename(self.folder)}), in small letters with dashes")
        for key, why in (("does", "one sentence: what can your agent do with it?"), ("use_when", "one sentence: when is it needed?"),
                         ("result", "the file that stands at the end")):
            if not getattr(self, key):
                bad.append(f"{key} is missing: {why}")
        if not self.then_ask:
            bad.append("then_ask under [keeper] is missing: who is asked when a step does not work out?")
        if not isinstance(self.tries, int) or isinstance(self.tries, bool) or not 1 <= self.tries <= 10:
            bad.append("tries under [keeper] has to be a number from 1 to 10")
        if not isinstance(self.minutes, (int, float)) or isinstance(self.minutes, bool) or not 0 < self.minutes <= 24 * 60:
            bad.append("minutes under [keeper] has to be a number: how long may one program run?")
        twice = [k for k in self.given if k in self.words or k in self.set] + [k for k in self.words if k in self.set]
        bad += [f"{k} stands there twice. A name can only mean one thing" for k in twice]
        bad += [f"{k!r} cannot be a name under [given], [words] or [set]: small letters, digits and _" for k in [*self.given, *self.words, *self.set]
                if not re.fullmatch(r"[a-z][a-z0-9_]*", k) or k == "here"]
        if not self.steps:
            return bad + ["there is no step. Each one begins with [[step]]"]
        known, seen, agents = {f"{k}.txt" for k in self.given}, set(), 0
        for n, s in enumerate(self.steps, 1):
            at = f"step {n}{f' ({s.name})' if s.name else ''}"
            if not s.name:
                bad.append(f"{at} has no name")
            if s.name in seen:
                bad.append(f"two steps are called {s.name!r}")
            seen.add(s.name)
            if s.by not in WHO:
                bad.append(f"{at}: by is {s.by!r}. It can be: {', '.join(WHO)}")
                continue
            if s.by == "program" and not s.run:
                bad.append(f"{at} is done by a program, but there is no run = \"...\"")
            if s.by != "program" and (s.run or not s.ask):
                bad.append(f"{at} is done by {'a person' if s.by == 'person' else s.by if s.by != 'agent' else 'an agent'}. It needs ask = \"...\" and no run")
            if s.by == "another agent" and not agents:
                bad.append(f"{at}: another agent than who? No agent did anything before this step")
            agents += s.by in ("agent", "another agent")
            for f in s.sees:
                try:
                    if self.fill(f, self.names()) not in known:
                        bad.append(f"{at}: sees names {f}, but no step up to here leaves it")
                except KeyError as e:
                    bad.append(f"{at}: {e.args[0]}")
            if s.sees and s.by not in ("agent", "another agent"):
                bad.append(f"{at}: sees is only for a step of an agent")
            if s.by == "person":
                if s.leaves or s.right_if or s.check:
                    bad.append(f"{at}: a person says yes or no here. Leave out leaves, right_if and check")
            else:
                if not s.leaves:
                    bad.append(f"{at} leaves nothing behind, so nobody can look at it. Name a file: leaves = \"...\"")
                bad += [f"{at}: {f!r} cannot be the name of a file. A plain name with an ending, like facts.csv" for f in s.leaves
                        if not re.fullmatch(r"[A-Za-z0-9][\w-]*(\.\w+)+", f)]
                bad += [f"{at}: {f} is there already, from an earlier step or from the beginning. Give it another name" for f in s.leaves if f in known]
            if s.if_not and not (s.by == "another agent" and s.check and self.number.get(s.if_not, n) < n and self.steps[self.number[s.if_not] - 1].by == "agent"):
                bad.append(f"{at}: if_not is for another agent whose check says that the two do not agree. It names the earlier step of the first one")
            known |= set(s.leaves)
            for w in s.right_if:
                try:
                    files = sentences.files_of(self.fill(w, self.names()))
                    bad += [f"{at}: a sentence in right_if cannot speak of {{{k}}}, because that file can be missing" for k in self.maybe if f"{{{k}}}" in w]
                    bad += [f"{at}: {f} is in right_if, but no step up to here leaves it" for f in files if f not in known]
                except (sentences.NotKnown, KeyError) as e:
                    bad.append(f"{at}: {e.args[0]}")
            if s.by in ("agent", "another agent") and not s.check and all(w.endswith("is there") for w in s.right_if):
                bad.append(f"{at}: how would anybody notice that the agent got it wrong? Give it a sentence in right_if, or a program in check")
            for text in (s.run, s.ask, s.check):
                try:
                    self.fill(text, self.names())
                    if text is not s.ask:
                        shlex.split(text)
                except (KeyError, ValueError) as e:
                    bad.append(f"{at}: {e.args[0]}")
        if self.result and self.result not in known:
            bad.append(f"result is {self.result!r}, but no step leaves it")
        return bad

    def fill(self, text, names):
        """puts the real names into {these places}"""
        def one(m):
            if m[1] not in names:
                raise KeyError(f"I do not know {m[0]}. There is: {', '.join('{' + n + '}' for n in names)}")
            return names[m[1]]
        return re.sub(r"\{([a-z][a-z0-9_]*)\}", one, text)

    def fingerprint(self):
        return fingerprint(self.folder)


def strange(part, names, where):
    out = []
    for k in part:
        if k not in names:
            near = difflib.get_close_matches(k, names, 1)
            out.append(f"I do not know {k!r} {where}." + (f" Did you mean {near[0]!r}?" if near else f" There is: {', '.join(names)}"))
    return out


def fingerprint(folder, but=(READY,)):
    """one number for everything in a folder: any change, also of one letter, gives another one"""
    all_ = hashlib.sha256()
    for top, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith((".", "__")))
        for f in sorted(files):
            path = os.path.join(top, f)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            if rel in but or f.startswith("."):
                continue
            with open(path, "rb") as fh:
                all_.update(f"{rel}\0{hashlib.sha256(fh.read()).hexdigest()}\n".encode())
    return all_.hexdigest()
