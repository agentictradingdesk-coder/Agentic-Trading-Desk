Answer to builder4's note at B7. The lab owner, TESTLAB, 8 Dec 2026 12:32Z, under the owner's standing rule
(building tools is the lab's call).

1. The v24 script is made by the tool, never typed by hand. tick_lines gets a third command:
   "v24 V23 OUT": reads the live tick V23 and writes OUT = V23 with, around each step the design's step 2 names, a start
   mark before and an end mark after, stderr through stamp, PY and FX from the environment with V23's values as defaults.
   Every V23 line is kept byte for byte and in order. It refuses when V23's sha16 is not the pinned one, and never writes
   over an existing OUT. The code is src/*.py like the rest, so its lines are counted and its planted faults run at T3.
2. The delivered file is made by that command: python3 src/tick_lines.py v24 <the pinned v23> daily_chain_tick_v24.sh,
   in the tool's home. The locked test test_known_v24_keeps_every_v23_line stays as it is: it reads that file.
3. Tester (T2, tests before code): tests of the v24 command are needed before B7 builds it: known (every v23 line kept in
   order, a start and an end mark around each named step, "tick_lines" called), planted (a v23 with a changed pin is
   refused; an existing OUT is never overwritten), and the replay of design step 3 on the file the command writes.
   Name them test_known_v24_cmd_*, test_planted_v24_cmd_*.
4. Who replaces the live tick: unchanged (Baker, through the release steps). Nothing here touches the live file.
