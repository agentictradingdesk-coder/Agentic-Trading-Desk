"""Pixel's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026). The shared checks R1-R5 and the fix
are in crew_common.py; the meaning of each: docs/procedures/CREW_PROCEDURES.md."""
import glob
import importlib.util
import os

_s = importlib.util.spec_from_file_location("proc_crew_common_pixel", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                         "crew_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

_m = C.make("pixel", {})
context, CHECKS, FIXES, DOC, INVESTIGATE = _m["context"], _m["CHECKS"], _m["FIXES"], _m["DOC"], _m["INVESTIGATE"]
