#!/usr/bin/env python3
"""Tidy on the whole drives: what grew, asks to folder owners, and the one way anything outside the project goes.

usage: python3 tools/tidy_drive.py report                      growth of each drive by folder, with its owner
       python3 tools/tidy_drive.py check <path> [<path> ...]   would the rules let this path go (no yes needed to check)
       python3 tools/tidy_drive.py ask <owner> --why "<text>" [--keep notes] <path> [<path> ...]   an ask for the
         folder's owner; --keep notes: only notes and links would go back, and the code under code_roots is searched
         for readers of each path (card R13, R16); every reader is in ops/tidy/checks/READERS_<UTC>.tsv
         (check and ask also take --paths-from <file>: one absolute path a line, # lines and blank lines skipped)
       python3 tools/tidy_drive.py hold <approved/tidy/YES_*.tsv> [--dry]          moves each yes path into a hold
       python3 tools/tidy_drive.py release [--dry]             each seat's registered release list (team.toml
                                                               [[tidy_drive.release]]) as its yes: a hold, purged without the wait
       python3 tools/tidy_drive.py restore <stamp>             puts a hold back
       python3 tools/tidy_drive.py purge [--dry]               holds older than hold_hours (or with the owner's
                                                               approved/tidy/PURGE_NOW_<yes file>.txt): small files and notes go
                                                               back where they were, the rest is deleted; a row whose yes says
                                                               keep = notes puts back only its notes and links (card R7); every
                                                               path is in ops/tidy/receipts/PURGE_<stamp>.tsv.gz (card R17)
       python3 tools/tidy_drive.py pack-receipts [--dry]       makes the old plain PURGE_<stamp>.tsv receipts small, without loss
       python3 tools/tidy_drive.py openfiles                   a snapshot of every open file, for a hold inside
                                                               Tidy's sandbox (this command runs outside it)
       python3 tools/tidy_drive.py sandbox <out.json>          for tools/start_agent.sh: Tidy's folders and locks
why: book Part 1, chapter 13 (delete in two steps); card tools/cards/tidy_drive.md.
Settings: team.toml [tidy_drive]. A yes file is written on the owner's side, in approved/tidy/ (no agent can write
there): TSV with the columns path, owner, said_utc, said_by, source, and the optional keep (empty or notes). The never
list and the never words are refused whatever a yes says.
"""
import csv
import datetime
import gzip
import hashlib
import io
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import zlib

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
# Logs that only record events (a path named there is not read by anyone): the code search never counts them as readers.
CODE_SKIP_FILES = (os.path.join(LAB, "ops", "proc", "log.tsv"),)
CODE_MAX_BYTES = 2_000_000
READERS_SHOWN = 5
KEEP_VALUES = ("", "notes", "small")   # small (19 Dec, lab owner): readers ruled dead by the owner seat, no code search; small files go too, only notes and links go back
# card R17: the purge receipt
FLUSH_ROWS = 1000                      # a killed purge's receipt lacks at most this many rows
GZIP_LEVEL = 6
PIECE_BYTES = 1 << 20
UNREADABLE = (OSError, EOFError, csv.Error, zlib.error)   # what a cut or broken gzip receipt can raise


class Refused(Exception):
    pass


class ReceiptFailed(Exception):
    """The purge receipt cannot be written. Never an OSError: purge_row takes those as a fault of the file it purges."""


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
    """Card R16: one walk of the code roots for all paths. Returns {path: sorted reader files} for the paths with a
    reader, {path: why} for the paths the search could not answer (UNKNOWN), and the line that says the search was cut
    short or not whole (empty when it was neither; the caller prints it last). Prints the code search line. A file
    inside a path is left out for that path alone."""
    roots = [str(r).rstrip("/") or "/" for r in (s.get("code_roots") or [])]
    if not roots:
        return {}, dict.fromkeys(paths, "code_roots not set"), ""
    exts = tuple(str(x).lower() for x in s.get("code_ext", CODE_EXT))
    skips = [str(x) for x in s.get("code_skip", CODE_SKIP)]
    limit = float(s.get("code_search_seconds", CODE_SEARCH_SECONDS))
    finder = NameFinder(paths)
    readers = {p: set() for p in paths}
    own_read = dict.fromkeys(paths, 0)                   # files read inside the path: never its readers
    unread = {}                                          # code file not read -> its error, in the order met
    t0 = time.monotonic()
    n_read = 0
    walk_err = []

    def onerror(e):
        walk_err.append(f"cannot read {e.filename}: {e.strerror}")

    def late():
        return time.monotonic() - t0 >= limit

    def in_every_path(p):
        return all(inside(p, [q]) for q in readers)

    stopped = False
    for root in roots:
        if not os.path.isdir(root):
            walk_err.append(f"cannot read {root}: no such folder")
            break
        try:
            os.listdir(root)
        except OSError as e:
            walk_err.append(f"cannot read {root}: {e.strerror}")
            break
        if in_every_path(root):
            continue
        for d, dirs, fs in os.walk(root, onerror=onerror, followlinks=False):
            if late():
                stopped = True
                break
            dirs[:] = [x for x in dirs if not skip_dir(x, skips) and not in_every_path(os.path.join(d, x))]
            own_dir = {p for p in readers if inside(d, [p])}
            for f in fs:
                if not f.lower().endswith(exts):
                    continue
                fp = os.path.join(d, f)
                if fp in CODE_SKIP_FILES:
                    continue
                own = own_dir | {fp} if fp in readers else own_dir
                named = set()
                try:
                    if not stat.S_ISREG(os.lstat(fp).st_mode):
                        continue
                    with open(fp, errors="replace") as fh:
                        stopped = not finder.named_in_file(fh, named, late)
                except OSError as e:
                    unread.setdefault(fp, e.strerror or str(e))
                else:
                    if not stopped:
                        n_read += 1
                        for p in own:
                            own_read[p] += 1
                for p in named - own:
                    readers[p].add(fp)
                if stopped:
                    break
            if stopped:
                break
        if stopped or walk_err:
            break
    secs = time.monotonic() - t0
    print(f"code search: {len(roots)} roots, {n_read} files read in {secs:.1f} s, {len(unread)} skipped")
    passed = f"search passed {limit:g} s" if stopped else ""
    reasons = {p: why_unknown(bool(r), n_read > own_read[p], walk_err, passed, unread) for p, r in readers.items()}
    unknown = {p: why for p, why in reasons.items() if why}
    found = {p: sorted(r) for p, r in readers.items() if r and p not in unknown}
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


def readers_text(p, found, unknown):
    if p in unknown:
        return "UNKNOWN: " + unknown[p]
    r = found.get(p, [])
    if not r:
        return "-"
    more = len(r) - READERS_SHOWN
    return "; ".join(r[:READERS_SHOWN] + ([f"+{more} more"] if more > 0 else []))


def write_readers(paths, found, unknown):
    """Every path and reader of one search in ops/tidy/checks/READERS_<stamp>.tsv, sorted; a path with no reader has one
    row with -, an UNKNOWN one has its reason. Prints the file's name."""
    rows = []
    for p in sorted(set(paths)):
        rows += [[p, r] for r in found.get(p, [])] or [[p, readers_text(p, found, unknown)]]
    while True:                                          # a second search in the same second waits for its own name
        out = os.path.join(OPS, "checks", f"READERS_{stamp()}.tsv")
        if not os.path.exists(out):
            break
        time.sleep(0.2)
    write_tsv(out, ["path", "reader"], rows)
    print(f"readers: {sum(len(r) for r in found.values())} found for {len(found)} of {len(set(paths))} paths, "
          f"{len(unknown)} UNKNOWN: every one in {os.path.relpath(out, LAB)}")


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


def write_whole(path, header, rows):
    """write_tsv under another name first, so a kill never leaves half a receipt."""
    write_tsv(path + ".part", header, rows)
    os.replace(path + ".part", path)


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
    rows = read_tsv(yes_file, YES_COLS, ("keep",))
    for r in rows:
        r["yes_file"] = os.path.basename(yes_file)
    return hold_core(rows, s, dry, "hold")


def purge_names(st):
    """The names of a hold's purge receipt (card R17): packed, the plain one of older holds, the one being written."""
    plain = os.path.join(OPS, "receipts", f"PURGE_{st}.tsv")
    return plain + ".gz", plain, plain + ".gz.part"


def purge_receipt(st):
    """The purge receipt of a hold in either form, or "": the one answer to "was this hold purged"."""
    packed, plain, _ = purge_names(st)
    return next((p for p in (packed, plain) if os.path.isfile(p)), "")


def free_stamp():
    """A stamp no hold has taken: a second hold in the same second would overwrite the first one's receipt (card R5)."""
    st = stamp()
    rdir = os.path.join(OPS, "receipts")
    while purge_receipt(st) or any(os.path.exists(os.path.join(rdir, f"{k}_{st}.tsv")) for k in ("HOLD", "RESTORE")):
        time.sleep(1)
        st = stamp()
    return st


class RowWriter:
    """Receipt rows as write_tsv writes them. Whether csv quotes a bare carriage return depends on the Python version, so
    a row that holds one gets every field quoted: it reads back the same."""

    def __init__(self, fh):
        self.plain = csv.writer(fh, delimiter="\t", lineterminator="\n")
        self.quoted = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_ALL)

    def write(self, row):
        odd = any(isinstance(x, str) and "\r" in x for x in row)
        (self.quoted if odd else self.plain).writerow(row)


def hold_log_name(st):
    """The log of a running hold. Never a name that starts with HOLD_: purge takes each of those as a hold's stamp."""
    return os.path.join(OPS, "receipts", f"HOLDLOG_{st}.tsv")


class HoldLog:
    """The log of a running hold in an open file: one line per path, on its way to the disk before the next path moves."""

    def __init__(self, fh):
        self.fh, self.rows = fh, RowWriter(fh)
        self.rows.write(["path", "status", "utc"])
        fh.flush()

    def add(self, path, status):
        self.rows.write([path, status, stamp()])
        self.fh.flush()


def hold_log(st):
    """{path: status} of the log a killed hold left; a last line cut by the kill is passed over. Empty without a log."""
    p = hold_log_name(st)
    if not os.path.isfile(p):
        return {}
    with open(p, newline="", encoding="utf-8", errors="surrogateescape") as fh:
        text = fh.read()
    rows = csv.reader(io.StringIO(text[:text.rfind("\n") + 1], newline=""), delimiter="\t")
    return {r[0]: r[1] for r in rows if len(r) == 3 and STAMP_RE.fullmatch(r[2])}


def held_above(path, seen):
    """The path itself or the nearest folder above it that is in seen, or ""."""
    while path not in seen:
        parent = os.path.dirname(path)
        if parent in ("", path):
            return ""
        path = parent
    return path


def hold_core(rows, s, dry, name, bad=0):
    """hold_rows_now, then, when its code search was cut short or not whole, the line that says so as the last one."""
    code, cut = hold_rows_now(rows, s, dry, name, bad)
    if cut:
        print(cut)
    return code


def hold_rows_now(rows, s, dry, name, bad):
    """Hold the rows (path, owner, said_utc, said_by, yes_file, optional keep): every rule of a yes path, the code search
    again for keep = notes rows (card R16), one receipt, one hold folder. Returns the exit code and the search's cut line."""
    st = free_stamp()
    opened, texts = open_paths(s), watched_texts(s)
    plan = []
    seen, screen = set(), Screen(len(rows))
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
        if held_above(p, seen):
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
        if keep == "notes" and found.get(p):
            screen.add(f"REFUSED {p}: code names it ({readers_text(p, found, unknown)})")
            refused.append([p, f"code names it ({readers_text(p, found, unknown)})", r.get("yes_file", "")])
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
        seen.add(p)
        plan.append([p, dest, b, n, newest, r["owner"], r["said_utc"], r["said_by"], r["yes_file"], "PLANNED", keep])
    receipt = os.path.join(OPS, "receipts", f"HOLD_{st}.tsv")
    head = ["path", "hold_path", "bytes", "files", "newest_utc", "owner", "said_utc", "said_by", "yes_file", "status", "keep"]
    view = PurgeView(s)
    for i, row in enumerate(plan):
        view.add(i, row[0], row[10] in ("notes", "small"))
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
    write_whole(receipt, head, plan)                     # the receipt before anything moves (R5), and once more at the end
    log_name = hold_log_name(st)
    with open(log_name, "w", newline="", encoding="utf-8", errors="surrogateescape") as fh:
        log = HoldLog(fh)
        for row in plan:                                # one path at a time, logged, never stopping (docs/DISK_LESSONS.md L43)
            try:
                os.makedirs(os.path.dirname(row[1]), exist_ok=True)
                os.rename(row[0], row[1])
                row[9] = "HELD"
                screen.add(f"HELD {row[0]} ({row[2] / 1e9:.2f} GB, owner {row[5]})")
            except OSError as e:
                row[9] = f"FAILED ({e.strerror}; ls -lOe@ shows the flags and ACLs; nothing changed for this path)"
                screen.add(f"FAILED {row[0]}: {e.strerror}")
                bad += 1
            log.add(row[0], row[9])
    write_whole(receipt, head, plan)
    os.remove(log_name)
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
    log = hold_log(st)
    for r in rows:                      # only a killed hold leaves PLANNED rows: its log says what became of them
        if r["status"] == "PLANNED":
            moved = os.path.lexists(r["hold_path"]) and not os.path.lexists(r["path"])   # killed before its log line
            r["status"] = log.get(r["path"], "HELD" if moved else "PLANNED")
    for r in rows:                      # a receipt changed by hand never sends purge or restore outside the hold
        if r["status"] == "HELD" and r["hold_path"] != os.path.join(drive_hold_root(r["path"], s), HOLD_PREFIX + st) + r["path"]:
            raise Refused(f"the receipt's row for {r['path']} names {r['hold_path']}, which is not where hold puts it: "
                          f"the receipt was changed, so nothing is done")
    return p, rows


def cmd_restore(st, s):
    _, rows = hold_rows(st, s)
    if purge_receipt(st):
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
    """One hold's purge counts: bytes freed, small files deleted for keep = notes rows, hard links (card R14), and running
    sums of the receipt's rows by status, so no list of rows stands in memory (card R17)."""

    def __init__(self):
        self.freed = 0
        self.small_del = 0
        self.notes_rows = 0
        self.linked = {}
        self.inodes = set()
        self.kept = self.kept_bytes = self.failed = self.deleted = self.links_deleted = self.made_writable = 0

    def count(self, size, status):
        """Adds one row of the receipt."""
        if status == "DELETED":
            self.deleted += 1
        elif status.startswith(("PUT_BACK", "KEPT_IN_HOLD")):
            self.kept += 1
            self.kept_bytes += max(size, 0)
        elif status.startswith("FAILED"):
            self.failed += 1
        elif status.startswith("DELETED (a hard link"):
            self.links_deleted += 1
        elif status.startswith("MADE_WRITABLE"):
            self.made_writable += 1


class PurgeReceipt:
    """The receipt of a running purge (card R17), written into raw, an open binary file, as gzip: one # line per hold
    folder, the header, then each row as it happens. Every FLUSH_ROWS rows all of it can be read from the disk. Without
    raw (a --dry run) it only counts."""

    def __init__(self, raw, folders, tally):
        self.raw, self.tally = raw, tally
        self.n_rows = 0
        self.text = self.rows = None
        if raw is None:
            return
        # no time and no name in the gzip header: the same rows give the same bytes
        packed = gzip.GzipFile(filename="", mode="wb", compresslevel=GZIP_LEVEL, fileobj=raw, mtime=0)
        self.text = io.TextIOWrapper(packed, encoding="utf-8", errors="surrogateescape", newline="")
        self.rows = RowWriter(self.text)
        self.text.writelines(f"# hold {x}\n" for x in folders)
        self.rows.write(["original", "bytes", "status"])
        self.text.flush()

    def append(self, row):
        """One thing done: hold file, original, bytes, status. The hold file is not stored: it is the # line's folder and
        original."""
        self.tally.count(row[2], row[3])
        if self.text is None or self.rows is None:
            return
        self.n_rows += 1                                # before the write: a row that is not written shows in the read back
        try:
            self.rows.write(row[1:])
            if self.n_rows % FLUSH_ROWS == 0:
                self.text.flush()                       # the text, then gzip (a sync flush), then raw
        except OSError as e:
            raise ReceiptFailed(f"the purge receipt cannot be written ({e}) at {row[1]}: {row[3]}") from e

    def end(self):
        """Ends the gzip stream and hands all of it to the system; "" or why that failed."""
        try:
            if self.text is not None:
                self.text.close()
                self.raw.flush()
        except OSError as e:
            return f"cannot write it to its end: {e}"
        return ""


def read_purge_rows(path):
    """The rows of a packed purge receipt, one at a time, without its # lines and header. Only the # lines before the
    header are taken apart: a later one is part of a file's name."""
    with gzip.open(path, "rt", encoding="utf-8", errors="surrogateescape", newline="") as fh:
        line = fh.readline()
        while line.startswith("#"):
            line = fh.readline()
        if not line:
            raise EOFError("it has no header")
        yield from csv.reader(fh, delimiter="\t")


def set_aside_killed(st):
    """The receipt a killed purge left gets a name of its own before the next one is opened; it never means purged."""
    packed, _, part = purge_names(st)
    if not os.path.lexists(part):
        return
    while True:
        killed = f"{packed.removesuffix('.tsv.gz')}_KILLED_{stamp()}.tsv.gz"
        if not os.path.lexists(killed):
            break
        time.sleep(0.2)
    os.rename(part, killed)
    print(f"KILLED {st}: an earlier purge was stopped; what it had written is in {os.path.relpath(killed, LAB)}")


def finish_receipt(st, n_rows, why):
    """Reads the ended receipt back once and gives it its final name when it holds n_rows rows. Otherwise, or when why says
    it was not ended, it stays a .part and a line says so. Returns whether the hold now has its receipt."""
    packed, _, part = purge_names(st)
    try:
        if not why:
            got = sum(1 for _ in read_purge_rows(part))
            if got == n_rows:
                os.replace(part, packed)
                return True
            why = f"{got} rows read back of {n_rows} written"
    except UNREADABLE as e:
        why = f"cannot read it back: {e}"
    print(f"RECEIPT NOT WHOLE {st}: {why}; it stays {os.path.relpath(part, LAB)} and the hold does not count as purged")
    return False


def purge_row(r, st, s, small, dry, out, tally):
    """Purge one HELD row of a hold: each file goes back or is deleted (card R7, R14), logged in out; tally counts."""
    hp0 = r["hold_path"]
    notes = r.get("keep", "").lower() in ("notes", "small")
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


def purge_line(st, tally, dry):
    stays = sum(b for k, b in tally.linked.items() if k not in tally.inodes)
    return (f"{'WOULD PURGE' if dry else 'PURGED'} {st}: {tally.freed / 1e9:.1f} GB freed: {tally.deleted} files deleted, "
            f"{tally.links_deleted} deleted as hard links ({stays / 1e9:.2f} GB stay under their other names), {tally.kept} "
            f"small files and notes put back ({tally.kept_bytes / 1e9:.2f} GB), {tally.made_writable} folders made writable, "
            f"{tally.failed} failed"
            + (f"; {tally.failed} files could not be deleted (see the receipt)" if tally.failed else "")
            + (f"; keep = notes rows: {tally.small_del} small files deleted" if tally.notes_rows else ""))


def purge_held(rows, st, s, small, dry, out, tally):
    for r in rows:
        if r["status"] == "HELD" and os.path.lexists(r["hold_path"]):
            purge_row(r, st, s, small, dry, out, tally)


def purge_hold(rows, st, s, small, tally):
    """Purges one hold with its receipt open from before the first delete. Returns whether the receipt is whole."""
    set_aside_killed(st)
    folders = sorted({os.path.join(drive_hold_root(r["path"], s), HOLD_PREFIX + st) for r in rows if r["status"] == "HELD"})
    whole = False
    with open(purge_names(st)[2], "wb") as raw:
        out = PurgeReceipt(raw, folders, tally)
        try:
            purge_held(rows, st, s, small, False, out, tally)
        finally:                                        # the receipt is ended whatever happens: every delete has its line
            whole = finish_receipt(st, out.n_rows, out.end())
            remove_empty(st, rows, s)
    return whole


def cmd_purge(s, dry=False):
    hours = float(s.get("hold_hours", 24))
    small = float(s.get("keep_small_mb", 5)) * 1e6
    rdir = os.path.join(OPS, "receipts")
    stamps = sorted(f[5:-4] for f in (os.listdir(rdir) if os.path.isdir(rdir) else [])
                    if f.startswith("HOLD_") and f.endswith(".tsv"))
    total_freed = 0
    not_whole = 0
    for st in stamps:
        if purge_receipt(st) or os.path.isfile(os.path.join(rdir, f"RESTORE_{st}.tsv")):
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
        tally = Tally()
        if dry:
            purge_held(rows, st, s, small, True, PurgeReceipt(None, [], tally), tally)
        else:
            not_whole += not purge_hold(rows, st, s, small, tally)
        total_freed += tally.freed
        print(purge_line(st, tally, dry))
    for root in s.get("reach", []):                     # what the drive says, not what the sums say (docs/DISK_LESSONS.md L04, L13)
        if os.path.isdir(root):
            free = shutil.disk_usage(root).free / 1e9
            snaps = subprocess.run(["tmutil", "listlocalsnapshots", root], capture_output=True, text=True, check=False)
            n = sum(1 for x in snaps.stdout.splitlines() if "com.apple" in x)
            print(f"free on {root}: {free:.1f} GB" + (f"; {n} local Time Machine snapshots may still hold deleted bytes" if n else ""))
    print(f"purge{' --dry' if dry else ''}: {total_freed / 1e9:.1f} GB {'would be ' if dry else ''}freed"
          + (f"; {not_whole} receipts not whole" if not_whole else ""))
    return 1 if not_whole else 0


def pieces(fh):
    while piece := fh.read(PIECE_BYTES):
        yield piece


def sha_of(fh):
    h = hashlib.sha256()
    for piece in pieces(fh):
        h.update(piece)
    return h.hexdigest()


def same_as_packed(plain, packed):
    """Does the packed receipt hold the plain one's bytes: "" or why not."""
    with open(plain, "rb") as fh:
        want = sha_of(fh)
    try:
        with gzip.open(packed, "rb") as fh:
            got = sha_of(fh)
    except UNREADABLE as e:
        return f"its .tsv.gz cannot be unpacked ({e})"
    return "" if got == want else "its .tsv.gz holds other content"


def pack_one(st):
    """One plain purge receipt into its .tsv.gz: the same bytes, unpacked and compared before the plain file goes. Returns
    "" or why it is refused; a refused stamp keeps every file it had."""
    packed, plain, part = purge_names(st)
    if os.path.lexists(packed):
        why = same_as_packed(plain, packed)
        if not why:
            os.remove(plain)
        return why
    h = hashlib.sha256()
    try:
        with open(plain, "rb") as fh, open(part, "wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", compresslevel=GZIP_LEVEL, fileobj=raw, mtime=0) as out:
                for piece in pieces(fh):
                    h.update(piece)
                    out.write(piece)
            raw.flush()
            os.fsync(raw.fileno())
        try:
            with gzip.open(part, "rb") as fh:
                got = sha_of(fh)
        except (EOFError, zlib.error, gzip.BadGzipFile) as e:
            return f"the packed copy cannot be unpacked ({e})"
        if got != h.hexdigest():
            return "the packed copy does not unpack to the same bytes"
        os.replace(part, packed)
        os.remove(plain)
        return ""
    finally:
        if os.path.isfile(part):                        # only a copy that was not taken still has this name
            os.remove(part)


def cmd_pack_receipts(dry=False):
    """Every plain purge receipt of an older hold made small without loss (card R17), one after the other. A refused or
    failed stamp never stops the others; it makes the exit code 1."""
    rdir = os.path.join(OPS, "receipts")
    names = [re.fullmatch(r"PURGE_(\d{8}T\d{6}Z)\.tsv", f) for f in (os.listdir(rdir) if os.path.isdir(rdir) else [])]
    stamps = sorted(m.group(1) for m in names if m)
    packed_n = same_n = before = after = refused = failed = 0
    for st in stamps:
        packed, plain, _ = purge_names(st)
        size, both = os.path.getsize(plain), os.path.lexists(packed)
        if dry:
            before += size
            print(f"WOULD PACK {st}: {size} bytes" + ("; a .tsv.gz stands beside it, so the two would be compared" if both else ""))
            continue
        try:
            why = pack_one(st)
        except OSError as e:
            print(f"FAILED {st}: {e}; the plain receipt stays")
            failed += 1
            continue
        if why:
            print(f"REFUSED {st}: {why}; nothing changed for this stamp")
            refused += 1
        elif both:
            print(f"SAME {st}: its .tsv.gz holds the same bytes, the plain receipt of {size} bytes is gone")
            same_n += 1
        else:
            small = os.path.getsize(packed)
            print(f"PACKED {st}: {size} bytes before, {small} after")
            packed_n, before, after = packed_n + 1, before + size, after + small
    if dry:
        print(f"pack-receipts --dry: {len(stamps)} files, {before} bytes; nothing compared, nothing changed")
        return 0
    print(f"pack-receipts: {packed_n} files packed, {before} bytes before, {after} bytes after; {same_n} plain files removed "
          f"beside the same bytes packed; {refused} refused, {failed} failed")
    return 1 if refused or failed else 0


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
    import json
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
        if cmd == "pack-receipts" and not rest:
            return cmd_pack_receipts(dry)
        if cmd == "release" and not rest:
            return cmd_release(s, dry)
    except Refused as e:
        print(f"REFUSED: {e}")
        print(f"tidy_drive {cmd}: refused, nothing changed")
        return 1
    except ReceiptFailed as e:                          # a purge that cannot log stops: no delete without its line
        print(f"STOPPED: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
