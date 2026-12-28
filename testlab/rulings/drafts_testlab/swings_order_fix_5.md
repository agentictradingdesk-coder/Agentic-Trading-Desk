# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_4.md.

Question: R13 refuses the typed guard path, and the locked command has no guard argument; R15 refuses open_numbers in a loop, but the
guard reads one day per call.

Decision:
1. Guard path: the lab's way, as cache_every_coin_zip and sequence_reader_v0_18 do it. The path goes in src/settings.json, next to
   the code: {"guard": "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"}. The code reads it from its own folder
   (os.path.dirname(__file__)). No path is typed in the code, and the locked command and tests stay as they are.
2. Per-day reads: allowed for this tool. guard_v9g.open_numbers reads one allowed day per call by design (that is how it refuses
   days not allowed). Call it once per allowed day of the coin, columns limited to those the tool uses, and concat once. That is
   one read of each day. R15 is met as long as no day is read twice and nothing is read inside the per-point loops.
3. Builder: make the two changes, then K check.
