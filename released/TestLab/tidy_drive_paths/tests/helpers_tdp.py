"""Helpers of the tidy_drive_paths tests (tester, 2026-12-13): the planted lab of the older editions and one way to search.

The planted lab is class Lab of tidy_drive_notes_only's tests, run in this process by tidy_drive_readers' tests (R.run_in);
both are reached through the tests of tidy_drive_holes (H). Nothing here touches a real drive.
"""
import contextlib
import csv
import hashlib
import importlib.util
import io
import os

import pytest

try:
    import tidy_drive as T
except ModuleNotFoundError:
    T = None

COLUMNS = ["path", "reader", "kind", "line", "text", "sha16"]         # answers.toml, output_row


def find_tools():
    """testlab/tools, looked for from this file upwards (a copy of the tests finds it too)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "testlab", "tools")
        if os.path.isdir(os.path.join(p, "tidy_drive_holes")):
            return p
        d = os.path.dirname(d)
    raise AssertionError("testlab/tools/tidy_drive_holes not found above this file")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


H = load(os.path.join(find_tools(), "tidy_drive_holes", "tests", "test_tidy_drive_holes.py"), "holes_edition_tests")
R, P = H.R, H.P
for _m in (H, R):                                                     # the older files look for the same module
    vars(_m)["T"] = T
P.SRC = T.__file__ if T else os.path.join(os.path.dirname(os.path.abspath(__file__)), "no_code_yet.py")


def need():
    if T is None:
        pytest.fail("no tool yet: src/tidy_drive.py cannot be imported")


def write(path, text):
    os.makedirs(os.path.dirname(str(path)), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(text if isinstance(text, bytes) else text.encode("utf-8", "surrogateescape"))
    return str(path)


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def search(paths, roots, **more):
    """code_search's three answers."""
    need()
    with contextlib.redirect_stdout(io.StringIO()):
        return T.code_search([str(p) for p in paths], dict({"code_roots": [str(r) for r in roots]}, **more))


def kinds(paths, roots, **more):
    """{(path, file): (kind, line)} of one search that must be whole."""
    found, unknown, last = search(paths, roots, **more)
    assert (unknown, last) == ({}, "")
    return {(p, str(r)): (r.kind, r.line) for p, rs in found.items() for r in rs}


def checks_dir(lab):
    return os.path.join(lab.lab, "ops", "tidy", "checks")


def newest(lab):
    """The newest READERS file's plain name."""
    return R.readers_files(lab)[-1]


def table(lab, name=None):
    """The rows of a READERS file as dicts, its six columns checked."""
    with open(os.path.join(checks_dir(lab), name or newest(lab)), newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == COLUMNS
    assert all(len(r) == len(COLUMNS) for r in rows)
    return [dict(zip(COLUMNS, r)) for r in rows[1:]]


def short(lab):
    """(reader's plain name, kind, line) of every row, in file order."""
    return [(os.path.basename(r["reader"]), r["kind"], r["line"]) for r in table(lab)]


def yes(lab, rows, name="YES_owner_S.tsv", keep="notes"):
    """A yes file with the new column: rows of (path, unsure_seen)."""
    head = ["path", "owner", "said_utc", "said_by", "source", "keep", "unsure_seen"]
    out = os.path.join(lab.lab, "approved", "tidy", name)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\t".join(head) + "\n")
        fh.writelines("\t".join([str(p), "owner", "2026-12-13T09:00Z", "owner", "thread", keep, seen]) + "\n" for p, seen in rows)
    return out


def refusal(run, path):
    """The one REFUSED line of the path, without its start."""
    start = f"REFUSED {path}: "
    got = [x[len(start):] for x in run.stdout.splitlines() if x.startswith(start)]
    assert len(got) == 1, run.stdout
    return got[0]
