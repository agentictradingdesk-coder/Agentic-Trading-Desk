"""Reads settings pages (TOML), on every Python from 3.9 on.

Python 3.11 and newer can read them by itself. For older ones (the Python of a Mac is 3.9) this file has its own small reader. It knows what
settings pages need: [parts], [[lists of parts]], "words", '''words''', numbers, days, true and false, [lists], { small = "tables" } and
comments.
"""
import datetime
import json
import os
import re

try:
    import tomllib
except ImportError:                                                          # Python 3.9 and 3.10
    tomllib = None


class PageError(Exception):
    """A page that cannot be read, said in words that help to repair it."""


class Reader:
    """The own reader. One pass over the text, one value at a time."""

    def __init__(self, text):
        self.t, self.i = text.replace("\r\n", "\n"), 0

    def fail(self, what):
        raise PageError(f"line {self.t.count(chr(10), 0, self.i) + 1}: {what}")

    def skip(self, lines=False):
        """over spaces and comments; with lines=True over line ends too"""
        while self.i < len(self.t):
            c = self.t[self.i]
            if c in " \t" or (lines and c == "\n"):
                self.i += 1
            elif c == "#":
                end = self.t.find("\n", self.i)
                self.i = len(self.t) if end < 0 else end
            else:
                break

    def take(self, what):
        if not self.t.startswith(what, self.i):
            self.fail(f"I expected {what!r} here: {self.t[self.i:self.i + 30].splitlines()[:1]}")
        self.i += len(what)

    def key(self):
        if self.t[self.i:self.i + 1] in ('"', "'"):
            return self.words()
        m = re.compile(r"[A-Za-z0-9_-]+").match(self.t, self.i)
        if not m:
            self.fail(f"I expected a name here: {self.t[self.i:self.i + 30].splitlines()[:1]}")
        self.i = m.end()
        return m[0]

    def words(self):
        q = self.t[self.i]
        if self.t.startswith(q * 3, self.i):
            start = self.i + 3 + (self.t[self.i + 3:self.i + 4] == "\n")
            end = start
            while True:
                end = self.t.find(q * 3, end)
                if end < 0:
                    self.fail("these words never end, three quotation marks are missing")
                back = len(self.t[start:end]) - len(self.t[start:end].rstrip("\\"))
                if q == "'" or back % 2 == 0:
                    break
                end += 1
            while self.t.startswith(q, end + 3):                             # a quotation mark right before the end belongs to the words
                end += 1
            body, self.i = self.t[start:end], end + 3
            if q == "'":
                return body
            return self.plain(re.sub(r"\\[ \t]*\n\s*", "", body))
        m = re.compile(r'"((?:[^"\\\n]|\\.)*)"' if q == '"' else r"'([^'\n]*)'").match(self.t, self.i)
        if not m:
            self.fail("these words never end, a quotation mark is missing")
        self.i = m.end()
        return self.plain(m[1]) if q == '"' else m[1]

    def plain(self, body):
        def one(m):
            c = m[1]
            if c[0] in "uU":
                return chr(int(c[1:], 16))
            if c not in 'btnfre"\\':
                self.fail(f"I do not know \\{c}. A backslash is written twice: \\\\")
            return {"b": "\b", "t": "\t", "n": "\n", "f": "\f", "r": "\r", "e": "\x1b", '"': '"', "\\": "\\"}[c]
        return re.sub(r"\\(u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)", one, body, flags=re.S)

    def value(self):
        c = self.t[self.i:self.i + 1]
        if c in ('"', "'") and c:
            return self.words()
        if c == "[":
            self.i += 1
            out = []
            while True:
                self.skip(lines=True)
                if self.t.startswith("]", self.i):
                    self.i += 1
                    return out
                out.append(self.value())
                self.skip(lines=True)
                if not self.t.startswith("]", self.i):
                    self.take(",")
        if c == "{":
            self.i += 1
            out = {}
            self.skip()
            while not self.t.startswith("}", self.i):
                self.pair(out)
                self.skip()
                if not self.t.startswith("}", self.i):
                    self.take(",")
                    self.skip()
            self.i += 1
            return out
        m = re.compile(r"[^\s,\]}#]+").match(self.t, self.i)
        word = m[0] if m else ""
        if word in ("true", "false"):
            self.i = m.end()
            return word == "true"
        n = word.replace("_", "")
        if re.fullmatch(r"[+-]?(0|[1-9]\d*)", n):
            self.i = m.end()
            return int(n)
        if re.fullmatch(r"[+-]?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?", n):
            self.i = m.end()
            return float(n)
        if re.fullmatch(r"[+-]?(nan|inf)", word):                                # for TOML these are numbers. Whoever asks for a number has to say no to them
            self.i = m.end()
            return float(word)
        if re.fullmatch(r"\d{4}-\d\d-\d\d", word):
            self.i = m.end()
            return datetime.date.fromisoformat(word)
        self.fail(f"I cannot read {word or self.t[self.i:self.i + 20]!r}. Words stand between \"quotation marks\", numbers stand alone.")

    def pair(self, into):
        names = [self.key()]
        self.skip()
        while self.t.startswith(".", self.i):
            self.i += 1
            self.skip()
            names.append(self.key())
            self.skip()
        self.take("=")
        self.skip()
        v = self.value()
        for n in names[:-1]:
            into = into.setdefault(n, {})
        if not isinstance(into, dict) or names[-1] in into:
            self.fail(f"{names[-1]} stands there twice")
        into[names[-1]] = v

    def page(self):
        top = {}
        here, seen = top, set()
        while True:
            self.skip(lines=True)
            if self.i >= len(self.t):
                return top
            if self.t[self.i] == "[":
                many = self.t.startswith("[[", self.i)
                self.i += 2 if many else 1
                names = []
                while True:
                    self.skip()
                    names.append(self.key())
                    self.skip()
                    if not self.t.startswith(".", self.i):
                        break
                    self.i += 1
                self.take("]]" if many else "]")
                here = top
                for n in names[:-1]:
                    here = here.setdefault(n, {})
                    here = here[-1] if isinstance(here, list) else here
                last = names[-1]
                if many:
                    if not isinstance(here.setdefault(last, []), list):
                        self.fail(f"[{last}] and [[{last}]] do not go together")
                    here[last].append({})
                    here = here[last][-1]
                else:
                    if tuple(names) in seen and not any(isinstance(top.get(n), list) for n in names[:1]):
                        self.fail(f"the part [{'.'.join(names)}] stands there twice")
                    seen.add(tuple(names))
                    here = here.setdefault(last, {})
                    if not isinstance(here, dict):
                        self.fail(f"[{last}] and {last} = ... do not go together")
            else:
                self.pair(here)
            self.skip()
            if self.i < len(self.t) and self.t[self.i] != "\n":
                self.fail(f"there is something behind the end of this line: {self.t[self.i:self.i + 30].splitlines()[:1]}")


def read_text(text, name="the page", own=False):
    try:
        if tomllib and not own:
            return tomllib.loads(text)
        return Reader(text).page()
    except PageError as e:
        raise PageError(f"{name}, {e}") from None
    except ValueError as e:                                                  # tomllib.TOMLDecodeError
        raise PageError(f"{name}: {e}. Words stand between \"quotation marks\", numbers stand alone.") from None


def read(path, own=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        raise PageError(f"There is no {os.path.basename(path)} in {os.path.dirname(os.path.abspath(path))}.") from None
    except UnicodeDecodeError:
        raise PageError(f"{os.path.basename(path)} is not a text in UTF-8.") from None
    return read_text(text, os.path.basename(path), own)


def word(value):
    """a value as it is written on a page"""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(word(v) for v in value) + "]"
    return repr(value)
