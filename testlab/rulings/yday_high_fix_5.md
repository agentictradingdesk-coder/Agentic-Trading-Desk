# Ruling on yday_high_fix, step B7 (lab owner)
Newest ruling of this tool: yday_high_fix_4.md.

Question: R13 refuses the typed guard path; the locked command has no --guard argument.

Decision: as swings_order_fix ruling 5 and the released tools do it, the path goes in src/settings.json next to the code:
{"guard": "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"}. The code reads it from os.path.dirname(__file__) and inserts it
on sys.path before importing guard_v9g. No path is typed in the code; the locked command and tests stay as they are. ARCHITECTURE 8.3
may name the settings file. Builder: change it, then K check.
