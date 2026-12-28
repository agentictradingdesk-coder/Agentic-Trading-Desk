"""Point 4 of lab owner ruling 4: the fast second reading gives the rows and the sha16 of the slow one.

usage: testlab/.venv/bin/python testlab/tools/tidy_drive_paths/proof/same_rows.py [<real file> ...]
The slow way is the code of before the change (the patterns, collect, look_links), put back into a second copy of the tool.
Compared: random text window by window (settings, other sets, written words), one planted file over three windows, every
program of the lab's tools/ folder, and the real files given.
"""
import importlib.util
import os
import random
import re
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TOOL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(TOOL_DIR, "src", "tidy_drive.py")
LAB = os.path.dirname(os.path.dirname(os.path.dirname(TOOL_DIR)))
DRIVE = "${DATA_DRIVE}"
ASKED = [DRIVE + "/volat_lab/look", DRIVE + "/judge_scratch/work_EXTREV", DRIVE + "/release_staging"]
ADDED_TO = re.compile(rb"((?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*)[ \t]*[+:]=")
OTHER_SETS = tuple(re.compile(x) for x in (
    rb"\bfor[ \t]+([^\n=;]{1,200}?)[ \t]+(?:in|of)\b", rb"\bimport\b([^\n]{1,400})", rb"\bas[ \t]+([A-Za-z_]\w*)",
    rb"\bread[ \t]+([^\n;|<]{1,200})", rb"(?:\b(?:def|function)\b[^\n(]{0,100}\(|\blambda\b)([^):]{0,400})",
    rb"(?m)^[ \t]*((?:[\w.]+[ \t]*,[ \t]*)+[\w.]+)[ \t]*=(?!=)"))
WRITTEN = re.compile(rb"(?<![^\s'\"`=:;,()<>|{}\[\]\x00])[^\s'\"`=:;,()<>|{}\[\]\x00]{1,1000}")
PIECES = ["for ", " in ", "of ", "import ", "as ", "read ", "def ", "function ", "lambda ", "f(", ")", ":", "a", "b.c", "x9", "9z",
          ".", ",", ", ", "=", "==", "+=", ":=", " ", "\t", "\n", "\n", ";", "{", "}", "/", "/p/q", "look", "'", '"', "$", "${a:-/q}",
          "export ", "env ", "-x ", "_", "~", "a, b = ", "%" * 1100, "/" + "%" * 990, "d" * 300, "\\", "|", "then ", "\x00", "é"]


def load_tool():
    spec = importlib.util.spec_from_file_location("tidy_drive_compared", SRC)
    if not (spec and spec.loader):
        raise SystemExit(f"cannot load {SRC}")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def slow_tool():
    t = load_tool()

    def collect(self, w):
        for m in t.NAME_SET.finditer(w.buf, w.lo):
            if m.start() >= w.hi:
                break
            text = t.plain_text(w.buf[m.end():m.start() + t.AHEAD])
            name, spaced = m.group(1).decode(), bool(m.group(2) or m.group(3) or m.group(4))
            while True:
                try:
                    got, end = t.right_side(text, spaced, self.code)
                except RecursionError:
                    got, end = [t.MISSING], -1
                self.add(name, got)
                more = t.NEXT_SET.match(text, end) if end >= 0 and not spaced else None
                if not more:
                    break
                name, text = more.group(1), text[more.end():]
        for m in t.DEFAULT_SET.finditer(w.buf, w.lo):
            if m.start() >= w.hi:
                break
            self.add(m.group(1).decode("utf-8", "replace"), [t.shell_word(t.plain_text(m.group(2)))[0]])
        for m in ADDED_TO.finditer(w.buf, w.lo):
            if m.start() >= w.hi:
                break
            self.other.add(m.group(1).decode())
        for pattern in OTHER_SETS:
            for m in pattern.finditer(w.buf, w.lo):
                if m.start() >= w.hi:
                    break
                self.other.update(x.decode() for x in t.WORDS.findall(m.group(1)))

    def written_words(w):
        for m in WRITTEN.finditer(w.buf, w.lo):
            if m.start() >= w.hi:
                break
            if b"/" in m.group():
                yield m.group()

    def look_links(self, w, folders, linked):
        seen = set()
        for raw in written_words(w) if folders else ():
            if raw in seen:
                continue
            seen.add(raw)
            s = t.plain_text(raw)
            for x in [s] if s.startswith("/") else [os.path.join(b, s) for b in self.bases]:
                real = self.finder.leads(x)
                if real and not t.inside(real, self.finder.paths):
                    linked.update(f for f in folders if t.inside(real, [f]))

    t.FileSearch.look_links = look_links
    t.FileSettings.collect = collect
    t.FileSearch.needs_settings = staticmethod(bool)         # collected whenever something waits, as before
    vars(t)["written_words"] = written_words
    return t


def answer(t, fp, root, paths):
    t0 = time.monotonic()
    got = t.search_file(t.PathFinder(paths, [DRIVE]), root, fp, t.CODE_MAX_BYTES, lambda: False)
    return got, time.monotonic() - t0


def random_windows(new, old):
    rng, wrong = random.Random(20261213), 0
    for n in range(20_000):
        buf = "".join(rng.choice(PIECES) for _ in range(rng.randint(1, 60))).encode()
        lo = rng.choice((0, rng.randrange(len(buf))))
        hi = rng.choice((len(buf), rng.randint(lo, len(buf))))
        got = []
        for t in (new, old):
            w, s = t.Window(buf, lo, hi, 0, b"", True), t.FileSettings(n % 2 == 0)
            s.collect(w)
            got.append((s.got, s.other, list(t.written_words(w))))
        if got[0] != got[1]:
            wrong += 1
            if wrong <= 3:
                print(f"DIFFERENT window {n}: {buf[:200]!r} lo {lo} hi {hi}\n  new {str(got[0])[:300]}\n  old {str(got[1])[:300]}")
    print(f"random windows: 20000, different: {wrong}")
    return wrong


def planted(folder):
    fp, rng = os.path.join(folder, "planted.py"), random.Random(7)
    with open(fp, "w", encoding="utf-8") as fh:
        fh.write(f"import os, sys\nBASE = '{DRIVE}/volat_lab'\nROOT, TOP = 1, 2\nfrom x import OTHER as O2\n")
        for k in range(45_000):
            fh.write(f"v{k} = {k}\nif v{k} == 3: print('a/{k % 50}', [1, 2]); w += {rng.random()}\nfor i, j in z: pass\n")
            if k % 1000 == 0:
                fh.write(",".join(str(rng.randrange(10**6)) for _ in range(3000)) + "\n")
        fh.write("Q" * 10_000 + "\n" + "Q" * 5_000 + " += 1\n")        # the slow way takes the square of such a line's length
        fh.write("P = os.path.join(BASE, 'look')\nR = O2 + '/release_staging'\nn = ['look', 'x']\n")
    return fp


def main(real):
    new, old = load_tool(), slow_tool()
    wrong = random_windows(new, old)
    with tempfile.TemporaryDirectory() as t:
        cases = [(planted(t), t)]
        for d, _, fs in os.walk(os.path.join(LAB, "tools")):
            cases += [(os.path.join(d, f), os.path.join(LAB, "tools")) for f in sorted(fs) if f.endswith((".py", ".sh", ".md"))]
        cases += [(fp, os.path.dirname(fp)) for fp in real]
        rows = 0
        for fp, root in cases:
            (a, ta), (b, tb) = answer(new, fp, root, ASKED), answer(old, fp, root, ASKED)
            rows += len(a[0]) if a else 0
            if a != b:
                wrong += 1
                print(f"DIFFERENT {fp}\n  new {a}\n  old {b}")
            if fp in real or root == t:
                print(f"{fp}: {os.path.getsize(fp) / 1e6:.1f} MB, new {ta:.1f} s, old {tb:.1f} s, load {os.getloadavg()}, {a}")
        print(f"files compared: {len(cases)}, rows in them: {rows}; different in all: {wrong}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
