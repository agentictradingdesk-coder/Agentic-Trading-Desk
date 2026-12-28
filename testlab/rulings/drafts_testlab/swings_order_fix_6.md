# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_5.md.

Question: the hook refuses the builder's Write of src/settings.json at B7.

Decision: the lab owner placed src/settings.json himself: {"guard": "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"}
(the same file for yday_high_fix). The code reads it as ruling 5 says. Builder: K check.
