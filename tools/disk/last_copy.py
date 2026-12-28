#!/usr/bin/env python3
"""Is something in this folder the last copy? Looked up file by file, before anybody deletes it.

usage: python3 tools/last_copy.py <path> [<path> ...] [--raw-names <RAW_NAMES.tsv>] [--out <VERDICT_*.tsv>] [--quiet]
why: book chapter 30; card tools/cards/tidy_checker.md. On 23 Dec 2026 a purge without waiting deleted a test recording that
     had no other copy, inside a folder that looked like scratch.
  For each path, every file that was recorded, captured or downloaded (KEPT_EXT, MIN_BYTES or more) is looked up. It has another
  copy when the same file has another name (hard link) outside the checked paths, or when RAW_NAMES.tsv (name, path, bytes: the
  daily list of the raw stores, team.toml [tidy_drive] raw_names) names the same name with the same bytes outside the checked
  paths and that file is there now. One without is a LAST COPY: the path's verdict is NO ("last copy: waits for the owner's own
  yes"). Otherwise LASTCOPY_OK, which is not a YES: the checker still checks open files, readers and links.
  --out appends rows (path, verdict, reason) to a VERDICT file that tools/tidy_drive.py reads: NO there blocks a no-hold purge.
Exit 0 when every path is LASTCOPY_OK, 1 when any is NO, 2 on bad input.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import csv, os, sys, tomllib

KEPT_EXT = (".tgz", ".tar", ".zip", ".gz", ".zst", ".7z", ".bz2", ".xz", ".arrow", ".pcap", ".pcapng", ".feather", ".h5",
            ".sqlite", ".db", ".dbn", ".bin.zst")
MIN_BYTES = 1_000_000
LAB = os.path.dirname(os.path.dirname(_TOOLFILE))


def raw_names_file():
    """The daily list of the raw stores: team.toml [tidy_drive] raw_names, a path inside the project or a whole one."""
    try:
        with open(os.path.join(LAB, "team.toml"), "rb") as fh:
            named = tomllib.load(fh).get("tidy_drive", {}).get("raw_names")
    except (OSError, tomllib.TOMLDecodeError):
        named = None
    return os.path.join(LAB, named or "ops/tidy/program/index/RAW_NAMES.tsv")


RAW_NAMES = raw_names_file()


def kept_files(root):
    """(path, name, bytes, links, the file's own number) of the files under root that are recorded, captured or downloaded data."""
    walk = [(os.path.dirname(root), [], [os.path.basename(root)])] if os.path.isfile(root) else os.walk(root)
    for d, _dirs, fs in walk:
        for f in fs:
            p = os.path.join(d, f)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if os.path.islink(p) or st.st_size < MIN_BYTES or not f.lower().endswith(KEPT_EXT):
                continue
            yield p, f, st.st_size, st.st_nlink, (st.st_dev, st.st_ino)


def index(raw_names, names):
    """name -> [(path, bytes)] of RAW_NAMES rows whose name is wanted (one streamed pass)."""
    out = {}
    if not raw_names or not os.path.isfile(raw_names):
        return out
    with open(raw_names, newline="", encoding="utf-8", errors="replace") as fh:
        rows = csv.reader(fh, delimiter="\t")
        head = next(rows, [])
        i, j, k = head.index("name"), head.index("path"), head.index("bytes")
        for r in rows:
            if len(r) > max(i, j, k) and r[i] in names:
                try:
                    out.setdefault(r[i], []).append((r[j], int(r[k])))
                except ValueError:
                    pass
    return out


def names_inside(roots, wanted):
    """How many names each wanted file has inside the checked paths: they all go together, so none of them is another copy."""
    seen = {}
    for root in roots:
        walk = [(os.path.dirname(root), [], [os.path.basename(root)])] if os.path.isfile(root) else os.walk(root)
        for d, _dirs, fs in walk:
            for f in fs:
                p = os.path.join(d, f)
                try:
                    st = os.lstat(p)
                except OSError:
                    continue
                if (st.st_dev, st.st_ino) in wanted:
                    seen.setdefault((st.st_dev, st.st_ino), set()).add(os.path.realpath(d) + "/" + f)
    return {k: len(v) for k, v in seen.items()}


def is_there(path, size):
    """The copy that the list names, looked at now: the list is made once a day, and the copy may be gone since."""
    try:
        return os.stat(path).st_size == size
    except OSError:
        return False


def check(paths, raw_names=RAW_NAMES):
    """[(path, verdict, reason, last copies)] with verdict NO or LASTCOPY_OK."""
    files = {p.rstrip("/"): list(kept_files(p.rstrip("/"))) for p in paths}
    roots = [os.path.realpath(r) for r in files]
    idx = index(raw_names, {f for fs in files.values() for _p, f, _b, _n, _i in fs})
    inside = names_inside(files, {i for fs in files.values() for _p, _f, _b, n, i in fs if n > 1})
    out = []
    for root, fs in files.items():
        last = []
        for p, name, size, nlink, number in fs:
            if nlink > inside.get(number, nlink):          # one more name of it than the checked paths hold
                continue
            if any(b == size and not any((os.path.realpath(q) + "/").startswith(r + "/") for r in roots) and is_there(q, b)
                   for q, b in idx.get(name, [])):
                continue
            last.append((p, size))
        if last:
            big = sorted(last, key=lambda x: -x[1])
            out.append((root, "NO", f"last copy: {len(last)} recorded/captured/downloaded files with no other copy, e.g. "
                        f"{big[0][0]} ({big[0][1] / 1e6:.1f} MB); waits for the owner's own yes", big))
        else:
            out.append((root, "LASTCOPY_OK", f"{len(fs)} data files, each with another copy", []))
    return out


def main(argv):
    paths, raw, outf, quiet = [], RAW_NAMES, "", False
    it = iter(argv)
    for a in it:
        if a == "--raw-names":
            raw = next(it, "")
        elif a == "--out":
            outf = next(it, "")
        elif a == "--quiet":
            quiet = True
        else:
            paths.append(a)
    if not paths or any(not os.path.exists(p) for p in paths):
        print("last_copy: give existing paths", file=sys.stderr)
        return 2
    if not os.path.isfile(raw):
        print(f"last_copy: no list of the raw stores at {raw}: only another name of the same file counts as a copy", file=sys.stderr)
    rows = check(paths, raw)
    if outf:
        new = not os.path.isfile(outf)
        with open(outf, "a", encoding="utf-8") as fh:
            if new:
                fh.write("path\tverdict\treason\n")
            for root, v, why, _l in rows:
                if v == "NO":
                    fh.write(f"{root}\tNO\t{why}\n")
    for root, v, why, last in rows:
        print(f"{v:12} {root}  {why}")
        if not quiet:
            for p, b in last[:5]:
                print(f"    LAST COPY {b / 1e6:8.1f} MB  {p}")
    return 1 if any(v == "NO" for _r, v, _w, _l in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
