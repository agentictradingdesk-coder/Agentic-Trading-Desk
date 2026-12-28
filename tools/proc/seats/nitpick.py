"""Nitpick's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026). The shared checks R1-R5 and the fix
are in crew_common.py; the meaning of each: docs/procedures/CREW_PROCEDURES.md."""
import glob
import importlib.util
import os

_s = importlib.util.spec_from_file_location("proc_crew_common_nitpick", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                         "crew_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def n1_question_read(c):
    """Every study's QUESTION.md was read cold: checks/nitpick_question_<date>.md written after it."""
    return C.study_check(c, "QUESTION.md", "nitpick_question_*.md", "QUESTION_NOT_READ",
                         "read the question cold now (prompts/start_nitpick_question.md)")


def n2_report_checked(c):
    """Every study's REPORT.md was checked against its question: checks/nitpick_<date>.md written after it."""
    return C.study_check(c, "REPORT.md", "nitpick_2*.md", "REPORT_NOT_CHECKED",
                         "check the work against the question and the rules now (python3 tools/check_progress.py work/<study>)")

_m = C.make("nitpick", {"N1": n1_question_read, "N2": n2_report_checked})
context, CHECKS, FIXES, DOC, INVESTIGATE = _m["context"], _m["CHECKS"], _m["FIXES"], _m["DOC"], _m["INVESTIGATE"]
