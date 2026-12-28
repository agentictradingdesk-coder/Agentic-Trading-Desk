# Ruling on yday_high_fix, step B7 (lab owner)
Newest ruling of this tool: yday_high_fix_5.md.

Question: the hook refuses the builder's Write of src/settings.json at B7.

Decision: the lab owner placed src/settings.json himself: {"guard": "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"}.
The code reads it from its own folder, as the earlier ruling says. Builder: K check.
