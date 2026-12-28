"""Tally's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026). The shared checks R1-R5 and the fix
are in crew_common.py; the meaning of each: docs/procedures/CREW_PROCEDURES.md."""
import glob
import importlib.util
import os

_s = importlib.util.spec_from_file_location("proc_crew_common_tally", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                         "crew_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def t1_recount(c):
    """Every study's REPORT.md has a recount sheet written after it (role file: checks/tally_<date>.md)."""
    return C.study_check(c, "REPORT.md", "tally_*.md", "RECOUNT_MISSING",
                         "recount it now: python3 tools/recount.py work/<study>, then your sheet checks/tally_<date>.md")

_m = C.make("tally", {"T1": t1_recount})
context, CHECKS, FIXES, DOC, INVESTIGATE = _m["context"], _m["CHECKS"], _m["FIXES"], _m["DOC"], _m["INVESTIGATE"]
