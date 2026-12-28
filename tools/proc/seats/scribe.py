"""Scribe's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026). The shared checks R1-R5 and the fix
are in crew_common.py; the meaning of each: docs/procedures/CREW_PROCEDURES.md."""
import glob
import importlib.util
import os

_s = importlib.util.spec_from_file_location("proc_crew_common_scribe", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                         "crew_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def s1_hourly_live(c):
    """The hourly check of the live services ran this hour, and its note is in ops/scribe/ (role file, step 5)."""
    r = C.r4_duty_done(c, "hourly_live", done_min=30)
    if not r.get("ok"):
        return r
    notes = sorted((C.stamp_of(os.path.basename(p)), os.path.basename(p)) for p in glob.glob(os.path.join(c["P"]["OPS"], "*.md"))
                   if C.stamp_of(os.path.basename(p)) and C.stamp_of(os.path.basename(p)) <= c["t"])
    if not notes or (c["t"] - notes[-1][0]).total_seconds() > C.HOURLY_NOTE_MIN * 60:
        return C.bad(c, "LIVE_NOTE_MISSING", r["evidence"] + "; but the newest note in ops/scribe/ is " +
                     (f"{notes[-1][1]}" if notes else "none") + f" (line {C.HOURLY_NOTE_MIN} min)",
                     fix="write this hour's note: one line per service, the incidents, the pastes (your role file, step 5)")
    return C.ok(r["evidence"] + f"; note {notes[-1][1]}")

_m = C.make("scribe", {"S1": s1_hourly_live})
context, CHECKS, FIXES, DOC, INVESTIGATE = _m["context"], _m["CHECKS"], _m["FIXES"], _m["DOC"], _m["INVESTIGATE"]
