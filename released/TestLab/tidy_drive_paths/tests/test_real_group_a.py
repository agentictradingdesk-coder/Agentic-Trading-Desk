"""Real files, only read: the ten folders of the lab owner's yes file, searched in the crew's own programs (tester, 2026-12-13).

REAL_SAMPLE is today's answer for the ten folders (the real_sample of the contract). The whole real search is in
test_real_tidy_drive_paths.py, which uses check_row and holds_path of this file.
"""
import os
import re

from helpers_tdp import R, need, search, sha16

REAL_SAMPLE = "${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/checks/READERS_20261213T064447Z.tsv"
REAL_YES = "${HOME_DIR}/dev/AI_Trading_Team/approved/tidy/YES_testlab_20261213T060521Z_groupA.tsv"
REAL_ROOT = "${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff"
DRIVE = "${DATA_DRIVE}"
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def folders():
    return [r["path"] for r in R.real_rows(REAL_YES)]


def line_of(reader):
    """The reader's line as its file holds it now, opened by this test and not by the tool."""
    with open(reader, "rb") as fh:
        return fh.read().split(b"\n")[reader.line - 1].decode("utf-8", "replace")


def check_row(path, reader):
    line = line_of(reader)
    assert CONTROL.sub(" ", reader.text).rstrip() == CONTROL.sub(" ", line[:160]).rstrip(), reader
    assert reader.kind in ("READER", "UNSURE") and reader.sha16 == sha16(reader)
    assert re.search(r"(?<![\w.-])" + re.escape(os.path.basename(path)) + r"(?![\w.-])", line), (path, reader, line[:300])


def holds_path(path, reader):
    """Does the READER's line lead to the folder (lab owner ruling 2, point 2): a its full path, b a path in the line that
    really leads there, c the last name joined to a base, when the file writes a folder above it and the names between."""
    line, name = line_of(reader).replace("\\", ""), os.path.basename(path)
    if re.search(r"(?<![\w.-])" + re.escape(path) + r"(?![\w.-])", line):
        return True
    starts = [os.path.dirname(reader), DRIVE]
    while os.path.dirname(starts[0]) != starts[0]:
        starts.insert(0, os.path.dirname(starts[0]))

    def leads(written):
        return {os.path.realpath(p) for p in {os.path.join(s, written) for s in starts} if "\0" not in p}

    for m in re.finditer(r"[^\s'\"`=:;,()<>|]*" + re.escape(name) + r"(?![\w.-])", line):
        if "/" in m.group() and path in leads(m.group()):
            return True
    if not re.search(r"[$+}/(,]\s*f?['\"]?[^'\"\s]*" + re.escape(name), line):
        return False                                                   # the plain word: no join and no path before it
    with open(reader, "rb") as fh:
        text = fh.read().decode("utf-8", "replace")
    tops, above, between = set(), os.path.dirname(path), []            # folders above whose names between all stand in the file
    while above.count("/") >= 2:
        if all(re.search(r"(?<![\w.-])" + re.escape(n) + r"(?![\w.-])", text) for n in between):
            tops.add(above)
        between.append(os.path.basename(above))
        above = os.path.dirname(above)
    written = {w.rstrip("/") or "/" for w in re.split(r"[\s'\"`=:;,()<>|{}]+", text) if "/" in w}
    return any(tops & leads(w) for w in written)


def test_known_holds_path_true_and_false(tmp_path):
    """The check itself, on planted files; it needs no tool (lab owner ruling 2)."""
    class At(str):
        line = 1

    top = os.path.realpath(tmp_path)
    look, lab, way = f"{top}/drive/lab/look", f"{top}/drive/lab", f"{top}/code/way"
    for d in ("drive/lab/look", "drive/els/look", "code"):
        os.makedirs(os.path.join(top, d))
    os.symlink(lab, way)
    cases = [
        (True, "the full path", f"ls {look}/x"),
        (True, "a path through a link", f"ls {way}/look/x"),
        (True, "a base that is a link", f"B={way}\nls $B/look/x"),
        (True, "a base that is the real parent", f"B={lab}/\nls $B/look/x"),
        (True, "the parent in os.path.join", f"B = '{lab}'\nP = os.path.join(B, 'look')"),
        (True, "a base at the top folder, the name between in the join", f"B={top}/drive\nls $B/lab/look/x"),
        (False, "the plain word, the parent named", f"D = '{lab}'\nn = row[\"look\"]"),
        (False, "the path with a 2 after it", f"ls {look}2/x"),
        (False, "another base, a path below the same top folder", f"A={top}/drive/notes\nB={top}/other\nls $B/look/x"),
        (False, "the top folder, the name between missing", f"B={top}/drive\nls $B/els/look/x"),
        (False, "a lone slash is no folder above", "cd /\nls $B/look/x"),
    ]
    for n, (want, why, text) in enumerate(cases):
        reader = At(f"{top}/code/case{n}.txt")
        reader.line = text.count("\n") + 1
        with open(reader, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        assert holds_path(look, reader) is want, why


def test_real_group_a_folders_in_the_crews_own_programs():
    need()
    paths = folders()
    assert len(paths) == 10
    found, unknown, last = search(paths, [REAL_ROOT], reach=[DRIVE], code_search_seconds=300)
    assert unknown == {} and last == ""
    for p, readers in found.items():
        for r in readers:
            check_row(p, r)
            assert r.kind == "UNSURE" or holds_path(p, r), (p, r, r.text)


def test_real_sample_readers_are_kept_only_for_the_path():
    """Each reader of today's answer under REAL_ROOT that holds the folder's full path is still one, as READER."""
    need()
    paths = folders()
    rows = [(x["path"], x["reader"]) for x in R.real_rows(REAL_SAMPLE) if x["reader"].startswith(REAL_ROOT + "/")]
    assert rows and {p for p, _ in rows} <= set(paths)
    found = search(paths, [REAL_ROOT], reach=[DRIVE], code_search_seconds=300)[0]
    got = {(p, str(r)): r.kind for p, rs in found.items() for r in rs}
    for p, f in rows:
        if not os.path.isfile(f):                                     # a live folder: a file of 13 Dec may be gone
            continue
        with open(f, "rb") as fh:
            full = re.search(re.escape(p.encode()) + rb"(?![\w.-])", fh.read())
        if full:
            assert got.get((p, f)) == "READER", (p, f)
