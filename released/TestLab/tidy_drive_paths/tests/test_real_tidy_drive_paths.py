"""The whole real search of the ten folders (ASK.md, Accepted when 2 and 3), only read (tester, 2026-12-13).

It calls code_search with the lab's own settings and the three keys of ASK.md "Settings to change", not hold --dry: hold
would write into the live ops/tidy and ask lsof for every open file, which no sandbox shows whole.
"""
import contextlib
import fnmatch
import io
import os
import re
import tomllib

from helpers_tdp import T, need
from test_real_group_a import DRIVE, check_row, folders, holds_path

REAL_SAMPLE = "${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/checks/READERS_20261213T064447Z.tsv"     # today's answer: 1,195 and 85 rows
REAL_TOML = "${HOME_DIR}/dev/AI_Trading_Team/team.toml"
TEAM = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/"
RECORDS = [TEAM + x for x in ("DSK/FOLDER_LEDGER_V1.tsv", "DSK/inventory/INV_*.tsv", "DSK/trees_daily", "DSK/trees_hourly",
                              "DSK/disk_manager", "DSK/hourly_watch", "DSK/notes", "ARCH/audit/wdblack_grow_*.tsv")]
SKIPPED = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/orch1_20260817/runner"
TWO = [DRIVE + "/volat_lab/look", DRIVE + "/judge_scratch/work_EXTREV"]
LINE = re.compile(r"code search: (\d+) roots, (\d+) files read in ([\d.]+) s, (\d+) skipped, (\d+) record files left out")


def is_record(path):
    return path.endswith((".tsv", ".json", ".csv", ".ipynb")) and any(
        fnmatch.fnmatch(path, e) or path.startswith(e + "/") for e in RECORDS)


def test_real_whole_search_names_only_path_readers_in_under_300_s():
    need()
    with open(REAL_TOML, "rb") as fh:
        s = tomllib.load(fh)["tidy_drive"]
    s.update(reader_skip_records=RECORDS, code_skip_paths=[SKIPPED], code_search_workers=8)
    paths, out, load = folders(), io.StringIO(), os.getloadavg()
    assert set(TWO) <= set(paths) and len(paths) == 10
    with contextlib.redirect_stdout(out):
        found, unknown, last = T.code_search(paths, s)
    m = LINE.search(out.getvalue())
    assert m and int(m.group(2)) > 100_000 and int(m.group(5)) > 0, out.getvalue()
    assert "CUT SHORT" not in last
    folder_not_read = [x for x in unknown.values() if not x.endswith("not searched)")]
    assert folder_not_read == []                                       # else no reader is shown and nothing below is checked
    for p in paths:
        for r in found.get(p, []):
            assert not is_record(str(r)) and not str(r).startswith((SKIPPED + "/", p + "/")), r
    for p in TWO:
        for r in found.get(p, []):
            check_row(p, r)
            assert r.kind == "UNSURE" or holds_path(p, r), (p, r, r.text)
    assert float(m.group(3)) < 300, f"{m.group(0)}; load before {load}, after {os.getloadavg()}"
