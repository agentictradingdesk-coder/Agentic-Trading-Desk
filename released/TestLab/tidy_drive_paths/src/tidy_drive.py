#!/usr/bin/env python3
"""Tidy on the whole drives: what grew, asks to folder owners, and the one way anything outside the project goes.

usage: python3 tools/tidy_drive.py report                      growth of each drive by folder, with its owner
       python3 tools/tidy_drive.py check <path> [<path> ...]   would the rules let this path go (no yes needed to check)
       python3 tools/tidy_drive.py ask <owner> --why "<text>" [--keep notes] <path> [<path> ...]   an ask for the
         folder's owner; --keep notes: only notes and links would go back, and the code under code_roots is searched
         for readers of each path (card R13, R16); every reader is in ops/tidy/checks/READERS_<UTC>.tsv: READER names
         the folder by its path, UNSURE builds a path that cannot be worked out and may be the folder
         (check and ask also take --paths-from <file>: one absolute path a line, # lines and blank lines skipped)
       python3 tools/tidy_drive.py hold <approved/tidy/YES_*.tsv> [--dry]          moves each yes path into a hold
       python3 tools/tidy_drive.py release [--dry]             each seat's registered release list (team.toml
                                                               [[tidy_drive.release]]) as its yes: a hold, purged without the wait
       python3 tools/tidy_drive.py restore <stamp>             puts a hold back
       python3 tools/tidy_drive.py purge [--dry]               holds older than hold_hours (or with the owner's
                                                               approved/tidy/PURGE_NOW_<yes file>.txt): small files and notes go
                                                               back where they were, the rest is deleted; a row whose yes says
                                                               keep = notes puts back only its notes and links (card R7)
       python3 tools/tidy_drive.py openfiles                   a snapshot of every open file, for a hold inside
                                                               Tidy's sandbox (this command runs outside it)
       python3 tools/tidy_drive.py sandbox <out.json>          for tools/start_agent.sh: Tidy's folders and locks
why: book Part 1, chapter 13 (delete in two steps); card tools/cards/tidy_drive.md.
Settings: team.toml [tidy_drive]. A yes file is written on the owner's side, in approved/tidy/ (no agent can write
there): TSV with the columns path, owner, said_utc, said_by, source, and the optional keep (empty or notes) and
unsure_seen (the READERS file whose UNSURE rows the yes writer has read and settled). The never list and the never words
are refused whatever a yes says.
"""
import csv
import datetime
import fnmatch
import hashlib
import itertools
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time

_REAL = os.path.abspath(__file__)
if os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = os.path.normpath(os.path.join(os.path.dirname(_REAL), os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (os.path.join(os.path.dirname(os.path.dirname(_REAL)), os.path.basename(_REAL))
             if os.path.basename(os.path.dirname(_REAL)) in ("crew", "disk", "data", "research", "models", "trading",
                                                            "screens", "building") else _REAL)
if __name__ == "__main__" and os.path.dirname(_TOOLFILE) not in sys.path:
    sys.path.insert(0, os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
sys.path.insert(0, os.path.join(LAB, "tools"))
OPS = os.path.join(LAB, "ops", "tidy")
OPEN_DIR = os.path.join(OPS, "open")
APPROVED = os.path.join(LAB, "approved", "tidy")
HOLD_PREFIX = "_HOLD_TIDY_"
NOTE_EXT = (".md", ".txt", ".json", ".toml", ".py", ".sh", ".tsv", ".csv", ".yaml", ".yml")
STAMP_RE = re.compile(r"^\d{8}T\d{6}Z$")
# card R16: the code search's defaults when team.toml [tidy_drive] does not set them (code_roots has no default)
CODE_EXT = (".py", ".sh", ".toml", ".json", ".md", ".txt", ".tsv", ".ipynb", ".mjs", ".js", ".yaml", ".yml", ".plist")
CODE_SKIP = ("OPENLOG_V9", "lab_days", "_HOLD_TIDY_*", ".git", ".venv*", "node_modules", "__pycache__", "data", "scratch")
CODE_SEARCH_SECONDS = 90
CODE_SEARCH_WORKERS = 8
CODE_MAX_BYTES = 2_000_000
RECORD_EXT = (".tsv", ".json", ".csv", ".ipynb")     # under a reader_skip_records entry these are disk records
PART_FILES = 200                                     # files one worker takes at a time, and the first ones read here
PART_FOLDERS = 64                                    # folders one worker lists at a time, at most
READERS_SHOWN = 5
KEEP_VALUES = ("", "notes")


class Refused(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def stamp(t=None):
    return (t or now()).strftime("%Y%m%dT%H%M%SZ")


def settings(lab=LAB):
    import tomllib
    with open(os.path.join(lab, "team.toml"), "rb") as fh:
        s = tomllib.load(fh).get("tidy_drive")
    if not s:
        raise SystemExit("tidy_drive: team.toml has no [tidy_drive] section")
    return s


def tokens(path):
    return [t.lower() for t in re.split(r"[^A-Za-z0-9]+", path) if t]


def never_reason(path, s):
    """Why the never list refuses this path, or None. A path is refused when it is a never path, is inside one, or
    holds one; or when one of its name parts starts with a never word (a word with other signs is matched as text)."""
    for n in s.get("never", []):
        n = n.rstrip("/")
        if path == n or path.startswith(n + "/"):
            return f"on the never list ({n})"
        if n.startswith(path + "/"):
            return f"holds a never path ({n})"
    low = path.lower()
    toks = tokens(path)
    for w in s.get("never_words", []):
        wl = w.lower()
        if re.search(r"[^a-z0-9]", wl):
            if wl in low:
                return f"its name holds the never word '{w}'"
        elif any(t.startswith(wl) for t in toks):
            return f"its name holds the never word '{w}'"
    return None


def is_drive_root(path):
    """A mounted drive's own root: /Volumes/<name>."""
    parts = path.split("/")
    return len(parts) == 3 and parts[0] == "" and parts[1] == "Volumes"


def reach_reason(path, s, must_exist=True):
    """Why the reach refuses this path, or None."""
    if not os.path.isabs(path) or os.path.normpath(path) != path:
        return "not a plain absolute path"
    roots = [r.rstrip("/") for r in s.get("reach", [])]
    if path in roots or path in ("/", os.path.expanduser("~")) or is_drive_root(path):
        return "a drive's root or a home folder itself"
    if not any(path.startswith(r + "/") for r in roots):
        return "outside the reach"
    if HOLD_PREFIX in path:
        return "inside a hold (purge or restore handle holds)"
    if must_exist and not os.path.lexists(path):
        return "does not exist"
    if os.path.islink(path):
        return "a link (a link is never followed or removed)"
    if must_exist and os.path.realpath(path) != path:
        return "a folder above it is a link"
    return None


def lsof_view():
    """Every file a running program has open (lsof), and whether that view is whole: lsof must see at least half of this
    user's programs that ps lists, and ps must list at least 30. Inside Tidy's sandbox lsof sees only Tidy's own programs
    and ps is refused, so the view there is never whole."""
    try:
        r = subprocess.run(["lsof", "-n", "-w", "-F", "pn"], capture_output=True, text=True, check=False)
    except OSError as e:
        raise Refused(f"cannot see which files are open (lsof: {e}), so nothing is held") from e
    try:
        ps = subprocess.run(["ps", "-x", "-U", str(os.getuid()), "-o", "pid="], capture_output=True, text=True, check=False)
        mine = len(ps.stdout.split()) if ps.returncode == 0 else 0
    except OSError:                      # refused inside a sandbox: the view cannot be shown whole
        mine = 0
    lines = r.stdout.splitlines()
    pids = {x[1:] for x in lines if x.startswith("p")}
    names = [x[1:] for x in lines if x.startswith("n/")]
    return names, (mine >= 30 and len(pids) >= mine / 2), len(pids), mine


def open_paths(s=None):
    """The open files hold must avoid: lsof's own view when it is whole, else the newest snapshot of
    python3 tools/tidy_drive.py openfiles (which runs outside Tidy's sandbox) if it is fresh; else nothing is held."""
    names, whole, seen, mine = lsof_view()
    if whole:
        if not names:
            raise Refused("cannot see which files are open (lsof gave no file), so nothing is held")
        return names
    ages = (s or {}).get("open_snapshot_seconds", 120)
    snaps = sorted(f for f in (os.listdir(OPEN_DIR) if os.path.isdir(OPEN_DIR) else [])
                   if re.fullmatch(r"OPEN_\d{8}T\d{6}Z\.txt", f))
    if snaps:
        t = datetime.datetime.strptime(snaps[-1][5:-4], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
        age = (now() - t).total_seconds()
        if 0 <= age <= ages:
            with open(os.path.join(OPEN_DIR, snaps[-1])) as fh:
                got = [x.rstrip("\n") for x in fh if x.startswith("/")]
            if got:
                return got
    raise Refused(f"cannot see other programs' open files from here (lsof sees {seen} programs of {mine or 'an unknown number'}): "
                  f"run python3 tools/tidy_drive.py openfiles first (it runs outside the sandbox); a snapshot counts for "
                  f"{ages} s, so nothing is held")


def cmd_openfiles(s):
    """A snapshot of every open file, for a hold run inside Tidy's sandbox. Refused unless lsof's view is whole."""
    names, whole, seen, mine = lsof_view()
    if not whole or not names:
        raise Refused(f"lsof sees {seen} programs of {mine or 'an unknown number'}: not the whole machine, so no snapshot "
                      f"(this command must run outside the sandbox: team.toml's sandbox excludes it)")
    os.makedirs(OPEN_DIR, exist_ok=True)
    st = stamp()
    p = os.path.join(OPEN_DIR, f"OPEN_{st}.txt")
    with open(p, "w") as fh:
        fh.write(f"# lsof at {st}: {seen} programs of this user's {mine}, {len(names)} open files\n")
        fh.writelines(n + "\n" for n in names)
    print(f"openfiles: {len(names)} open files of {seen} programs in {os.path.relpath(p, LAB)}; a hold may use it for "
          f"{s.get('open_snapshot_seconds', 120)} s")
    return 0


def watched_texts(s):
    """The text of every scheduled job and runner job that is waiting or running (the watch_files), and of every keep
    list, register and seat page that may name a folder still in use (named_in; docs/DISK_LESSONS.md L08, L15, L31)."""
    import glob
    out = []
    for pat in s.get("named_in", []):
        for p in sorted(glob.glob(pat)):
            try:
                if os.path.getsize(p) <= 20_000_000:
                    with open(p, errors="replace") as fh:
                        out.append((p, fh.read()))
            except OSError:
                continue
    for root in s.get("watch_files", []):
        if not os.path.isdir(root):
            continue
        for d, dirs, fs in os.walk(root):
            depth = d[len(root):].count("/")
            base = os.path.basename(d)
            dirs[:] = [x for x in dirs if depth < 1 or x in ("IN", "RUN")] if depth < 2 else []
            if root.endswith("LaunchAgents") or base in ("IN", "RUN"):
                for f in fs:
                    if base in ("IN", "RUN") and not f.endswith(".job.sh"):
                        continue                       # a withdrawn or held job file never runs
                    p = os.path.join(d, f)
                    try:
                        with open(p, errors="replace") as fh:
                            out.append((p, fh.read(CODE_MAX_BYTES)))
                    except OSError:
                        continue
    return out


def name_pattern(path):
    """The report's owner guess: the path's full name or its last two names, never a longer name."""
    tail = "/".join(path.rstrip("/").split("/")[-2:])
    return re.escape(path), re.escape(tail)


# what may stand right before a path's own last name in a join form; a shell variable ($WORD/) is tested apart
JOIN_OPENINGS = ("'", '"', "'/", '"/', "}/", "./")
NAME_CHAR = re.compile(r"[A-Za-z0-9_.-]")   # right after a join form: a longer name
LONGER = re.compile(r"[\w.-]")              # right after a full path or its last two names: a longer name
WORD = re.compile(r"[A-Za-z0-9_]*")         # a shell variable's own name


class NameFinder:
    """Card R4, R16: which of the asked paths a text names. It names a path when it holds the full path, its last two
    names, or a join form of its own last name (BASE + '/NAME', f"{BASE}/NAME", $BASE/NAME, ../NAME), never a longer
    name. Each form ends in the last name with a quote or a slash before it, so one pattern finds the places; the look
    ahead uses up only that one sign, so no match hides another."""

    def __init__(self, paths):
        self.by_name = {}                    # last name -> [(path, the parent's own name and a slash)]
        for p in paths:
            parts = p.rstrip("/").split("/")
            self.by_name.setdefault(parts[-1], []).append((p, "/".join(parts[-2:-1] + [""])))
        names = sorted(self.by_name, key=len, reverse=True)
        # the names that end well where the key was found: itself, and a shorter one it starts with ("A B" and "A")
        self.ending = {n: [m for m in names if n.startswith(m) and not NAME_CHAR.match(n, len(m))] for n in names}
        self.places = re.compile("['\"/](?=(" + "|".join(re.escape(n) for n in names) + r")(?![A-Za-z0-9_.-]))")
        # signs a place needs behind it (its own, the longest name, the one after) and before it (a parent or an opening)
        self.behind = 1 + max(map(len, names), default=0)
        self.before = 2 + max((len(parent) for got in self.by_name.values() for _, parent in got), default=0)

    @staticmethod
    def is_joined(text, at):
        """Does a join form's opening end just before at."""
        if text.endswith(JOIN_OPENINGS, 0, at):
            return True
        i = at - 1                           # the slash: is there $WORD before it
        while i > 0 and (text[i - 1] == "_" or (text[i - 1].isascii() and text[i - 1].isalnum())):
            i -= 1
        return 0 < i < at - 1 and text[i - 1] == "$"

    def named_in(self, text, end=None):
        """The paths the text names; with end, only the places before it are judged."""
        out = set()
        for m in self.places.finditer(text):
            if end is not None and m.start() >= end:
                break
            at = m.end()
            joined = self.is_joined(text, at)
            for name in self.ending.get(m.group(1), ()):
                longer = LONGER.match(text, at + len(name))
                for p, parent in self.by_name[name]:
                    # a full path ends in its last two names, so this one test finds both
                    if joined or (not longer and text.endswith(parent, 0, at)):
                        out.add(p)
        return out

    def named_in_file(self, fh, out, late):
        """Adds to out the paths an open code file names, read CODE_MAX_BYTES signs at a time: the same paths as its
        whole text. late() is asked between two pieces; True stops the search there. Returns whether all was searched."""
        text = ""
        while True:
            piece = fh.read(CODE_MAX_BYTES)
            last = len(piece) < CODE_MAX_BYTES
            text += piece
            del piece                        # one window in memory, never two
            if last:
                out.update(self.named_in(text))
                return True
            end = len(text) - self.behind    # a place from here on may be cut, so the next window judges it
            out.update(self.named_in(text, end))
            if late():
                return False
            cut = end - self.before
            if cut > 0:
                # $WORD/NAME has no fixed length: when the cut falls inside a WORD, only its $ is kept
                text = ("$" if self.in_variable(text, cut) else "") + text[cut:]

    @staticmethod
    def in_variable(text, cut):
        """Is the text just before cut $WORD, or a part of it from its $ on. Looks back only as far as the WORD goes."""
        back = 256
        while True:
            start = max(0, cut - back)
            sign = text.rfind("$", start, cut)
            if sign >= 0:
                return WORD.fullmatch(text, sign + 1, cut) is not None
            if start == 0 or not WORD.fullmatch(text, start, cut):
                return False
            back *= 2


def use_reason(path, s, opened=None, texts=None):
    opened = open_paths() if opened is None else opened
    for p in opened:
        if p == path or p.startswith(path + "/"):
            return f"a running program has a file open in it ({p})"
    texts = watched_texts(s) if texts is None else texts
    finder = NameFinder([path])
    for p, t in texts:
        if finder.named_in(t):
            return f"a scheduled job, a runner job, a keep list or a register names it ({p})"
    for p, t in texts:
        kept = keep_row(path, p, t)
        if kept:
            return f"a keep list keeps {kept} ({p})"
    return None


def keep_row(path, list_path, text):
    """The row of a keep list (a crew KEEP_*.tsv, first column) that the path lies inside of, or that lies inside the path; or ""."""
    name = os.path.basename(list_path)
    if not (name.startswith("KEEP_") and name.endswith(".tsv") and "/tidy/" in list_path):
        return ""                            # the older lists outside the crew keep whole roots; they still name a path
    path = path.rstrip("/")
    for line in text.splitlines():
        row = line.split("\t")[0].strip().rstrip("/")
        if row.startswith("/") and (inside(path, [row]) or inside(row, [path])):
            return row
    return ""


def skip_dir(name, skips):
    """A folder never entered by the code search: its name is in code_skip, or starts with an entry ending in *."""
    for k in skips:
        if (k.endswith("*") and name.startswith(k[:-1])) or name == k:
            return True
    return False


def inside(p, paths):
    return any(p == q or p.startswith(q.rstrip("/") + "/") for q in paths)


# ---------- the code search's settings ----------

def absolute_list(s, key):
    """A team.toml [tidy_drive] list of absolute paths; missing means none. Anything else is refused before any search."""
    got = s.get(key, [])
    if not isinstance(got, list) or not all(isinstance(e, str) and e.startswith("/") for e in got):
        raise Refused(f"team.toml [tidy_drive] {key} must be a list of absolute paths")
    return [e.rstrip("/") for e in got if e.rstrip("/")]


def record_entries(s):
    """The record paths whose data files are never readers (reader_skip_records)."""
    return absolute_list(s, "reader_skip_records")


def skip_paths(s):
    """The paths the code search leaves out with all below them (code_skip_paths)."""
    return absolute_list(s, "code_skip_paths")


def worker_count(s):
    """How many copies of this program read the code (code_search_workers); 1 means this one alone."""
    got = s.get("code_search_workers", CODE_SEARCH_WORKERS)
    if not isinstance(got, int) or isinstance(got, bool) or got < 1:
        raise Refused("team.toml [tidy_drive] code_search_workers must be a whole number from 1")
    return got


def is_record(fp, entries):
    """Is file fp one of the records: it, or a folder above it, matches an entry. An entry is matched name by name
    (fnmatchcase on as many names of fp as the entry has), so a * never crosses a slash and a folder entry covers every
    file under it."""
    parts = fp.split("/")
    for e in entries:
        n = e.count("/") + 1
        if len(parts) >= n and fnmatch.fnmatchcase("/".join(parts[:n]), e):
            return True
    return False


# ---------- what a written path says (card R16) ----------
# A written path is kept as a template: plain text in which \0NAME\0 stands for the value of NAME and \0\0 for a value
# that cannot be worked out. A \0 in a code file ends a path, so the two never mix. Once the values are in place, one \0
# is left for each missing value.

MISSING = "\0\0"
NAME_BYTES = frozenset(bytes([b]) for b in range(128) if NAME_CHAR.match(chr(b)))      # right before or after a name: a longer one
BACK = 4096                                  # bytes before a place its written path is read from
AHEAD = 4096                                 # bytes from a place on that are in memory when it is judged
HEAD = 640                                   # bytes that hold a line's first 160 signs
MOST_VALUES = 64
MOST_DEEP = 5
QUOTES = "'\"`"
STOPS = "=:;,(<>|&{[]\0"
JOINS = ("join", "Path", "PurePath", "PosixPath", "PurePosixPath", "resolve")
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")
FIELDS = re.compile(r"\$\{([^{}]*)\}|\$\((?:[^()]|\([^()]*\))*\)|\$(\w+)"
                    r"|\{((?:[^{}]|\{[^{}\s'\"`]*\})*)\}|%(?:\(\w+\))?[sdr]|^~[\w.-]*(?=/|$)")
NO_LIST = re.compile(r"[\s'\"`]")            # a blank or a quote: the braces hold no brace list
NOT_NAMES = re.compile(r"[;&|()<>\[\]]")     # in a brace list: a call or a pattern, whose names are not worked out
WORD_END = re.compile(r"[\s'\"`;&|()<>\0]")
WORD_ON = re.compile(r"(?:\\[ \t]|\$\([^()]*\)|[^\s'\"`;&|()<>\0])*")
SHELL_NAME = re.compile(r"\s*([\w.]+)\s*(?::?[-=].*)?", re.S)
FIELD_NAME = re.compile(r"\s*([\w.]+)\s*(?:![rsa])?(?::.*)?", re.S)
PREFIX = re.compile(r"(?<![\w$./}~-])[rbfuRBFU]{1,2}$")
BEFORE_SLASH = re.compile(r"^(?:[^/\0]*[^\w.~$%*\\/\0)-]|-\w*)(?=/)")     # -I/p, s#/p, @/p: the path starts at its slash
PATH_OBJECT = re.compile(r"(?:(?<![\w./$}~-])[\w.]+|[\])])/$")
SHELL_LIST = re.compile(r"(?:\bfor[ \t]+\w+[ \t]+in[ \t][^\n;()]*|\w=\([^()]*)$")
DOTTED = re.compile(r"[\w.$]*$")
WRITTEN = re.compile(rb"[^\s'\"`=:;,()<>|{}\[\]\x00]{1,1000}")                 # a written word's first bytes
WORD_GOES_ON = re.compile(rb"[^\s'\"`=:;,()<>|{}\[\]\x00]*+")
LIST_JOIN = re.compile(r"(?:(['\"])/\1|\bos\.sep)\s*\.join\s*\(\s*$")


def plain_text(raw):
    """Bytes of a code file as text: bad bytes as the file system's names hold them."""
    return raw.decode("utf-8", "surrogateescape")


def unquoted(text):
    """A quote written with a backslash (a string inside a string) read as the quote."""
    return text.replace('\\"', '"').replace("\\'", "'")


def slashed(path):
    return "/" + os.path.normpath(path).lstrip("/")


def shell_spelling(name):
    """The name as a shell writes it without quotes: a backslash before each sign that needs one."""
    return "".join(c if c.isalnum() or c in "_.-+,@%:" else "\\" + c for c in name)


def field(content, pattern):
    """The template of ${content} or {content}: its name's value, or a missing one."""
    m = pattern.fullmatch(content)
    return f"\0{m.group(1)}\0" if m else MISSING


def brace_lists(word):
    """The shell's brace lists in a word, {a,b} and no ${...}: [(where it opens, where it ends, [its commas]), ...]. One
    with more than MOST_VALUES names counts without its end, which may stand past what is in memory."""
    opened, out, i = [], [], 0
    while i < len(word):
        c = word[i]
        if c == "\\":
            i += 1
        elif c == "{":
            opened.append((i, word[i - 1:i] == "$", []))
        elif c == "," and opened:
            opened[-1][2].append(i)
        elif c == "}" and opened:
            at, value, commas = opened.pop()
            if commas and not value:
                out.append((at, i + 1, commas))
        i += 1
    return out + [(at, len(word), commas) for at, value, commas in opened if len(commas) >= MOST_VALUES and not value]


def list_names(word):
    """The names of a word that is one brace list; [] when the shell's paths are not worked out (a list inside the list, a
    call), None when the word is no such list."""
    lists = brace_lists(word)
    whole = next((x for x in lists if x[0] == 0 and x[1] == len(word)), None)
    if not whole or NO_LIST.search(re.sub(r"\\[ \t]", "", word)):
        return None
    if len(lists) > 1 or NOT_NAMES.search(word):
        return []
    cuts = [0, *whole[2], len(word) - 1]
    return [word[a + 1:b] for a, b in itertools.pairwise(cuts)]


def braced(content):
    """The template of {content}: a brace list stands for each of its names, {name} for the value of name."""
    names = list_names("{" + content + "}")
    if names is None:
        return field(content, FIELD_NAME)
    return "\0{" + content.replace("\0", "") + "}\0" if names else MISSING


def fields(text):
    """A string's text as a template."""
    def put(m):
        if m.group(1) is not None:
            return field(m.group(1), SHELL_NAME)
        if m.group(2) is not None:
            return f"\0{m.group(2)}\0"
        if m.group(3) is None:
            return MISSING
        if "{" in m.group(3) and list_names(m.group()) is None:
            return "{" + fields(m.group(3)) + "}"
        return braced(m.group(3))
    return FIELDS.sub(put, text.replace("\0", ""))


def opener(text, end):
    """Where the bracket that ends just before end was opened, or -1."""
    close = text[end - 1]
    start = {")": "(", "}": "{", "]": "["}[close]
    depth = 0
    for i in range(end - 1, -1, -1):
        if text[i] == close:
            depth += 1
        elif text[i] == start:
            depth -= 1
            if depth == 0:
                return i
    return -1


def split_back(text):
    """The arguments that end at the text's end: (where their open bracket stands or -1, [argument, ...])."""
    args = []
    depth, i, end = 0, len(text), len(text)
    while i > 0:
        c = text[i - 1]
        if c in QUOTES:
            i = text.rfind(c, 0, i - 1)
            if i < 0:
                return -1, []
            continue
        if c in ")]}":
            depth += 1
        elif c in "([{":
            if depth == 0:
                args.append(text[i:end])
                return i - 1, args[::-1]
            depth -= 1
        elif c == "," and depth == 0:
            args.append(text[i:end])
            end = i - 1
        i -= 1
    args.append(text[:end])
    return -1, args[::-1]


def out_of_list(before, after):
    """The text round a name that stands in a brace list, with that name put in the list's place: [(before, after), ...],
    as it is when there is no list. {} stands for a list whose paths are not worked out."""
    at = len(before)
    while at:
        c = before[at - 1]
        call = opener(before, at) if c == ")" else 0
        if call > 0 and before[call - 1] == "$":
            at = call                                        # $(cmd) in the word
        elif WORD_END.match(c) and not (c in " \t" and before[at - 2:at - 1] == "\\"):
            break
        at -= 1
    on = WORD_ON.match(after)
    end = on.end() if on else 0
    name = len(before) - at
    word = before[at:] + "x" + after[:end]                   # x: the name itself
    lists = brace_lists(word)
    mine = [x for x in lists if x[0] < name < x[1] - 1]
    if not mine:
        return [(before, after)]
    outer = min(mine)
    first = word[max(i for x in mine for i in (x[0], *x[2]) if i < name) + 1:name]
    then = word[name + 1:min(i for x in mine for i in (*x[2], x[1] - 1) if i > name)] + word[outer[1]:]
    out = [(before, after)] if first.startswith("/") else []   # code{/p/look,x}: the path may start at its slash
    head = word[:outer[0]]
    inner = any(outer[0] < x[0] < outer[1] for x in lists)
    if inner or math.prod(len(x[2]) + 1 for x in lists if x[0] < name) > MOST_VALUES:
        if "/" not in head + first and not then.startswith("/"):
            return out
        head += "{}"
    return [*out, (before[:at] + head + first, then + after[end:])]


def list_after(before, after):
    """The same for a brace list right after the name (look{,_v2}): (before, after), or None when every name of the list
    makes the last name a longer one."""
    while after.startswith("{"):
        on = WORD_ON.match(after)
        word = after[:on.end()] if on else ""
        end = next((x[1] for x in brace_lists(word) if x[0] == 0), 0)
        names = list_names(word[:end]) if end else None
        if names is None:
            break
        rest = after[end:]
        if not names or len(names) > MOST_VALUES:
            return (before + "{}", rest) if before.endswith("/") else None
        fits = [n + rest for n in names if not LONGER.match(n + rest)]
        if not fits:
            return None
        after = fits[0]
    return before, after


def operand(text):
    """The value that ends at the text's end (a string, a name, a call): (its template, where it starts), or None."""
    text = text.rstrip()
    if not text:
        return None
    c = text[-1]
    if c in QUOTES:
        start = text.rfind(c, 0, len(text) - 1)
        if start < 0:
            return None
        inner = re.sub(r"\\([^\w])", r"\1", text[start + 1:-1])
        m = PREFIX.search(text, 0, start)
        return fields(inner), m.start() if m else start
    if c in ")]":
        at = opener(text, len(text))
        if at < 0:
            return None
        word = DOTTED.search(text, 0, at)
        start = word.start() if word else at
        name = text[start:at]
        if c == ")":
            if not name:
                return expression(text[at + 1:-1]), at
            got = call_base(text[:at], split_back(text[at + 1:-1])[1])
            if got:
                return got[0].rstrip("/"), got[1]
        return MISSING, before_dot(text, start)
    word = DOTTED.search(text)
    if not word or not word.group():
        return None
    start = before_dot(text, word.start())
    return (f"\0{word.group()}\0" if start == word.start() and not word.group().startswith(".") else MISSING), start


def before_dot(text, start):
    """Where a value starts when the text from start on is only its end (a.b(c).d)."""
    if text[start:start + 1] == "." and start and text[start - 1] in ")]" + QUOTES:
        got = operand(text[:start])
        return got[1] if got else start
    return start


def call_base(head, args):
    """The path a call builds from the arguments given: (its template with a slash at its end, where the call starts);
    None when the call (its text up to the bracket is head) builds no path."""
    m = DOTTED.search(head)
    word, start = (m.group(), m.start()) if m else ("", len(head))
    name = word.rpartition(".")[2]
    base = ""
    if name == "joinpath":
        got = operand(head[:-len(".joinpath")])
        base, start = (got[0] + "/", got[1]) if got else (MISSING + "/", start)
    elif name not in JOINS or word == ".join":
        return None
    return base + "".join(expression(a) + "/" for a in args if a.strip()), start


def expression(text):
    """A whole right side as a template: values joined by + or /. Anything else is a missing value."""
    out = ""
    text = text.strip()
    while text:
        got = operand(text)
        if not got:
            return MISSING
        out, text = got[0] + out, text[:got[1]].rstrip()
        if not text:
            return out
        if text[-1] not in "+/":
            return MISSING
        out = ("/" if text[-1] == "/" else "") + out
        text = text[:-1]
    return MISSING


def joined_before(left, cur):
    """What stands before a string, when it is joined to the string: the whole path's template, or None when nothing is."""
    done = False
    while True:
        left = left.rstrip().removesuffix("\\").rstrip()
        if left.endswith("+="):
            return MISSING + cur
        if left.endswith("+") or (left.endswith("/") and not left.endswith("//")):
            got = operand(left[:-1])
            if not got:
                break
            cur = got[0] + ("/" if left[-1] == "/" else "") + cur
            left, done = left[:got[1]], True
        elif left[-1:] in (",", "(", "["):
            at, args = split_back(left[:-1]) if left[-1] == "," else (len(left) - 1, [])
            if at < 0:
                break
            head = left[:at]
            if left[at] == "[":
                m = LIST_JOIN.search(head)
                got = ("".join(expression(a) + "/" for a in args), m.start()) if m else None
            elif left[at] == "(" and not args and not re.search(r"[\w.$\])]$", head):
                got = "", at
            else:
                got = call_base(head, args) if left[at] == "(" else None
            if not got:
                break
            cur, left, done = got[0] + cur, left[:got[1]], done or bool(got[0])
        else:
            break
    return cur if done else None


def read_back(text, i, special):
    """Reads one written word backwards from i: (its template, where it starts). special: the folder's own names above
    the last one that hold a blank or another sign, as written; each is read whole."""
    out, end = "", i
    while i > 0:
        c = text[i - 1]
        if text[i:i + 1] == "/" or (i == end and out.startswith("/")):
            own = next((x for x in special if text.endswith(x[0], 0, i)
                        and not (i > len(x[0]) and LONGER.match(text[i - len(x[0]) - 1]))), None)
            if own:
                out = own[1] + fields(text[i:end]) + out
                i = end = i - len(own[0])
                continue
        if c in QUOTES:
            break
        slash = i > 1 and text[i - 2] == "\\"
        if slash and not c.isalnum() and c != "\0":
            out = c + fields(text[i:end]) + out
            i = end = i - 2
            continue
        if slash and c in "nrt" and text[i:i + 1] == "/":
            break                                        # "\n/p": a new line, then the path
        if c in "})":
            at = opener(text, i)
            sign = text[at - 1] if at > 0 else ""
            if at < 0 or (c == ")" and sign not in ("$", "%")):
                break
            inner = text[at + 1:i - 1]
            value = MISSING if c == ")" else field(inner, SHELL_NAME) if sign == "$" else braced(inner)
            out = value + fields(text[i:end]) + out
            i = end = at - (1 if sign == "$" or c == ")" else 0)
            continue
        if c.isspace() or c in STOPS:
            break
        i -= 1
    return fields(text[i:end]) + out, i


def written_paths(before, after, special):
    """The paths a place may spell, as templates up to the last name (which is left out), and whether the name stands
    alone in quotes or in a shell list."""
    text = unquoted(before)
    cur, i = read_back(text, len(text), special)
    quoted = not cur and text[i - 1:i] in tuple(QUOTES)
    alone = not cur
    out = []
    while i and text[i - 1] in QUOTES:
        if cur.startswith("/"):
            out.append(cur)
        left = text[:i - 1].rstrip(text[i - 1])
        m = PREFIX.search(left)
        if m:
            left = left[:m.start()]
        elif left and (left[-1] in "}/.~*@%-_$" or left[-1].isalnum()
                       or (left[-1] == ")" and left[max(0, opener(left, len(left)) - 1)] == "$")):
            if PATH_OBJECT.search(left):                 # B/"x": a path object's join, or a shell word
                out.append(joined_before(left, cur) or cur)
            more, i = read_back(left, len(left), special)
            cur, text = more + cur, left
            continue
        got = joined_before(left, cur)
        if got is not None:
            return [*out, got], False
        break
    if text[i - 1:i] == "{":
        cur = re.sub(r"^\w+-(?=/)", "", cur)             # ${B-/p}
    cur = BEFORE_SLASH.sub("", cur)
    if i and text[i - 1].isspace() and not cur.startswith("/"):
        line = text[text.rfind("\n") + 1:]               # a quoted path whose folders hold a blank
        part = line[max(line.rfind(q) for q in QUOTES) + 1:]
        if part.startswith("/") and part != line:
            out.append(fields(part))
    if cur or after.startswith(("/", "\\/")):
        return [*out, cur], False
    if quoted:
        return out, after[:1] in tuple(QUOTES)
    listed = alone and (not after or after[0].isspace() or after[0] in ";)") and SHELL_LIST.search(text)
    return out, bool(listed)


# ---------- the plain settings of a file ----------

NAME_SET = re.compile(rb"(?m)(?:^|[;&|{]|\b(?:then|do|else|export|local|readonly|declare|typeset|const|let|var|env)\b(?:[ \t]+-\w+)*)"
                      rb"[ \t]*((?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*)([ \t]*:[^=\n]{1,60})?([ \t]*)=(?![=~])([ \t]*)")
NEXT_SET = re.compile(r"[ \t]+([A-Za-z_]\w*)=(?!=)")
DEFAULT_SET = re.compile(rb"\$\{(\w+):?[-=]([^{}\n]{0,1000})\}")
ADDED_TO = re.compile(rb"[+:]=")             # after a name: it gets more than its plain value
NAME_SIGNS = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_."
SOME_SET = re.compile(rb"[ \t]*((?:[\w.]++[ \t]*+,[ \t]*+)+[\w.]++)[ \t]*+=(?!=)")       # a, b = : at a line's start
# a name that also gets its value in a way that is not plain: the words of the group. Each pattern starts with its plain
# word, so that the text between two such words is passed over fast; the patterns of one row take turns in the text
OTHER_SETS = tuple(tuple(re.compile(x) for x in row) for row in (
    (rb"for(?<=\bfor)[ \t]+([^\n=;]{1,200}?)[ \t]+(?:in|of)\b",), (rb"import(?<=\bimport)\b([^\n]{1,400})",),
    (rb"as(?<=\bas)[ \t]+([A-Za-z_]\w*)",), (rb"read(?<=\bread)[ \t]+([^\n;|<]{1,200})",),
    (rb"def(?<=\bdef)\b[^\n(]{0,100}\(([^):]{0,400})", rb"function(?<=\bfunction)\b[^\n(]{0,100}\(([^):]{0,400})",
     rb"lambda(?<=\blambda)\b([^):]{0,400})")))
SHELL_PART = re.compile(r"\"((?:[^\"\\]|\\.)*)\"|'([^']*)'|(\$\((?:[^()]|\([^()]*\))*\)|\$\{[^{}]*\})|\\(.)|([^\s;&|()<>'\"`\\]+)",
                        re.S)
STRING_GOES_ON = re.compile(r"(['\"])(?:(?!\1)[^\n])*\1\s*[+%.]")
WORDS = re.compile(rb"[A-Za-z_]\w*")


def shell_word(text):
    """The shell word at the text's start: (its template, where it ends)."""
    out, i = "", 0
    while True:
        m = SHELL_PART.match(text, i)
        if not m:
            break
        double, single, cmd, sign, plain = m.groups()
        out += (single if single is not None else sign if sign is not None
                else fields(re.sub(r"\\([^\w])", r"\1", double) if double is not None else (cmd or plain)))
        i = m.end()
    return (MISSING if text[i:i + 1] in ("(", "`") else out), i


def statement(text):
    """The text up to the end of its statement: a new line, ; or # outside brackets and strings."""
    depth, i = 0, 0
    while i < len(text):
        c = text[i]
        if c in QUOTES:
            at = text.find(c, i + 1)
            if at < 0:
                break
            i = at
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                break
            depth -= 1
        elif depth == 0 and c in "\n;#":
            break
        i += 1
    return text[:i].strip().rstrip(",")


def right_side(text, spaced, code):
    """The templates a setting's right side gives, and where a shell word ends (-1: it is no shell word)."""
    first = text[:1]
    if first == "`" and not spaced:
        return [MISSING], -1
    string = first in ("'", '"') and not STRING_GOES_ON.match(text)
    if first in ("/", "$", "~", ".") or string or not (spaced or code):
        got, end = shell_word(text)
        rest = text[end:].lstrip(" \t")
        if (spaced or code) and first not in ("$",) and rest[:1] not in ("", "\n", "\r", ";", "#", ",", ")", "}", "&", "|"):
            return [got, MISSING], end                   # "/p" if x else y
        return [got], end
    return [expression(unquoted(statement(text)))], -1


def in_turn(patterns, w):
    """The matches of a window as one pattern with these as its choices gives them: the first one, then on from its end."""
    coming = [(p, p.search(w.buf, w.lo)) for p in patterns]
    while True:
        got = min((m for _, m in coming if m and m.start() < w.hi), key=re.Match.start, default=None)
        if not got:
            return
        yield got
        coming = [(p, p.search(w.buf, got.end()) if m and m.start() < got.end() else m) for p, m in coming]


def lines_with_set(w):
    """Where each line of a window that holds a = starts and ends; only such a line can set a name."""
    at = w.buf.find(b"=", w.lo)
    while at >= 0:
        start, end = max(w.lo, w.buf.rfind(b"\n", w.lo, at) + 1), w.buf.find(b"\n", at)
        if start >= w.hi:
            return
        end = end if end >= 0 else len(w.buf)
        yield start, end
        at = w.buf.find(b"=", end)


def name_before(buf, lo, end):
    """The name (a.b.c) that ends at a place, with blanks between: (the name, where it starts), or None."""
    size = 256
    while True:
        cut = max(lo, end - size)
        left = buf[cut:end].rstrip(b" \t")
        above = len(left.rstrip(NAME_SIGNS))
        if above or cut == lo:
            break
        size *= 8
    out = []
    for part in reversed(left[above:].split(b".")):
        name = part.lstrip(b"0123456789")
        if name:
            out.append(name)
        if not name or len(name) < len(part):
            break
    got = b".".join(reversed(out))
    return (got, cut + len(left) - len(got)) if got else None


class FileSettings:
    """The plain settings of one file, found window by window, and the values they give a name."""

    def __init__(self, code):
        self.code = code                     # a Python or JavaScript file: a bare word on the right side is a name
        self.got = {}                        # name -> {template: None}
        self.other = set()                   # names that also get a value in a way that is not plain
        self.known = {}

    def add(self, name, templates):
        mine = self.got.setdefault(name, {})
        for t in templates:
            if len(mine) > MOST_VALUES:
                self.other.add(name)
                return
            mine[t] = None

    def collect(self, w):
        for start, end in lines_with_set(w):
            self.collect_line(w, start, end)
        for m in DEFAULT_SET.finditer(w.buf, w.lo):
            if m.start() >= w.hi:
                break
            self.add(m.group(1).decode("utf-8", "replace"), [shell_word(plain_text(m.group(2)))[0]])
        for row in OTHER_SETS:
            for m in in_turn(row, w):
                self.other.update(x.decode() for x in WORDS.findall(m.group(1)))

    def collect_line(self, w, start, stop):
        for m in NAME_SET.finditer(w.buf, start, stop):
            if m.start() >= w.hi:
                break
            text = plain_text(w.buf[m.end():m.start() + AHEAD])
            name, spaced = m.group(1).decode(), bool(m.group(2) or m.group(3) or m.group(4))
            while True:
                try:
                    got, end = right_side(text, spaced, self.code)
                except RecursionError:
                    got, end = [MISSING], -1
                self.add(name, got)
                more = NEXT_SET.match(text, end) if end >= 0 and not spaced else None
                if not more:
                    break
                name, text = more.group(1), text[more.end():]
        for m in ADDED_TO.finditer(w.buf, start, stop):
            got = name_before(w.buf, start, m.start())
            if got and got[1] < w.hi:
                self.other.add(got[0].decode())
        m = SOME_SET.match(w.buf, start, stop) if not start or w.buf[start - 1] == 10 else None      # 10: a new line
        if m:
            self.other.update(x.decode() for x in WORDS.findall(m.group(1)))

    def values(self, name, deep):
        """Every value of a name, a \\0 in it for what is missing."""
        if not name or deep > MOST_DEEP:
            return ["\0"]
        if name[0] == "{":                                   # a brace list: each of its names
            names = list_names(name) or []
            got = [x for n in names for x in self.expand(fields(re.sub(r"\\([^\w])", r"\1", n)), deep)]
            return got if 0 < len(got) <= MOST_VALUES else ["\0"]
        key = name, deep
        if key not in self.known:
            out = {}
            for t in self.got.get(name, ()):
                out.update(dict.fromkeys(self.expand(t, deep + 1)))
                if len(out) > MOST_VALUES:
                    break
            if not out or name in self.other:
                out["\0"] = None
            self.known[key] = list(out) if len(out) <= MOST_VALUES else ["\0"]
        return self.known[key]

    def expand(self, template, deep=1):
        """The template with each value put in place: every path it may be."""
        parts = template.split("\0")
        out = [parts[0]]
        for i in range(1, len(parts)):
            more = self.values(parts[i], deep) if i % 2 else [parts[i]]
            out = [a + b for a in out for b in more]
            if len(out) > MOST_VALUES:
                return [parts[0] + "\0" + parts[-1]]
        return out


# ---------- one file ----------

class Late(Exception):
    """The time limit passed while a file was read."""


class Window:
    """The bytes of a file held at once; the places from lo to hi are this window's to judge."""

    def __init__(self, buf, lo, hi, lines, head, last):
        self.buf, self.lo, self.hi = buf, lo, hi
        self.lines, self.head = lines, head  # new lines before buf; the start of the line buf starts in, "" = buf's own
        self.whole = last and lo == 0        # buf is the whole file

    def line_at(self, at):
        """The line number of a place and the line's first 160 signs."""
        start = self.buf.rfind(b"\n", 0, at) + 1
        raw = self.buf[start:start + HEAD] if start or not self.head else self.head
        text = raw.split(b"\n", 1)[0].decode("utf-8", "replace")[:160]
        return self.lines + self.buf.count(b"\n", 0, at) + 1, CONTROL.sub(" ", text)


def windows(fh, size, late):
    """An open file from its start, size bytes at a time. Each place is in one window's lo to hi, with the same BACK bytes
    before it and AHEAD bytes from it on as in the whole file. Late is raised between two windows past the limit."""
    buf, lo, lines, head = b"", 0, 0, b""
    while True:
        piece = fh.read(size)
        last = len(piece) < size
        buf += piece
        del piece
        hi = len(buf) if last else max(lo, len(buf) - AHEAD)
        if last or hi > lo:
            yield Window(buf, lo, hi, lines, head, last)
        if last:
            return
        if late():
            raise Late
        cut = max(0, hi - BACK)
        if cut:
            start = buf.rfind(b"\n", 0, cut) + 1
            if start or not head:
                head = buf[start:start + HEAD]
            lines += buf.count(b"\n", 0, cut)
            buf = buf[cut:]
        lo = hi - cut


def written_words(w):
    """The written words of a window that hold a slash, the first 1,000 bytes of each, found from slash to slash."""
    at = w.buf.find(b"/", w.lo)
    while at >= 0:
        back = WRITTEN.match(w.buf[max(0, at - 1000):at][::-1])
        start = at - (back.end() if back else 0)
        if start >= w.hi:
            return
        if at - start < 1000 and start >= w.lo:              # else the word's own first bytes hold no slash, or it is
            word = WRITTEN.match(w.buf, start)               # the window's before this one
            if word:
                yield word.group()
        on = WORD_GOES_ON.match(w.buf, at)
        at = w.buf.find(b"/", on.end() if on else at + 1)


class PathFinder:
    """Card R16: which asked folders a code file names by their path, and which it may name by a path it builds. Holds
    what is the same for every file of a search."""

    def __init__(self, paths, reach):
        self.paths = list(paths)
        self.reach = list(reach)
        self.patterns = {}
        self.special = {}
        self.links = {}

    def places_of(self, paths):
        """[(last name as bytes, [path, ...])], each name in its plain and its shell spelling."""
        key = tuple(paths)
        if key not in self.patterns:
            got = {}
            for p in paths:
                name = os.path.basename(p)
                for x in dict.fromkeys((name, shell_spelling(name))):
                    got.setdefault(os.fsencode(x), []).append(p)
                self.special[p] = [(x, n) for n in p.split("/")[1:-1] if not re.fullmatch(r"[\w.@%+-]+", n)
                                   for x in (shell_spelling(n), n)]
            if len(self.patterns) > 10_000:
                self.patterns.clear()
            self.patterns[key] = list(got.items())
        return self.patterns[key]

    def leads(self, path):
        """Where a written path really leads when its links are followed as it is written; "" when nothing is there."""
        if path not in self.links:
            if len(self.links) > 50_000:
                self.links.clear()
            self.links[path] = os.path.realpath(path) if os.path.exists(path) else ""
        return self.links[path]

    def may_be(self, s, p):
        """Do the written names round the missing values fit the folder's own."""
        tail = s[s.rfind("\0") + 1:]
        if tail.startswith("/"):
            tail = slashed(tail)
        else:
            tail = os.path.normpath(tail)
            while tail.startswith("../"):
                tail = tail[3:]
        if not p.endswith(tail):
            return False
        if not s.startswith("/"):
            return True
        head = s[:s.find("\0")]
        folder = head.endswith("/") and head.strip("/")
        if p.startswith(slashed(head) + ("/" if folder else "")):
            return True
        real = self.leads(head) if folder else ""
        return bool(real) and p.startswith(real + "/")


class FileSearch:
    """One code file: the places found, what still waits for the file's settings or for its mention of another folder."""

    def __init__(self, finder, fp, root):
        self.finder = finder
        self.asked = [p for p in finder.paths if not inside(fp, [p])]
        self.hits = {}                       # path -> (line, text) of its first sure READER place
        self.waits = {}                      # (path, kind of wait, template or folder) -> (line, text)
        self.named = {"/": True}             # folder -> does the file name it
        self.settings = FileSettings(fp.lower().endswith((".py", ".ipynb", ".js", ".mjs")))
        self.collected = False               # the settings were read from the whole file
        self.sha = hashlib.sha256()
        self.bases = []
        d = os.path.dirname(fp)
        while True:
            self.bases.append(d)
            if d == root or d == os.path.dirname(d):
                break
            d = os.path.dirname(d)
        self.bases += finder.reach

    def gives(self, s, p):
        """Does this path, with nothing missing in it, give the folder: from the top, or from a folder it may start in."""
        for t in [s] if s.startswith("/") else [os.path.join(b, s) for b in self.bases]:
            if slashed(t) == p or self.finder.leads(t) == p:
                return True
        return False

    @staticmethod
    def start_of(s, p):
        """The folder a relative path must be run from to give p, or ""."""
        if s.startswith("/"):
            return ""
        t = os.path.normpath(s)
        while t.startswith("../"):
            t = t[3:]
        return (p[:-len(t) - 1] or "/") if p.endswith("/" + t) else ""

    def look(self, w, paths, hits, waits, parents=False):
        """Judges a window's places of the paths. parents: the paths are folders whose mention is looked for, and a
        written path that goes on into an asked folder does not count."""
        for name, owners in self.finder.places_of(paths):
            live = [p for p in owners if p not in hits]
            here, at = -1, w.buf.find(name, w.lo) if live else -1
            while live and 0 <= at < w.hi:
                here, at = at, w.buf.find(name, at + 1)
                if w.buf[here + len(name):here + len(name) + 1] in NAME_BYTES or (here and w.buf[here - 1:here] in NAME_BYTES):
                    continue
                before = plain_text(w.buf[max(0, here - BACK):here])
                after = plain_text(w.buf[here + len(name):here + AHEAD])
                listed = [(before, after)]
                if after.startswith("{") or "{" in before:
                    listed = [x for x in itertools.starmap(list_after, out_of_list(before, after)) if x]
                for left, right in listed:
                    if LONGER.match(left[-1:]) or LONGER.match(right):
                        continue
                    for p in live:
                        if not (parents and self.goes_on(right, p)):
                            self.judge_place(w, here, p, written_place(left, right, self.finder.special[p]), hits, waits, parents)
                    live = [p for p in live if p not in hits]

    def look_links(self, w, folders, linked):
        """Adds to linked the folders a written path of this window leads into through a link, whatever the link's own
        name is. A path that leads into an asked folder does not count."""
        seen = set()
        for raw in written_words(w) if folders else ():
            if raw in seen:
                continue
            seen.add(raw)
            t = plain_text(raw)
            first = t.partition("/")[0]                      # where its first name is missing, the whole path is
            for x in [t] if not first else [os.path.join(b, t) for b in self.bases if self.finder.leads(os.path.join(b, first))]:
                real = self.finder.leads(x)
                if real and not inside(real, self.finder.paths):
                    linked.update(f for f in folders if inside(real, [f]))

    def goes_on(self, after, folder):
        """Does the written path go on from the folder into an asked one."""
        rest = re.sub(r"^['\"]\s*[,/]\s*[rbfu]?['\"]", "/", re.sub(r"\\([^\w])", r"\1", after[:1100]))
        for q in self.finder.paths:
            more = q[len(folder):]
            if inside(q, [folder]) and more and rest.startswith(more) and not LONGER.match(rest[len(more):]):
                return True
        return False

    def judge_place(self, w, here, p, spelled, hits, waits, parents):
        templates, alone = spelled
        name = os.path.basename(p)
        wait = [(p, "alone", os.path.dirname(p))] if alone and not parents else []
        for t in templates:
            s = t + name
            if "\0" in s:
                wait.append((p, "built", s))
            elif self.gives(s, p):
                hits[p] = w.line_at(here)
                return
            elif not parents and self.start_of(s, p):
                wait.append((p, "from", self.start_of(s, p)))
        for key in wait:
            if key not in waits:
                waits[key] = w.line_at(here)

    def judge_built(self, template, p):
        """(READER, UNSURE or "", the folders its relative values must be run from)."""
        kind, starts = "", []
        for s in dict.fromkeys(self.settings.expand(template)):
            if "\0" in s:
                kind = "UNSURE" if kind or self.finder.may_be(s, p) else ""
            elif self.gives(s, p):
                return "READER", []
            elif self.start_of(s, p):
                starts.append(self.start_of(s, p))
        return kind, starts

    @staticmethod
    def needs_settings(waits):
        """Does a waiting template hold a name, whose value the file's settings give."""
        return any(how == "built" and any(t.split("\0")[1::2]) for _, how, t in waits)

    def go_through(self, again, folders, first):
        """The file once more: its sum and settings the first time, and whether it names the folders."""
        hits, waits, linked = {}, {}, set()
        names = first and self.needs_settings(self.waits)
        for w in again():
            if first:
                self.sha.update(w.buf if w.whole else w.buf[w.lo:w.hi])
                if names:
                    self.settings.collect(w)
                    self.collected = True
            if folders:
                self.look(w, folders, hits, waits, parents=True)
                self.look_links(w, [f for f in folders if f not in hits and f not in linked], linked)
        if not self.collected and self.needs_settings(waits):
            for w in again():
                self.settings.collect(w)
            self.collected = True
        for f in folders:
            self.named[f] = f in hits or f in linked or any(q == f and self.judge_built(t, f)[0] for q, _, t in waits)

    def rows(self, again):
        """[[path, kind, line, text], ...]: the first line of the strongest kind, for each path the file may name."""
        folders = sorted({x for _, how, x in self.waits if how != "built"} - {"/"})
        self.go_through(again, folders, True)
        built = {key: self.judge_built(key[2], key[0]) for key in self.waits if key[1] == "built"}
        more = sorted({f for _, starts in built.values() for f in starts} - set(self.named))
        if more:
            self.go_through(again, more, False)
        sure, unsure = {p: [x] for p, x in self.hits.items()}, {}
        for key, where in self.waits.items():
            kind, starts = built[key] if key[1] == "built" else ("", [key[2]])
            if kind == "READER":
                sure.setdefault(key[0], []).append(where)
            elif kind or any(self.named[f] for f in starts):
                unsure.setdefault(key[0], []).append(where)
        out = []
        for p in self.asked:
            got = sure.get(p) or unsure.get(p)
            if got:
                out.append([p, "READER" if p in sure else "UNSURE", *min(got)])
        return out


def written_place(before, after, special):
    """written_paths; brackets nested past what Python can follow make a path that cannot be worked out."""
    try:
        return written_paths(before, unquoted(after), special)
    except RecursionError:
        return [MISSING], False


def search_file(finder, root, fp, size, late):
    """One code file's answer: [[[path, kind, line, text], ...], sha16, error or "", the limit passed]; None when it is no
    regular file. After an error or the limit only the READER rows found before it are given, with no sha16."""
    one = FileSearch(finder, fp, root)
    try:
        if not stat.S_ISREG(os.lstat(fp).st_mode):
            return None
        with open(fp, "rb") as fh:
            was = os.fstat(fh.fileno())
            w = None
            for w in windows(fh, size, late):
                one.look(w, one.asked, one.hits, one.waits)
            if not (one.hits or one.waits):
                return [[], "", "", False]

            def again():
                if w and w.whole:
                    return [w]
                fh.seek(0)
                return windows(fh, size, late)

            rows = one.rows(again)
            is_now = os.fstat(fh.fileno())
            if (was.st_size, was.st_mtime_ns, was.st_ctime_ns) == (is_now.st_size, is_now.st_mtime_ns, is_now.st_ctime_ns):
                return [rows, one.sha.hexdigest()[:16], "", False]
            error, stopped = "changed while it was read", False
    except Late:
        error, stopped = "", True
    except OSError as e:
        error, stopped = e.strerror or str(e), False
    return [[[p, "READER", *x] for p, x in one.hits.items()], "", error, stopped]


# ---------- the whole search ----------

class Named(str):
    """A reader file of a path: its name as text, with what the READERS file says about it."""
    kind: str = "READER"
    line: int | str = ""
    text: str = ""
    sha16: str = ""


class CodeWalk:
    """The code files under the roots, one walk, given out one at a time: (root, file)."""

    def __init__(self, roots, s, paths, late):
        self.roots, self.paths, self.late = roots, paths, late
        self.exts = tuple(str(x).lower() for x in s.get("code_ext", CODE_EXT))
        self.skips = [str(x) for x in s.get("code_skip", CODE_SKIP)]
        self.left_out = skip_paths(s)
        self.entries = record_entries(s)
        self.records = 0                     # record files not opened
        self.errors = []                     # roots or folders not read
        self.stopped = False                 # the time limit passed
        self.here = []                       # what code_files has not given out yet: files of the folder it is in (last first),
        self.ahead = {}                      # folders of this root it has met and not entered -> the root,
        self.later = []                      # and the roots after this one

    def facts(self):
        """The settings a worker needs to list a folder as this walk does."""
        return {"code_ext": list(self.exts), "code_skip": self.skips, "code_skip_paths": self.left_out,
                "reader_skip_records": self.entries}

    def onerror(self, e):
        self.errors.append(f"cannot read {e.filename}: {e.strerror}")

    def never_entered(self, p):
        return all(inside(p, [q]) for q in self.paths) or inside(p, self.left_out)

    def readable(self, root):
        if not os.path.isdir(root):
            self.errors.append(f"cannot read {root}: no such folder")
            return False
        try:
            os.listdir(root)
        except OSError as e:
            self.errors.append(f"cannot read {root}: {e.strerror}")
            return False
        return True

    def keep(self, root, d, dirs, fs):
        """One folder of the walk: takes out of dirs what is never entered, and gives the code files among fs."""
        dirs[:] = [x for x in dirs if not skip_dir(x, self.skips) and not self.never_entered(os.path.join(d, x))]
        out = []
        for f in fs:
            if not f.lower().endswith(self.exts):
                continue
            fp = os.path.join(d, f)
            if fp in self.left_out:
                continue
            if self.entries and f.lower().endswith(RECORD_EXT) and is_record(fp, self.entries):
                self.records += 1
                continue
            out.append((root, fp))
        return out

    def code_files(self):
        for i, root in enumerate(self.roots):
            self.ahead, self.later = {}, self.roots[i + 1:]
            if not self.readable(root):
                return
            if self.never_entered(root):
                continue
            for d, dirs, fs in os.walk(root, onerror=self.onerror, followlinks=False):
                if self.late():
                    self.stopped = True
                    return
                self.ahead.pop(d, None)
                self.here = self.keep(root, d, dirs, fs)[::-1]
                self.ahead.update((os.path.join(d, x), root) for x in dirs)
                while self.here:
                    yield self.here.pop()
            if self.errors:
                return

    def hand_over(self):
        """What code_files has not given out: (its files, the folders to list), each with its root. The walk ends here."""
        files, self.here = self.here, []
        folders = [(root, d) for d, root in self.ahead.items() if not os.path.islink(d)]
        for root in self.later:
            if not self.readable(root):
                break
            if not self.never_entered(root):
                folders.append((root, root))
        return files, folders

    def list_folder(self, root, top):
        """One folder alone, as code_files goes through it: (the folders to list next, its code files)."""
        for d, dirs, fs in os.walk(top, onerror=self.onerror, followlinks=False):
            files = self.keep(root, d, dirs, fs)
            below = [os.path.join(d, x) for x in dirs]
            return [(root, x) for x in below if not os.path.islink(x)], files
        return [], []


class WalkShare:
    """What is left of a walk, shared by the workers' threads: parts of files to read, and folders to list. Listing goes
    to the workers too, as one process alone lists a slow drive far more slowly than eight read it."""

    def __init__(self, walk, files, folders, workers):
        self.walk, self.files, self.folders, self.workers = walk, files, folders, workers
        self.listing = 0                     # parts of folders given out and not answered yet
        self.stopped = False
        self.turn = threading.Condition()

    def take(self):
        """The next part: a list of files, {"folders": [...]}, or None when nothing is left. A folder that could not be
        read makes every path UNKNOWN, so nothing more is given out after one."""
        with self.turn:
            while not (self.stopped or self.walk.errors):
                if len(self.files) >= PART_FILES or (self.files and not self.folders):
                    part, self.files = self.files[-PART_FILES:], self.files[:-PART_FILES]
                    return part
                if self.folders:
                    n = min(PART_FOLDERS, max(1, len(self.folders) // self.workers))
                    part, self.folders = self.folders[-n:], self.folders[:-n]
                    self.listing += 1
                    return {"folders": part}
                if not self.listing:
                    break
                self.turn.wait()
            return None

    def listed(self, got):
        """A worker's answer to a part of folders."""
        with self.turn:
            self.files += [tuple(x) for x in got["files"]]
            self.folders += [tuple(x) for x in got["folders"]]
            self.walk.records += got["records"]
            self.walk.errors += got["errors"]
            self.listing -= 1
            self.turn.notify_all()

    def give_back(self, part):
        """A part of folders whose worker ended: another one lists them."""
        with self.turn:
            self.folders += part["folders"]
            self.listing -= 1
            self.turn.notify_all()

    def stop(self):
        with self.turn:
            self.stopped = True
            self.turn.notify_all()

    def rest(self):
        """Every file not given out, once no worker is left; the folders are listed here."""
        while self.folders and not self.walk.errors:
            if self.walk.late():
                self.walk.stopped = True
                break
            more, files = self.walk.list_folder(*self.folders.pop())
            self.folders += more
            self.files += files
        return self.files


class SearchAnswers:
    """What the files read so far say, from this process and from the workers."""

    def __init__(self, paths):
        self.readers = {p: {} for p in paths}                # path -> {file: Named}
        self.own_read = dict.fromkeys(paths, 0)              # files read inside the path: never its readers
        self.unread = {}                                     # code file not read -> its error
        self.n_read = 0
        self.lock = threading.Lock()

    def add(self, fp, answer):
        """One file's answer; returns whether the time limit passed in it."""
        if answer is None:
            return False
        rows, sha, error, stopped = answer
        with self.lock:
            for p, kind, line, text in rows:
                r = Named(fp)
                r.kind, r.line, r.text, r.sha16 = kind, line, text, sha
                if kind == "READER" or fp not in self.readers[p]:
                    self.readers[p][fp] = r
            if error:
                self.unread.setdefault(fp, error)
            elif not stopped:
                self.n_read += 1
                for p in self.own_read:
                    self.own_read[p] += inside(fp, [p])
        return stopped

    def lose(self, part, why):
        with self.lock:
            for _, fp in part:
                self.unread.setdefault(fp, why)

    def files_of(self, p):
        """The path's readers: its READER files, sorted, then its UNSURE ones."""
        got = self.readers[p]
        return sorted(got.values(), key=lambda r: (r.kind != "READER", str(r)))


def cmd_search_worker():
    """One worker of the code search (started by run_worker only): the search's facts on the first line of stdin, then
    one line of files or of folders at a time, answered by one line on stdout. Ends when stdin closes."""
    first = sys.stdin.readline()
    if not first:
        return 0
    facts = json.loads(first)
    finder = PathFinder(facts["paths"], facts["reach"])
    for line in sys.stdin:
        part = json.loads(line)
        if isinstance(part, dict):
            answer = list_part(part["folders"], facts)
        else:
            answer = [search_file(finder, root, fp, facts["size"], lambda: False) for root, fp in part]
        sys.stdout.write(json.dumps(answer) + "\n")
        sys.stdout.flush()
    return 0


def list_part(folders, facts):
    """A worker's answer to a part of folders: what WalkShare.listed takes."""
    walk = CodeWalk([], facts["walk"], facts["paths"], lambda: False)
    below, files = [], []
    for root, d in folders:
        more, got = walk.list_folder(root, d)
        below += more
        files += got
    return {"folders": below, "files": files, "records": walk.records, "errors": walk.errors}


def run_worker(facts, share, answers, procs):
    """One worker and its thread: gives it part after part until the walk ends or the share is stopped. The files of a
    part it did not answer are not read, never searched; its folders go back to the share."""
    try:
        proc = subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), "search-worker"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    except OSError:
        return                                               # it took no file: the others, or nobody, read them
    procs.append(proc)
    part = None
    try:
        if not (proc.stdin and proc.stdout):
            return
        proc.stdin.write(json.dumps(facts) + "\n")
        proc.stdin.flush()
        while True:
            part = share.take()
            if not part:
                break
            proc.stdin.write(json.dumps(part) + "\n")
            proc.stdin.flush()
            got = json.loads(proc.stdout.readline())
            if isinstance(part, dict):
                share.listed(got)
            elif len(got) != len(part):
                break
            else:
                for (_, fp), answer in zip(part, got, strict=True):
                    answers.add(fp, answer)
            part = None
    except (OSError, ValueError):                            # it ended, or its answer is no JSON: part is not read
        pass
    finally:
        code = end_worker(proc)
        if isinstance(part, dict):
            share.give_back(part)
        elif part and not share.stopped:
            answers.lose(part, f"worker ended, exit {code}")


def end_worker(proc):
    """Closes a worker's stdin, which ends it; kills it when it stays. Returns its exit code."""
    try:
        proc.stdin.close()
    except OSError:                                          # what was left to send has no reader any more
        pass
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
    proc.stdout.close()
    return proc.returncode


def search_with_workers(n, share, finder, answers, seconds_left):
    """Lists and reads what is left of the walk with n workers. Returns whether the time limit passed first."""
    procs = []
    facts = {"paths": finder.paths, "reach": finder.reach, "size": CODE_MAX_BYTES, "walk": share.walk.facts()}
    threads = [threading.Thread(target=run_worker, args=(facts, share, answers, procs), daemon=True) for _ in range(n)]
    try:
        for t in threads:
            t.start()
        for t in threads:
            t.join(max(0.0, seconds_left()))
        passed = any(t.is_alive() for t in threads)
    finally:
        share.stop()
        for p in list(procs):
            if p.poll() is None:
                p.kill()
        for t in threads:
            if t.ident:
                t.join()
    if not passed and not share.walk.errors:
        answers.lose(share.rest(), "no search worker left")
    return passed


def why_unknown(has_reader, read_outside, walk_err, passed, unread):
    """Why the search could not answer for one path, or "" when it could: the first reason that fits. walk_err: the
    roots or folders not read; passed: the time limit's words, or ""; unread: {code file not read: its error}."""
    if walk_err:
        return walk_err[0]
    if has_reader:
        return ""
    if passed:
        return passed
    for fp, err in unread.items():
        return f"cannot read {fp}: {err} ({len(unread)} not searched)"
    return "" if read_outside else "no code searched for this path"


def code_search(paths, s):
    """Card R16: one walk of the code roots for all paths. Returns {path: reader files, the READER ones first} for the
    paths with a reader, {path: why} for the paths the search could not answer (UNKNOWN), and the line that says the
    search was cut short or not whole (empty when it was neither; the caller prints it last). Prints the code search
    line. A file inside a path is left out for that path alone. Past the first files, code_search_workers copies of this
    program read."""
    roots = [str(r).rstrip("/") or "/" for r in (s.get("code_roots") or [])]
    limit = float(s.get("code_search_seconds", CODE_SEARCH_SECONDS))
    workers = worker_count(s)
    t0 = time.monotonic()

    def late():
        return time.monotonic() - t0 >= limit

    walk = CodeWalk(roots, s, paths, late)
    if not roots:
        return {}, dict.fromkeys(paths, "code_roots not set"), ""
    finder = PathFinder(dict.fromkeys(paths), [str(r).rstrip("/") or "/" for r in s.get("reach", [])])
    answers = SearchAnswers(finder.paths)
    files = walk.code_files()
    stopped, n = False, 0
    for root, fp in files:
        stopped = answers.add(fp, search_file(finder, root, fp, CODE_MAX_BYTES, late))
        n += 1
        if stopped or (n >= PART_FILES and workers > 1):
            break
    if not stopped and n >= PART_FILES and workers > 1:
        more = next(files, None)
        if more:                                             # the walk goes on: only now are workers worth their start
            left, folders = walk.hand_over()
            stopped = search_with_workers(workers, WalkShare(walk, [*left, more], folders, workers), finder, answers,
                                          lambda: limit - (time.monotonic() - t0))
    stopped = stopped or walk.stopped
    secs = time.monotonic() - t0
    n_read, unread = answers.n_read, dict(sorted(answers.unread.items()))
    print(f"code search: {len(roots)} roots, {n_read} files read in {secs:.1f} s, {len(unread)} skipped"
          + (f", {walk.records} record files left out" if walk.entries else ""))
    passed = f"search passed {limit:g} s" if stopped else ""
    readers = {p: answers.files_of(p) for p in finder.paths}
    reasons = {p: why_unknown(any(x.kind == "READER" for x in r), n_read > answers.own_read[p], walk.errors, passed, unread)
               for p, r in readers.items()}
    unknown = {p: why for p, why in reasons.items() if why}
    found = {p: r for p, r in readers.items() if r and p not in unknown}
    last = ""
    if stopped:
        last = f"code search CUT SHORT after {secs:.1f} s, {n_read} files read: every path with no reader so far is UNKNOWN"
    elif unread:
        last = (f"code search NOT WHOLE: {len(unread)} files not searched, first {next(iter(unread))}: "
                f"every path with no reader is UNKNOWN")
    return found, unknown, last


def code_readers(paths, s):
    """code_search's readers and unknown paths, without its last line."""
    return code_search(paths, s)[:2]


def is_unsure(r):
    """Is this reader UNSURE (a plain text, from an older caller, is a READER)."""
    return isinstance(r, Named) and r.kind == "UNSURE"


def files_text(names):
    more = len(names) - READERS_SHOWN
    return "; ".join(names[:READERS_SHOWN] + ([f"+{more} more"] if more > 0 else []))


def readers_text(p, found, unknown):
    if p in unknown:
        return "UNKNOWN: " + unknown[p]
    r = found.get(p, [])
    if not r:
        return "-"
    return files_text([("UNSURE " if is_unsure(x) else "") + x for x in r])


READERS_COLS = ["path", "reader", "kind", "line", "text", "sha16"]


def write_readers(paths, found, unknown):
    """Every path and reader of one search in ops/tidy/checks/READERS_<stamp>.tsv, sorted; a path with no reader has one
    row with - and NONE, an UNKNOWN one has its reason. Prints the file's name."""
    rows = []
    for p in sorted(set(paths)):
        got = [r if isinstance(r, Named) else Named(r) for r in sorted(found.get(p, []))]
        rows += ([[p, str(r), r.kind, r.line, r.text, r.sha16] for r in got]
                 or [[p, readers_text(p, found, unknown), "UNKNOWN" if p in unknown else "NONE", "", "", ""]])
    while True:                                          # a second search in the same second waits for its own name
        out = os.path.join(OPS, "checks", f"READERS_{stamp()}.tsv")
        if not os.path.exists(out):
            break
        time.sleep(0.2)
    write_tsv(out, READERS_COLS, rows)
    print(f"readers: {sum(len(r) for r in found.values())} found for {len(found)} of {len(set(paths))} paths, "
          f"{len(unknown)} UNKNOWN: every one in {os.path.relpath(out, LAB)}")


def unsettled(p, unsure, seen):
    """Why the UNSURE readers of a path still refuse its hold, or "" when the yes settled each one: the READERS file it
    names (unsure_seen) holds the same path, reader, kind, line and sha16."""
    note, rows = "", {}
    f = os.path.join(OPS, "checks", seen)
    if seen and not (re.fullmatch(r"READERS_\d{8}T\d{6}Z\.tsv", seen) and os.path.isfile(f)):
        note = f" (unsure_seen {seen} is no READERS file in ops/tidy/checks)"
    elif seen:
        try:
            rows = {(r["path"], r["reader"]): r for r in read_tsv(f, ["path", "reader"], ("kind", "line", "sha16")) if r["kind"]}
        except (OSError, UnicodeDecodeError, csv.Error, Refused) as e:
            note = f" (unsure_seen {seen} cannot be read: {e})"
    new, changed = [], []
    for r in unsure:
        row = rows.get((p, str(r)))
        if row is None:
            new.append(str(r))
        elif not r.sha16 or (row["kind"], row["line"], row["sha16"]) != ("UNSURE", str(r.line), r.sha16):
            changed.append(str(r))
    return "; ".join(([f"UNSURE: {files_text(new)}{note}"] if new else [])
                     + ([f"{files_text(changed)} changed after it was settled"] if changed else []))


def size_newest(path):
    """Bytes on disk (allocated blocks), files, and the newest file's time inside the path; links are not followed."""
    total = files = 0
    newest = 0.0
    for d, _dirs, fs in os.walk(path):
        for f in fs:
            p = os.path.join(d, f)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            total += st.st_blocks * 512
            files += 1
            newest = max(newest, st.st_mtime)
    if os.path.isfile(path):
        st = os.lstat(path)
        total, files, newest = st.st_blocks * 512, 1, st.st_mtime
    return total, files, (datetime.datetime.fromtimestamp(newest, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
                          if newest else "-")


def goes_back(name, st, small, notes):
    """Card R7: a file under keep_small_mb goes back; for a keep = notes row only a NOTE_EXT name or a link does."""
    if st.st_size >= small:
        return False
    return not notes or stat.S_ISLNK(st.st_mode) or name.lower().endswith(NOTE_EXT)


class PurgeView:
    """What a purge of a set of paths would free (card R13): the files that do not go back whose every hard link lies
    inside the set, each counted once; what stays under another name; what goes back (files under keep_small_mb, or
    for a keep = notes path only its notes and links). Folder links are small files, as purge treats them."""

    def __init__(self, s):
        self.small = float(s.get("keep_small_mb", 5)) * 1e6
        self.inodes = {}                                # (dev, ino) -> [names seen, nlink, bytes, path index]
        self.back = 0
        self.notes = False

    def add(self, i, path, notes=False):
        self.notes = self.notes or notes
        if os.path.isdir(path) and not os.path.islink(path):
            names = []
            for d, dirs, fs in os.walk(path):
                names += [os.path.join(d, f) for f in fs] + [os.path.join(d, x) for x in dirs
                                                             if os.path.islink(os.path.join(d, x))]
        else:
            names = [path]
        for n in names:
            try:
                st = os.lstat(n)
            except OSError:
                continue
            if goes_back(os.path.basename(n), st, self.small, notes):
                self.back += st.st_blocks * 512
                continue
            e = self.inodes.setdefault((st.st_dev, st.st_ino), [0, st.st_nlink, st.st_blocks * 512, i])
            e[0] += 1

    def frees(self, n_paths):
        """Bytes freed per path (a file freed through two paths is counted with the first), freed in all, stays, back."""
        per = [0] * n_paths
        stays = 0
        for seen, nlink, b, i in self.inodes.values():
            if seen >= nlink:
                per[i] += b
            else:
                stays += b
        return per, sum(per), stays, self.back

    def line(self, n_paths):
        _, freed, stays, back = self.frees(n_paths)
        return (f"a purge would free {freed / 1e9:.2f} GB ({stays / 1e9:.2f} GB stay under another name, "
                f"{back / 1e9:.2f} GB go back as {'notes' if self.notes else 'small files'})")


def all_reasons(path, s, opened=None, texts=None):
    return reach_reason(path, s) or never_reason(path, s) or use_reason(path, s, opened, texts)


def write_tsv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_tsv(path, cols, optional=()):
    """The rows of a TSV with the required columns cols (refused when one is missing) and the optional ones (empty when
    the file has no such column)."""
    with open(path, newline="") as fh:
        rows = list(csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t"))
    missing = [c for c in cols if rows and c not in rows[0]]
    if missing:
        raise Refused(f"{path} lacks the columns {missing}")
    return [{c: (r.get(c) or "").strip() for c in list(cols) + list(optional)} for r in rows]


YES_COLS = ["path", "owner", "said_utc", "said_by", "source"]


def yes_rows():
    """Every yes on file: approved/tidy/YES_*.tsv, keep read apart (empty when the file has no keep column)."""
    out = {}
    if os.path.isdir(APPROVED):
        for f in sorted(os.listdir(APPROVED)):
            if f.startswith("YES_") and f.endswith(".tsv"):
                for r in read_tsv(os.path.join(APPROVED, f), YES_COLS, ("keep",)):
                    if r["path"]:
                        out[r["path"]] = dict(r, file=f)
    return out


def paths_from(rest):
    """rest with --paths-from <file> replaced by the file's paths: one absolute path a line, # lines and blank lines
    skipped, each path once. Every path is then checked by the same rules as one typed."""
    i = rest.index("--paths-from")
    if i + 1 >= len(rest) or rest[i + 1].startswith("--"):
        raise Refused("--paths-from needs a file")
    f = rest[i + 1]
    try:
        with open(f, encoding="utf-8") as fh:
            lines = [x.rstrip("\n") for x in fh]
    except (OSError, UnicodeDecodeError) as e:
        raise Refused(f"--paths-from {f}: cannot read it ({e})") from e
    got = []
    for n, x in enumerate(lines, 1):
        if not x.strip() or x.lstrip().startswith("#"):
            continue
        if x != x.strip() or not x.startswith("/") or "\t" in x:
            raise Refused(f"--paths-from {f} line {n}: not one absolute path ({x!r})")
        got.append(x)
    if not got:
        raise Refused(f"--paths-from {f}: no paths in it")
    out = rest[:i] + rest[i + 2:]
    return out + [p for p in dict.fromkeys(got) if p not in out]


SCREEN_LINES = 20


class Screen:
    """Per-path lines of one command. With SCREEN_LINES paths or fewer every line is printed; with more, all of them go to
    ops/tidy/checks/<name>_<stamp>.txt and the screen gets only the refused, failed and skipped ones (the first
    SCREEN_LINES) and where the rest are."""

    def __init__(self, total):
        self.total, self.lines = total, []

    def add(self, line):
        self.lines.append(line)
        if self.total <= SCREEN_LINES:
            print(line)

    def close(self, name):
        if self.total <= SCREEN_LINES or not self.lines:
            return
        out = os.path.join(OPS, "checks", f"{name}_{stamp()}.txt")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(self.lines) + "\n")
        bad = [x for x in self.lines if x.split(" ", 1)[0] in ("REFUSED", "FAILED", "SKIPPED")]
        for x in bad[:SCREEN_LINES]:
            print(x)
        more = len(bad) - SCREEN_LINES
        print(f"({len(self.lines)} lines in all, {len(bad)} refused, failed or skipped"
              + (f", {more} of them not shown" if more > 0 else "") + f": {os.path.relpath(out, LAB)})")


# ---------- commands ----------

def cmd_check(paths, s):
    """Every path's answer in ops/tidy/checks/CHECK_<stamp>.tsv, and the paths it lets go in CHECK_<stamp>_OK.txt (one a
    line: the list an ask --paths-from takes); the screen as Screen says."""
    bad = 0
    opened, texts = open_paths(s), watched_texts(s)
    screen, rows = Screen(len(paths)), []
    for p in paths:
        r = all_reasons(p, s, opened, texts)
        screen.add(("REFUSED " + p + ": " + r) if r else ("OK      " + p))
        rows.append([p, "REFUSED" if r else "OK", r or "-"])
        bad += bool(r)
    st = stamp()
    out = os.path.join(OPS, "checks", f"CHECK_{st}.tsv")
    write_tsv(out, ["path", "verdict", "reason"], rows)
    ok = os.path.join(OPS, "checks", f"CHECK_{st}_OK.txt")
    with open(ok, "w", encoding="utf-8") as fh:
        fh.write("".join(r[0] + "\n" for r in rows if r[1] == "OK"))
    screen.close("CHECK_LINES")
    print(f"check: {len(paths) - bad} of {len(paths)} paths the rules would let go once their owner says yes; every answer "
          f"in {os.path.relpath(out, LAB)}, the ones it lets go in {os.path.relpath(ok, LAB)}")
    return 1 if bad else 0


def cmd_ask(owner, why, paths, s, keep=""):
    if not re.fullmatch(r"[A-Za-z0-9_]+", owner):
        raise Refused("the owner is a seat or role name (letters, digits, _)")
    if not why.strip():
        raise Refused("--why says why Tidy thinks these can go")
    notes = keep == "notes"
    opened, texts = open_paths(s), watched_texts(s)
    rows, bad, screen = [], 0, Screen(len(paths))
    for p in paths:
        r = reach_reason(p, s) or never_reason(p, s)
        if r:
            screen.add(f"REFUSED {p}: {r} (an owner is never asked about it)")
            bad += 1
            continue
        u = use_reason(p, s, opened, texts)
        b, n, newest = size_newest(p)
        rows.append([p, f"{b / 1e9:.2f}", newest, n, why.strip(), u or "-"])
    screen.close("ASK_LINES")
    if not rows:
        print("ask: nothing to ask")
        return 1
    found, unknown, cut = {}, {}, ""
    if notes:
        searched = [r[0] for r in rows]
        found, unknown, cut = code_search(searched, s)
        write_readers(searched, found, unknown)
    view = PurgeView(s)
    for i, r in enumerate(rows):
        view.add(i, r[0], notes)
    per = view.frees(len(rows))[0]
    rows = [r[:2] + [f"{per[i] / 1e9:.2f}"] + r[2:] + [keep, readers_text(r[0], found, unknown) if notes else "-"]
            for i, r in enumerate(rows)]
    n_read = sum(1 for r in rows if r[-1] != "-")
    out = os.path.join(OPS, "asks", f"ASK_{owner}_{stamp()}.tsv")
    write_tsv(out, ["path", "gb", "frees_gb", "newest_utc", "files", "why", "in_use", "keep", "readers"], rows)
    print(f"ask: {len(rows)} paths, {sum(float(r[1]) for r in rows):.2f} GB on disk, {view.line(len(rows))}, for {owner} -> "
          f"{os.path.relpath(out, LAB)}" + (f"; {bad} refused" if bad else "")
          + ("; keep = notes: only notes go back" if notes else "")
          + (f"; {n_read} paths have readers or UNKNOWN (hold will refuse them)" if n_read else ""))
    if cut:
        print(cut)
    return 1 if bad or n_read else 0


def drive_hold_root(path, s):
    roots = sorted((r.rstrip("/") for r in s.get("reach", [])), key=len, reverse=True)
    for r in roots:
        if path.startswith(r + "/"):
            return r
    raise Refused(f"{path}: outside the reach")


def cmd_hold(yes_file, s, dry=False):
    yes_file = os.path.realpath(yes_file)
    if not (yes_file.startswith(os.path.realpath(APPROVED) + "/") and os.path.basename(yes_file).startswith("YES_")):
        raise Refused("a hold takes a yes file from approved/tidy/ (YES_*.tsv), written on the owner's side")
    rows = read_tsv(yes_file, YES_COLS, ("keep", "unsure_seen"))
    for r in rows:
        r["yes_file"] = os.path.basename(yes_file)
    return hold_core(rows, s, dry, "hold")


def free_stamp():
    """A stamp no hold has taken: a second hold in the same second would overwrite the first one's receipt (card R5)."""
    st = stamp()
    rdir = os.path.join(OPS, "receipts")
    while any(os.path.exists(os.path.join(rdir, f"{k}_{st}.tsv")) for k in ("HOLD", "PURGE", "RESTORE")):
        time.sleep(1)
        st = stamp()
    return st


def hold_core(rows, s, dry, name, bad=0):
    """hold_rows_now, then, when its code search was cut short or not whole, the line that says so as the last one."""
    code, cut = hold_rows_now(rows, s, dry, name, bad)
    if cut:
        print(cut)
    return code


def hold_rows_now(rows, s, dry, name, bad):
    """Hold the rows (path, owner, said_utc, said_by, yes_file, optional keep and unsure_seen): every rule of a yes path,
    the code search again for keep = notes rows (card R16), one receipt, one hold folder. Returns the exit code and the
    search's cut line."""
    st = free_stamp()
    opened, texts = open_paths(s), watched_texts(s)
    plan = []
    seen, screen = [], Screen(len(rows))
    refused = []                                      # (path, reason, yes file): kept in a receipt when nothing could be held
    for r in rows:
        r["keep"] = r.get("keep", "").strip()
    notes_paths = sorted({r["path"] for r in rows if r["keep"].lower() == "notes"})
    found, unknown, cut = {}, {}, ""
    if notes_paths:
        found, unknown, cut = code_search(notes_paths, s)
        write_readers(notes_paths, found, unknown)
    for r in sorted(rows, key=lambda x: x["path"]):
        p = r["path"]
        if p in seen or any(p.startswith(q + "/") for q in seen):
            screen.add(f"SKIPPED {p}: already held with {p if p in seen else 'a folder above it'}")
            continue
        if not (r["owner"] and r["said_utc"] and r["said_by"]):
            screen.add(f"REFUSED {p}: the yes names no owner, time or who said it")
            refused.append([p, "the yes names no owner, time or who said it", r.get("yes_file", "")])
            bad += 1
            continue
        keep = r["keep"].lower()
        if keep not in KEEP_VALUES:
            screen.add(f"REFUSED {p}: keep = {r['keep']} is not empty or notes")
            refused.append([p, f"keep = {r['keep']} is not empty or notes", r.get("yes_file", "")])
            bad += 1
            continue
        why = all_reasons(p, s, opened, texts)
        if why:
            screen.add(f"REFUSED {p}: {why}")
            refused.append([p, why, r.get("yes_file", "")])
            bad += 1
            continue
        if keep == "notes" and p in unknown:
            screen.add(f"REFUSED {p}: readers UNKNOWN ({unknown[p]})")
            refused.append([p, f"readers UNKNOWN ({unknown[p]})", r.get("yes_file", "")])
            bad += 1
            continue
        readers = found.get(p, []) if keep == "notes" else []
        unsure = [x for x in readers if is_unsure(x)]
        settled = r.get("unsure_seen", "").strip() if unsure else ""
        if len(unsure) < len(readers):                # no yes overrules a READER
            why = f"code names it ({files_text([str(x) for x in readers if not is_unsure(x)])})"
        elif unsure:
            why = unsettled(p, unsure, settled)
        if why:
            screen.add(f"REFUSED {p}: {why}")
            refused.append([p, why, r.get("yes_file", "")])
            bad += 1
            continue
        root = drive_hold_root(p, s)
        dest = os.path.join(root, HOLD_PREFIX + st) + p
        if os.stat(root).st_dev != os.stat(p).st_dev:
            screen.add(f"REFUSED {p}: not on the same drive as {root} (a hold is a rename, never a copy)")
            refused.append([p, f"not on the same drive as {root}", r.get("yes_file", "")])
            bad += 1
            continue
        b, n, newest = size_newest(p)
        seen.append(p)
        plan.append([p, dest, b, n, newest, r["owner"], r["said_utc"], r["said_by"], r["yes_file"], "PLANNED", keep, settled])
    receipt = os.path.join(OPS, "receipts", f"HOLD_{st}.tsv")
    head = ["path", "hold_path", "bytes", "files", "newest_utc", "owner", "said_utc", "said_by", "yes_file", "status", "keep"]
    if any(row[11] for row in plan):                  # the READERS file that settled a row's UNSURE readers
        head.append("unsure_seen")
    for row in plan:
        del row[len(head):]
    view = PurgeView(s)
    for i, row in enumerate(plan):
        view.add(i, row[0], row[10] == "notes")
    frees = view.line(len(plan))
    if dry:
        for row in plan:
            screen.add(f"WOULD HOLD {row[0]} ({row[2] / 1e9:.2f} GB, owner {row[5]})")
        screen.close("HOLD_DRY_LINES")
        print(f"{name} --dry: {len(plan)} paths, {sum(r[2] for r in plan) / 1e9:.1f} GB would go to {HOLD_PREFIX}{st}; "
              f"{frees}; {bad} refused")
        return (1 if bad else 0), cut
    if not plan:
        screen.close("HOLD_LINES")
        # 12 Dec 2026: a yes file whose every path the rules refuse left no receipt, so the hourly check asked for the hold
        # again every hour. The refusal is now a receipt of its own (never a HOLD_ receipt: nothing was held), which names
        # the yes file, so the check can tell "refused whole, back to the owner's side" from "nobody ran the hold".
        where = ""
        if name == "hold" and refused:
            rr = os.path.join(OPS, "receipts", f"REFUSED_{st}.tsv")
            write_tsv(rr, ["path", "reason", "yes_file"], [[x[0], " ".join(str(x[1]).split()), x[2]] for x in refused])
            where = f"; the refusals are kept in {os.path.relpath(rr, LAB)}"
        print(f"{name}: nothing held; {bad} refused{where}")
        return 1, cut
    write_tsv(receipt, head, plan)                       # the receipt before anything moves (R5)
    for row in plan:                                    # one path at a time, logged, never stopping (docs/DISK_LESSONS.md L43)
        try:
            os.makedirs(os.path.dirname(row[1]), exist_ok=True)
            os.rename(row[0], row[1])
            row[9] = "HELD"
            screen.add(f"HELD {row[0]} ({row[2] / 1e9:.2f} GB, owner {row[5]})")
        except OSError as e:
            row[9] = f"FAILED ({e.strerror}; ls -lOe@ shows the flags and ACLs; nothing changed for this path)"
            screen.add(f"FAILED {row[0]}: {e.strerror}")
            bad += 1
        write_tsv(receipt, head, plan)
    screen.close("HOLD_LINES")
    plan = [r for r in plan if r[9] == "HELD"]
    gb = sum(r[2] for r in plan) / 1e9
    print(f"{name}: {len(plan)} paths, {gb:.1f} GB in {HOLD_PREFIX}{st} (restore: tools/tidy_drive.py restore {st}; "
          + ("purged without the wait: the owner registered the list" if name == "release"
             else f"purge after {s.get('hold_hours', 24)} h")
          + f"); {frees}; receipt {os.path.relpath(receipt, LAB)}" + (f"; {bad} refused" if bad else ""))
    return (1 if bad else 0), cut


def release_regs(s):
    """The seats' release lists the owner registered: team.toml [[tidy_drive.release]] seat, list, roots, said."""
    regs = []
    for r in s.get("release", []):
        if not (re.fullmatch(r"[A-Za-z0-9_]+", str(r.get("seat", ""))) and str(r.get("list", "")).startswith("/")
                and r.get("roots") and all(str(x).startswith("/") for x in r["roots"]) and str(r.get("said", "")).strip()):
            raise Refused(f"a release entry in team.toml needs seat, list, roots and said: {r}")
        regs.append(r)
    return regs


def done_before():
    """(path, said_utc) of every row a hold receipt already holds: the files a purge put back are never held again."""
    rdir, out = os.path.join(OPS, "receipts"), set()
    for f in os.listdir(rdir) if os.path.isdir(rdir) else []:
        if f.startswith("HOLD_") and f.endswith(".tsv"):
            out |= {(r["path"], r["said_utc"]) for r in read_tsv(os.path.join(rdir, f), ["path", "said_utc"])}
    return out


def cmd_release(s, dry=False):
    """Each registered seat's release list as that seat's yes (card R15): rows inside its roots, unchanged since their
    time, not held before; then hold_core (keep empty), and purge takes the hold without the wait."""
    regs = release_regs(s)
    if not regs:
        print("release: no release list registered in team.toml [[tidy_drive.release]]")
        return 0
    done, rows, bad = done_before(), [], 0
    notes = []

    def note(line):                                  # every refused or skipped row is kept whole in a file
        notes.append(line)
        print(line)
    for reg in regs:
        seat, lst = reg["seat"], os.path.realpath(reg["list"])
        roots = [os.path.realpath(x) for x in reg["roots"]]
        if not os.path.isfile(lst):
            print(f"release: {seat}: no list at {lst}")
            continue
        for r in read_tsv(lst, ["path", "time_utc"]):
            p = r["path"].rstrip("/")
            if (not p.startswith("/") or os.path.realpath(p) != p
                    or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d)?Z", r["time_utc"])):
                note(f"REFUSED {p}: a row needs one plain absolute path and its time (YYYY-MM-DDTHH:MM:SSZ)")
                bad += 1
                continue
            if (p, r["time_utc"]) in done:
                note(f"SKIPPED {p}: already held once for this row ({r['time_utc']})")
                continue
            if not os.path.lexists(p):
                note(f"SKIPPED {p}: gone")
                continue
            if not any(p.startswith(x + "/") for x in roots) or lst == p or lst.startswith(p + "/"):
                note(f"REFUSED {p}: not inside {seat}'s release roots, or it is or holds the list itself")
                bad += 1
                continue
            said = datetime.datetime.strptime(r["time_utc"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone.utc)
            newest = size_newest(p)[2]
            if newest != "-" and datetime.datetime.strptime(newest, "%Y-%m-%dT%H:%MZ").replace(
                    tzinfo=datetime.timezone.utc) > said:
                note(f"REFUSED {p}: a file in it ({newest}) is newer than the row ({r['time_utc']}): changed after {seat} released it")
                bad += 1
                continue
            rows.append({"path": p, "owner": seat, "said_utc": r["time_utc"], "said_by": f"{seat}'s release list {lst}",
                         "yes_file": f"RELEASE_{seat}.tsv", "keep": ""})
    if notes:
        out = os.path.join(OPS, "checks", f"RELEASE_ROWS_{stamp()}.txt")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(notes) + "\n")
        print(f"release: {len(notes)} rows refused or skipped, all of them in {os.path.relpath(out, LAB)}")
    if not rows:
        print(f"release: nothing to hold; {bad} refused")
        return 1 if bad else 0
    return hold_core(rows, s, dry, "release", bad)   # the last line counts every refusal


def hold_rows(st, s):
    if not STAMP_RE.fullmatch(st):
        raise Refused("a hold's stamp looks like YYYYMMDDTHHMMSSZ")
    p = os.path.join(OPS, "receipts", f"HOLD_{st}.tsv")
    if not os.path.isfile(p):
        raise Refused(f"no hold receipt {os.path.relpath(p, LAB)}")
    rows = read_tsv(p, ["path", "hold_path", "bytes", "status"], ("keep",))   # an old receipt has no keep: empty
    for r in rows:                      # a receipt changed by hand never sends purge or restore outside the hold
        if r["status"] == "HELD" and r["hold_path"] != os.path.join(drive_hold_root(r["path"], s), HOLD_PREFIX + st) + r["path"]:
            raise Refused(f"the receipt's row for {r['path']} names {r['hold_path']}, which is not where hold puts it: "
                          f"the receipt was changed, so nothing is done")
    return p, rows


def cmd_restore(st, s):
    _, rows = hold_rows(st, s)
    if os.path.isfile(os.path.join(OPS, "receipts", f"PURGE_{st}.tsv")):
        raise Refused(f"hold {st} was purged; only its small files and notes are back in place")
    done = bad = 0
    out, screen = [], Screen(sum(r["status"] == "HELD" for r in rows))
    for r in rows:
        if r["status"] != "HELD":
            continue
        if os.path.lexists(r["path"]):
            screen.add(f"REFUSED {r['path']}: something is there already")
            bad += 1
            out.append([r["path"], "REFUSED"])
            continue
        os.makedirs(os.path.dirname(r["path"]), exist_ok=True)
        os.rename(r["hold_path"], r["path"])
        out.append([r["path"], "RESTORED"])
        done += 1
    write_tsv(os.path.join(OPS, "receipts", f"RESTORE_{st}.tsv"), ["path", "status"], out)
    remove_empty(st, rows, s)
    screen.close("RESTORE_LINES")
    print(f"restore: {done} paths back from {HOLD_PREFIX}{st}; {bad} refused")
    return 1 if bad else 0


def remove_empty(st, rows, s):
    """The hold's empty folders go once its files are back or deleted, read-only ones inside the hold too."""
    for hold_dir in sorted({os.path.join(drive_hold_root(r["path"], s), HOLD_PREFIX + st) for r in rows}):
        for d, _dirs, _fs in sorted(os.walk(hold_dir, topdown=False), key=lambda x: -len(x[0])):
            try:
                if not os.listdir(d):
                    parent = os.path.dirname(d)   # an empty folder in a read-only one inside the hold
                    if parent.startswith(hold_dir) and not os.access(parent, os.W_OK):
                        os.chmod(parent, stat.S_IMODE(os.lstat(parent).st_mode) | stat.S_IWUSR)
                    os.rmdir(d)
            except OSError:
                continue


def purge_now(st, s):
    """The owner's word to purge a hold without waiting hold_hours: approved/tidy/PURGE_NOW_<yes file>.txt for every yes
    file the hold used, written on the owner's side (Tidy cannot write approved/)."""
    p = os.path.join(OPS, "receipts", f"HOLD_{st}.tsv")
    yes = {r["yes_file"] for r in read_tsv(p, ["yes_file"]) if r["yes_file"]}
    seats = {r["seat"] for r in release_regs(s)}  # card R15: the owner's registration is the word
    return bool(yes) and all(os.path.isfile(os.path.join(APPROVED, f"PURGE_NOW_{y[:-4]}.txt"))
                             or (y.startswith("RELEASE_") and y[len("RELEASE_"):-4] in seats) for y in yes)


class Tally:
    """One hold's purge counts: bytes freed, small files deleted for keep = notes rows, hard links (card R14)."""

    def __init__(self):
        self.freed = 0
        self.small_del = 0
        self.notes_rows = 0
        self.linked = {}
        self.inodes = set()


def purge_row(r, st, s, small, dry, out, tally):
    """Purge one HELD row of a hold: each file goes back or is deleted (card R7, R14), logged in out; tally counts."""
    hp0 = r["hold_path"]
    notes = r.get("keep", "").lower() == "notes"
    tally.notes_rows += int(notes)
    hold_dir = os.path.join(drive_hold_root(r["path"], s), HOLD_PREFIX + st)
    if os.path.isdir(hp0) and not os.path.islink(hp0):
        walk = os.walk(hp0)
    else:
        walk = [(os.path.dirname(hp0), [], [os.path.basename(hp0)])]
    for d, dirs, fs in walk:
        # a link to a folder is listed with the folders and never followed: it is a small file, so it goes back
        fs = list(fs) + [x for x in dirs if os.path.islink(os.path.join(d, x))]
        # a read-only folder inside Tidy's own hold is made writable, so its files can go or go back; never one outside
        if fs and not dry and d.startswith(hold_dir + os.sep) and not os.access(d, os.W_OK):
            try:
                os.chmod(d, stat.S_IMODE(os.lstat(d).st_mode) | stat.S_IWUSR)
                out.append([d, r["path"] + d[len(hp0):], 0, "MADE_WRITABLE (a read-only folder inside the hold)"])
            except OSError as e:
                out.append([d, r["path"] + d[len(hp0):], 0, f"FAILED (could not make it writable: {e.strerror})"])
        for f in fs:
            hp = os.path.join(d, f)
            orig = r["path"] + hp[len(hp0):]
            size = -1
            try:                                # each file logged, never stopping (docs/DISK_LESSONS.md L43)
                stt = os.lstat(hp)
                size = stt.st_size
                if goes_back(f, stt, small, notes):
                    if os.path.lexists(orig):
                        out.append([hp, orig, size, "KEPT_IN_HOLD (something is at the original path)"])
                        continue
                    if not dry:
                        os.makedirs(os.path.dirname(orig), exist_ok=True)
                        os.rename(hp, orig)
                    out.append([hp, orig, size, "PUT_BACK"])
                    continue
                if not dry:
                    os.remove(hp)
                linked = stt.st_nlink > 1   # another name still holds the bytes (a year store's link)
                tally.freed += 0 if linked else stt.st_blocks * 512
                tally.small_del += int(size < small)
                key = (stt.st_dev, stt.st_ino)
                if linked:
                    tally.linked[key] = stt.st_blocks * 512
                else:
                    tally.inodes.add(key)
                out.append([hp, orig, size, "DELETED (a hard link: the bytes stay under its other name)"
                            if linked else "DELETED"])
            except OSError as e:
                out.append([hp, orig, size, f"FAILED ({e.strerror}; the file stays in the hold)"])


def purge_line(st, out, tally, dry):
    kept = sum(1 for o in out if o[3].startswith(("PUT_BACK", "KEPT_IN_HOLD")))
    kept_b = sum(max(o[2], 0) for o in out if o[3].startswith(("PUT_BACK", "KEPT_IN_HOLD")))
    failed = sum(1 for o in out if o[3].startswith("FAILED"))
    n_del = sum(1 for o in out if o[3] == "DELETED")
    n_link = sum(1 for o in out if o[3].startswith("DELETED (a hard link"))
    n_w = sum(1 for o in out if o[3].startswith("MADE_WRITABLE"))
    stays = sum(b for k, b in tally.linked.items() if k not in tally.inodes)
    return (f"{'WOULD PURGE' if dry else 'PURGED'} {st}: {tally.freed / 1e9:.1f} GB freed: {n_del} files deleted, {n_link} "
            f"deleted as hard links ({stays / 1e9:.2f} GB stay under their other names), {kept} small files and notes put "
            f"back ({kept_b / 1e9:.2f} GB), {n_w} folders made writable, {failed} failed"
            + (f"; {failed} files could not be deleted (see the receipt)" if failed else "")
            + (f"; keep = notes rows: {tally.small_del} small files deleted" if tally.notes_rows else ""))


def cmd_purge(s, dry=False):
    hours = float(s.get("hold_hours", 24))
    small = float(s.get("keep_small_mb", 5)) * 1e6
    rdir = os.path.join(OPS, "receipts")
    stamps = sorted(f[5:-4] for f in (os.listdir(rdir) if os.path.isdir(rdir) else [])
                    if f.startswith("HOLD_") and f.endswith(".tsv"))
    total_freed = 0
    for st in stamps:
        if os.path.isfile(os.path.join(rdir, f"PURGE_{st}.tsv")) or os.path.isfile(os.path.join(rdir, f"RESTORE_{st}.tsv")):
            continue
        t = datetime.datetime.strptime(st, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
        age = (now() - t).total_seconds() / 3600
        if age < hours:
            if not purge_now(st, s):
                print(f"WAIT {st}: {age:.1f} h old, purge after {hours:g} h")
                continue
            print(f"NOW {st}: {age:.1f} h old; the owner's word to purge without the wait is on file "
                  f"(approved/tidy/PURGE_NOW_*.txt, or a release list the owner registered)")
        _, rows = hold_rows(st, s)
        out = []
        tally = Tally()
        try:
            for r in rows:
                if r["status"] == "HELD" and os.path.lexists(r["hold_path"]):
                    purge_row(r, st, s, small, dry, out, tally)
        finally:                                            # the receipt is written whatever happens: every delete has its line
            if not dry:
                remove_empty(st, rows, s)
                write_tsv(os.path.join(rdir, f"PURGE_{st}.tsv"), ["hold_file", "original", "bytes", "status"], out)
        total_freed += tally.freed
        print(purge_line(st, out, tally, dry))
    for root in s.get("reach", []):                     # what the drive says, not what the sums say (docs/DISK_LESSONS.md L04, L13)
        if os.path.isdir(root):
            free = shutil.disk_usage(root).free / 1e9
            snaps = subprocess.run(["tmutil", "listlocalsnapshots", root], capture_output=True, text=True, check=False)
            n = sum(1 for x in snaps.stdout.splitlines() if "com.apple" in x)
            print(f"free on {root}: {free:.1f} GB" + (f"; {n} local Time Machine snapshots may still hold deleted bytes" if n else ""))
    print(f"purge{' --dry' if dry else ''}: {total_freed / 1e9:.1f} GB {'would be ' if dry else ''}freed")
    return 0


def tree_rows(path):
    rows = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("bytes", "").isdigit():
                rows[r["path"]] = (int(r["bytes"]), int(r["level"]), r.get("newest_utc", ""))
    return rows


def ledger_owners(s):
    out = {}
    p = s.get("ledger")
    if p and os.path.isfile(p):
        with open(p, newline="") as fh:
            for r in csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t"):
                if r.get("writer") and r["writer"] != "UNKNOWN":
                    out[r["path"]] = r["writer"]
    return out


def owner_of(abs_path, owners, pages=()):
    """Who to ask: the folder ledger's writer when it names a seat (a job number is not an owner), else the seat whose
    page (a named_in file under SEATS/<seat>/) names the folder, else UNKNOWN (docs/DISK_LESSONS.md L06)."""
    best = ""
    for k in owners:
        if (abs_path == k or abs_path.startswith(k + "/")) and len(k) > len(best):
            best = k
    w = owners[best] if best else ""
    if w and not re.search(r"\d", w):
        return w
    full, tail = name_pattern(abs_path)
    named = re.compile("(" + full + "|" + tail + r")(?![\w.-])")
    seats = sorted({m.group(1) for p, t in pages for m in [re.search(r"/SEATS/([^/]+)/", p)] if m and named.search(t)})
    if seats:
        return ", ".join(seats) + " (its page names it)"
    return f"UNKNOWN (ledger: job {w})" if w else "UNKNOWN"


def cmd_report(s, days_back=1.0):
    owners = ledger_owners(s)
    pages = [(p, t) for p, t in watched_texts(s) if "/SEATS/" in p]
    lines = [f"# Drives, {now().strftime('%Y-%m-%d %H:%MZ')}", ""]
    for drive, tree in s.get("trees", {}).items():
        root = s["tree_roots"][drive]
        du = shutil.disk_usage(root)
        line = float(s.get("lines_gb", {}).get(drive, 0))
        flag = f" BELOW ITS LINE of {line:g} GB" if line and du.free / 1e9 < line else (f" (line {line:g} GB)" if line else "")
        lines += [f"## {drive} ({root}): {du.free / 1e9:.1f} GB free of {du.total / 1e9:.0f}{flag}", ""]
        hist = s.get("tree_history", "")
        olds = sorted(f for f in (os.listdir(hist) if os.path.isdir(hist) else []) if f.startswith(f"TREE_{drive}_"))
        cut = now() - datetime.timedelta(days=days_back)
        older = [f for f in olds if datetime.datetime.strptime(f[len(f"TREE_{drive}_"):-4], "%Y-%m-%dT%H%MZ").replace(
            tzinfo=datetime.timezone.utc) <= cut]
        if not os.path.isfile(tree) or not older:
            lines += [f"- no tree to compare (newest {tree}, older than {days_back:g} day: {len(older)})", ""]
            continue
        a, b = tree_rows(os.path.join(hist, older[-1])), tree_rows(tree)
        lines += [f"Growth since {older[-1][len(f'TREE_{drive}_'):-4]} (folders two and three levels down; bytes on disk):", "",
                  "| grew GB | now GB | folder | newest file | owner (folder ledger) |", "|---|---|---|---|---|"]
        rows = []
        for k, (v, lvl, newest) in b.items():
            if lvl in (2, 3):
                rows.append((v - a.get(k, (0, 0, ""))[0], v, k, newest))
        rows.sort(reverse=True)
        for g, v, k, newest in rows[:20]:
            if g < 1e9:
                break
            ap = os.path.join(root, k)
            lines.append(f"| {g / 1e9:.1f} | {v / 1e9:.1f} | {ap} | {newest} | {owner_of(ap, owners, pages)} |")
        lines.append("")
    out = os.path.join(OPS, "drives", f"REPORT_{stamp()}.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    below = [x[3:].split(" (")[0] for x in lines if x.startswith("## ") and "BELOW ITS LINE" in x]
    print(f"report: {os.path.relpath(out, LAB)}" + (f"; below the line: {', '.join(below)}" if below else ""))
    return 0


def cmd_sandbox(out, s):
    """Tidy's start: the folders to add (one per line) and a settings file whose sandbox refuses writes into the never
    paths at the operating system's level (those that do not hold the project: the project must stay writable), and
    reads of the owner's secrets. tools/start_agent.sh runs this for Tidy alone."""
    home = os.path.expanduser("~")
    # A never path that is a link is left out: the sandbox follows it and would refuse writes into all its target holds.
    # The link itself stays refused by check and hold (R1, R2).
    deny_write = [p for p in s.get("never", []) if not (LAB + os.sep).startswith(p.rstrip("/") + os.sep)
                  and not os.path.islink(p.rstrip("/"))]
    secrets = [".ssh", ".aws", "Library/Keychains", ".claude", ".claude-b", ".codex", ".config/gh", ".gnupg", ".netrc",
               "Library/Messages", "Library/Mail", "Pictures/Photos Library.photoslibrary"]
    # The open-file snapshot runs outside the sandbox (lsof sees only Tidy's own programs inside it); its folder is written
    # by that command alone, never from inside the sandbox.
    conf = {"sandbox": {"filesystem": {"denyWrite": deny_write + [OPEN_DIR],
                                       "denyRead": [os.path.join(home, x) for x in secrets]},
                        "excludedCommands": ["python3 tools/tidy_drive.py openfiles"]},
            # a command outside the sandbox needs a permission, which a night run cannot ask for: this one exact command
            # (it reads which files are open and writes ops/tidy/open/ alone) is allowed
            "permissions": {"allow": ["Bash(python3 tools/tidy_drive.py openfiles)"]}}
    with open(out, "w") as fh:
        json.dump(conf, fh, indent=1)
    for r in s.get("reach", []):
        if os.path.isdir(r):
            print(r)
    return 0


def ask_args(rest):
    """ask's arguments: owner, --why text, optional --keep notes (any other value refuses the command), paths."""
    keep = ""
    if "--keep" in rest:
        k = rest.index("--keep")
        if k + 1 >= len(rest) or rest[k + 1] != "notes":
            raise Refused("--keep takes only notes")
        keep = "notes"
        rest = rest[:k] + rest[k + 2:]
    if len(rest) < 4 or "--why" not in rest:
        return None
    i = rest.index("--why")
    why = rest[i + 1]
    owner, paths = rest[0], [a for j, a in enumerate(rest[1:], 1) if j not in (i, i + 1)]
    return owner, why, paths, keep


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if argv == ["search-worker"]:                           # it reads no team.toml: its facts come on stdin
        return cmd_search_worker()
    s = settings()
    cmd, rest = argv[0], argv[1:]
    dry = "--dry" in rest
    rest = [a for a in rest if a != "--dry"]
    try:
        if cmd in ("check", "ask") and "--paths-from" in rest:
            rest = paths_from(rest)
        if cmd == "report":
            return cmd_report(s)
        if cmd == "check" and rest:
            return cmd_check(rest, s)
        if cmd == "ask":
            got = ask_args(rest)
            if got:
                owner, why, paths, keep = got
                return cmd_ask(owner, why, paths, s, keep)
        if cmd == "hold" and len(rest) == 1:
            return cmd_hold(rest[0], s, dry)
        if cmd == "restore" and len(rest) == 1:
            return cmd_restore(rest[0], s)
        if cmd == "sandbox" and len(rest) == 1:
            return cmd_sandbox(rest[0], s)
        if cmd == "openfiles" and not rest:
            return cmd_openfiles(s)
        if cmd == "purge" and not rest:
            return cmd_purge(s, dry)
        if cmd == "release" and not rest:
            return cmd_release(s, dry)
    except Refused as e:
        print(f"REFUSED: {e}")
        print(f"tidy_drive {cmd}: refused, nothing changed")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
