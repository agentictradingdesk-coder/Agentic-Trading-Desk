"""Planted labs and drives for the tests of tidy_drive_receipts, and readers of its receipts written apart from the tool.

Everything lives under pytest's tmp_path. Nothing here reads src/: a receipt is taken apart with gzip, zlib and csv alone."""
import contextlib
import csv
import datetime
import gzip
import hashlib
import io
import json
import os
import pathlib
import shutil
import sys
import zlib

import pytest
import tidy_drive

ST = "20261201T000000Z"
ST2 = "20261202T000000Z"
PREFIX = "_HOLD_TIDY_"
HOLD_COLS = ["path", "hold_path", "bytes", "files", "newest_utc", "owner", "said_utc", "said_by", "yes_file", "status", "keep"]
NEW_COLS = ["original", "bytes", "status"]
OLD_COLS = ["hold_file", "original", "bytes", "status"]


def put(path, what):
    """A file of so many bytes (no disk blocks are written), or with the given bytes."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        if isinstance(what, bytes):
            fh.write(what)
        else:
            fh.truncate(what)


def write_rows(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_rows(path):
    """A plain TSV receipt: its header and rows."""
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    return rows[0], rows[1:]


def take_apart(raw):
    """The bytes of a purge receipt: the hold folders of its leading # lines, the header, the rows."""
    text = raw.decode("utf-8", "surrogateescape")
    folders = []
    while text.startswith("#"):
        line, _, text = text.partition("\n")
        assert line.startswith("# hold"), line
        folders.append(line[len("# hold"):].strip())
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
    return folders, rows[0], rows[1:]


def read_packed(path):
    return take_apart(gzip.decompress(pathlib.Path(path).read_bytes()))


def read_cut(path):
    """The whole rows of a gzip file that has no end: as far as it reads."""
    raw = zlib.decompressobj(31).decompress(pathlib.Path(path).read_bytes())
    return take_apart(raw[:raw.rfind(b"\n") + 1])


def old_rows(folders, rows):
    """The old four columns: hold_file is the hold folder of the drive that holds the path, then the path."""
    by_len = sorted(folders, key=len, reverse=True)
    out = []
    for orig, size, status in rows:
        folder = next(f for f in by_len if orig.startswith(os.path.dirname(f) + "/"))
        out.append([folder + orig, orig, size, status])
    return out


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def picture(folder):
    """Every file and folder below folder, with size, time and content (small files only): to show that nothing changed."""
    out = {}
    for d, _, fs in os.walk(folder):
        out[d] = "folder"
        for f in fs:
            p = os.path.join(d, f)
            st = os.lstat(p)
            out[p] = (st.st_size, st.st_mtime_ns, sha(p) if st.st_size < 1_000_000 else "")
    return out


class Lab:
    """A planted lab with its receipts, its approved folder and one or more drives."""

    def __init__(self, root, drives=1, mod=None, **settings):
        root = pathlib.Path(root)
        root.mkdir(parents=True)
        self.root = pathlib.Path(os.path.realpath(root))
        self.mod = mod or tidy_drive
        self.home = self.root / "lab"
        self.ops = self.home / "ops" / "tidy"
        self.receipts = self.ops / "receipts"
        self.approved = self.home / "approved" / "tidy"
        self.drives = [self.root / f"drive{i}" for i in range(drives)]
        for d in [self.receipts, self.approved, self.ops / "open", *self.drives]:
            d.mkdir(parents=True)
        self.settings = {"reach": [str(d) for d in self.drives], "never": [], "never_words": [], "hold_hours": 24,
                         "keep_small_mb": 5, "open_snapshot_seconds": 86400, "named_in": [], "watch_files": [], **settings}

    @property
    def drive(self):
        return self.drives[0]

    def purge_file(self, st=ST):
        return self.receipts / f"PURGE_{st}.tsv.gz"

    def plain_file(self, st=ST):
        return self.receipts / f"PURGE_{st}.tsv"

    def part_file(self, st=ST):
        return self.receipts / f"PURGE_{st}.tsv.gz.part"

    def killed_files(self, st=ST):
        return sorted(self.receipts.glob(f"PURGE_{st}_KILLED_*"))

    def hold_dir(self, st=ST, i=0):
        return self.drives[i] / (PREFIX + st)

    def held(self, path, st=ST):
        """Where a hold of that stamp puts the path."""
        d = next(x for x in self.drives if str(path).startswith(str(x) + "/"))
        return pathlib.Path(str(d / (PREFIX + st)) + str(path))

    def plant_hold(self, trees, st=ST, keep=""):
        """A hold made earlier: {path: {name in it: size or bytes}} or {path: size or bytes}, with its HOLD receipt."""
        rows = []
        for path, tree in trees.items():
            hp = self.held(path, st)
            if isinstance(tree, dict):
                hp.mkdir(parents=True, exist_ok=True)
                for name, what in tree.items():
                    put(str(hp) + "/" + name, what)
            else:
                put(hp, tree)
            n = len(tree) if isinstance(tree, dict) else 1
            rows.append([str(path), str(hp), 0, n, "2026-11-30T00:00Z", "owner", "2026-11-30T12:00Z", "owner",
                         "YES_owner_20261130T120000Z.tsv", "HELD", keep])
        write_rows(self.receipts / f"HOLD_{st}.tsv", HOLD_COLS, rows)

    def yes(self, paths, keep=""):
        """A yes file for the paths; its place is returned."""
        p = self.approved / "YES_owner_20261130T120000Z.tsv"
        write_rows(p, ["path", "owner", "said_utc", "said_by", "source", "keep"],
                   [[str(x), "owner", "2026-11-30T12:00Z", "owner", "test", keep] for x in paths])
        return str(p)

    @contextlib.contextmanager
    def patched(self):
        """The tool's own folders and settings turned to this lab; every open file is seen, none is in it."""
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(self.mod, "LAB", str(self.home))
            mp.setattr(self.mod, "OPS", str(self.ops))
            mp.setattr(self.mod, "OPEN_DIR", str(self.ops / "open"))
            mp.setattr(self.mod, "APPROVED", str(self.approved))
            mp.setattr(self.mod, "settings", lambda *_a, **_k: dict(self.settings))
            mp.setattr(self.mod, "lsof_view", lambda: (["/nowhere/open"], True, 50, 50))
            yield mp

    def run(self, *argv):
        """One command in this process: its exit code and what it printed."""
        out = io.StringIO()
        with self.patched(), contextlib.redirect_stdout(out):
            code = self.mod.main(list(argv))
        return code, out.getvalue()

    def child_command(self, *argv):
        """The same tool installed in the planted lab as tools/disk/tidy_drive.py, for a run that gets killed."""
        tool = self.home / "tools" / "disk" / "tidy_drive.py"
        tool.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(self.mod.__file__), tool)
        with open(self.home / "team.toml", "w", encoding="utf-8") as fh:
            fh.write("[tidy_drive]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in self.settings.items()))
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        (self.ops / "open" / f"OPEN_{now}.txt").write_text("# planted\n/nowhere/open\n")
        return [sys.executable, "-B", str(tool), *argv]

    def hold_stamp(self):
        """The stamp of the one hold of this lab."""
        (p,) = self.receipts.glob("HOLD_*.tsv")
        return p.name[5:-4]
