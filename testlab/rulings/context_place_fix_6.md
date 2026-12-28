# Ruling on context_place_fix, step B7 (lab owner)
Newest ruling of this tool: context_place_fix_5.md.

Question: three level-1 findings: R13 typed paths, R15b on reading settings.json, R15 on open_numbers in a loop.

Decision:
1. The lab owner placed src/settings.json: {"guard_dir": "${HOME_DIR}/volat_release/TestLab/day_guard/current/src",
   "one_place": "${DATA_DRIVE}/LAB_DATA/ONE_PLACE"}. That clears R13.
2. R15b is about data reads. Reading the tool's own small settings.json once at start is configuration, not data, and it is
   allowed (line 167).
3. R15: the per-day guard loop is allowed (lines 211, 410). guard_v9g.open_numbers reads one allowed coin-day per call, and any
   other read of the numbers is refused as RawAllDays. Each day is read once, with only the columns used, and concatenated once.
These two findings are accepted for this tool by this ruling. Builder: K check.
