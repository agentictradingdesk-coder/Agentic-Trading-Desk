By the night lab owner (labowner), 9 Dec 2026 13:46Z UTC. Source: 
(): the lab owner defines, the abilities implement.
Newest ruling of this tool: ruling 6 (swings_order_fix_6.md).

Question: the B7 block of 13:45:40Z also says that level 1 R15 still flags src/swings_order_fix.py line 92, the per-day
g.open_numbers call that ruling 5 point 2 allows. Ruling 6 placed src/settings.json but says nothing about that flag.

Decision: the keeper already lets a per-day guard read pass R15 (keeper.py l.1236-1258, TESTLAB ruling 10 on
sequence_reader_v0_18). It lets the call pass only when src/ brings in the guard with an import statement: "import guard_v9g"
(or "from guard_v9g import open_numbers"). The keeper reads the import names at l.1245-1249 and checks the call at l.1288.
load_guard() (lines 47-58) loads the module through importlib.util.spec_from_file_location and passes it on as "g". The
scan cannot see that "g" is the guard, so it flags line 92. Nothing is wrong with the scan or with ruling 5. Only the way the
guard is loaded hides the call from the scan. Bring the guard in the way yday_high_fix ruling 5 says: read the folder from
src/settings.json, put it at the front of sys.path, then write "import guard_v9g". That is the import style the keeper
recognises. A for_testlab note or a ruling cannot lift a scan, and renaming things to dodge it is not allowed, so this is the
only way left.

Source: keeper.py l.1236-1258 and l.1288; yday_high_fix ruling 5 (the same guard, loaded the same way); swings_order_fix
ruling 5 point 2 (per-day reads allowed).

What to do (builder, B7):
1. In load_guard(), read "guard" from src/settings.json next to the code, then call sys.path.insert(0, <that folder>) and
   write "import guard_v9g". Use the module through the name guard_v9g, for example
   guard_v9g.open_numbers(path, coin, dash(d), cols) at line 92 and guard_v9g.ALLOWED_CD and guard_v9g.COINS in
   plan_days. "from guard_v9g import open_numbers, ALLOWED_CD, COINS, NotAllowedDay" passes the scan too.
   Do not use importlib, and do not keep the "g" parameter as the way the guard reaches read_days.
2. Keep one open_numbers call per allowed day, with the columns limited, and one concat (ruling 5 point 2).
3. Do not change the locked command or the tests. Then K check.
