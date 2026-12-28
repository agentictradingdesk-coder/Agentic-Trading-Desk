# TRUTH_TRAIL: the card (edition 2)

**Edition 2 (TRT, the JUDGE lane, 6 Oct 2026, board item 6c)** = CARD_TRUTH_TRAIL_V1.md (1352e75775aac595) plus the results table of its tests in part 5 (at the end) with the T5 hash, nothing else: no rule, setting, case, answer, producer or reading changed (the JUDGE, FOR TRT ). Producer code/prod_TRUTH_TRAIL_v1.py (ee992a7e1dee0cc8); the reading code/oracle_TRUTH_TRAIL_v1.py (64d1251322d837a4); the prover code/prove_TRUTH_TRAIL_v1.py (81cf38864467ca4b); the build driver ${DATA_DRIVE}/judge_scratch/work_TRT/drive_l0b_TRUTH_TRAIL_v1.py (5759a940ef080bf5). OPEN-T1 to T5 ruled A (the JUDGE, FOR TRT 10:25:01Z, on ).

Producer TRUTH_TRAIL (TRT, the JUDGE lane, 6 Oct 2026, board item 6c, PAPER F258): for every fire and entry (fade, ride), every plan of the owner's trail grid run on the fire's TRUTH_PATH path, and the two take-before-stop pairs TRUTH_NET lacks. 3,248 settings: 1,080 trail plans per fire, three settings each (net, secs, exit), and 8 fixed pairs. Built on TRUTH_PATH: its path at full resolution, read with TRUTH_PATH's own code (code/prod_TRUTH_PATH_v1.py c470cd10d20d1e55, imported unchanged, checked by its sha16). The grid is the owner's, never changed. Form: CARD_TRUTH_NET_V2.md (6a81c6e1e55f89f5) and CARD_TRUTH_GRADE_V2.md (037c642510eadb75); base CARD_TRUTH_PATH_V3.md (07fd3b2cfc3c5614). Status: defined, for the owner's ruling; build and test next. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**The owner's words** (6 Oct 2026, 08:4xZ to 08:5xZ, as the JUDGE's prompt for TRT quotes them): "did we hit the arm + trail before hitting -0.5, -1, -1.5, -2, -2.5 or -3? And different armed trails at 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.25, 1.5? and the trail 0.1, 0.2, 0.3, 0.4 and 0.5? ... we also have fixed ones like 0.5 before -1, 0.5 before -1.5, 0.5 before -0.5. 0,6 before -0,6/-1/-1.5, 0.8 before -0.5/0.8/-1/-1.5"; "yes, but I want all the arms and trail I told you as settings"; "regarding the gradings, we should look for asymmetries always, in the end the goal is to make money consistently"; "each producer should always have full traceability of what it is producing ... We also need health checks for each layer".

**What it is.** For one fire, one entry and one plan, what a trailing exit kept. A trail plan (entry, window W, arm A, trail T, stop S): the plan waits for the path to reach +A (it is ARMED); once armed it closes when the path falls T below its highest point since the arm (TRAIL); when the path reaches -S before the arm it closes there (STOP); when neither by e + W it closes at e + W (OUT_ARMED when it was armed, OUT when not). Three settings per plan: net, the points kept net of fee; secs, the seconds from the entry to the close; exit, the word for which of the four closed it. Beside: the fixed pairs +0.6 before -0.6 and +0.8 before -0.8 (take +X, stop -Y, out at W: TRUTH_NET's rules), W 60 and 240, fade and ride. The owner's other fixed pairs are TRUTH_NET's own (0.5 before -0.5, -1, -1.5: its S01, S02, S05 to S08; 0.6 before -1, -1.5: S15 to S18; 0.8 before -0.5, -1, -1.5: S21, S22, S25 to S28; the ride's at S41 to S68), so TRUTH_NET's ladder and these 8 hold every pair he named.

**What it is used for.** The money of a trailing exit, per fire, ready as settings for the test bed: any day, any plan, any pile; hits (TRAIL), losses (STOP), the rest (OUT, OUT_ARMED), net per fire, time in trade. The asymmetry the owner asks for, read per situation (entry type, market, coin), never only pooled:
- the race of +A against -S decides profit or loss, and the trail sets the keep: once armed the close level is at or above A - T, at least 0.4 - 0.5 = -0.1, above every stop (-0.5 or lower), so the path meets the trail first; only one state jumping past both can close below the stop (case E11);
- the symmetric pairs +X before -X read the path's skew directly: 0.5 and 1.0 in TRUTH_NET (fade S01, S02, S35, S36; ride S41, S42, S75, S76), 0.6 and 0.8 here: more +X first than -X first is an edge;
- the fade against the ride (the mirror) reads the side.
It is hindsight, never an input at the fire (brief s6).

**How to read it.**
- net is in points net of fee (TRUTH_PATH): a TRAIL close at 0.4 is 0.49 percent of price in the entry's favour. A STOP is -S or lower (never better than its level). OUT and OUT_ARMED are the path's value at e + W.
- secs: from e to the close, exact to the microsecond; 3,600 or 14,400 for OUT and OUT_ARMED.
- exit: TRAIL = armed, then closed by the trail (yes); STOP = the stop before the arm (no); OUT_ARMED = armed, still open at e + W; OUT = neither within W.
- A higher arm is armed later or never; a wider trail keeps more of a long run and gives back more of a short one.
- Empty = TRUTH_PATH's path of that window is empty (NO_FILE, FEED_HOLE: its reason passes through); a 60-minute plan can stand while the 240-minute one is empty. Never read empty as 0.
- Known at e + W, never at the fire. Reading up to a moment t (any day, the test bed): keep the rows with known_at_us at or before t (LAH's ruling); a fire in the last 4 hours of D is known on D+1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** None at the fire (hindsight). After the fact: exit is scored here (which arm, trail and stop paid, and how fast); side and fade or ride by the fade's plans against the ride's; entry by the race +A against -S; why: none.

**The settings.** Blanks: the entry (fade: the fire's side; ride: the mirror), the window W (60, 240 minutes), the arm A (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.25, 1.5), the trail T (0.1, 0.2, 0.3, 0.4, 0.5), the stop S (0.5, 1, 1.5, 2, 2.5, 3; the stop at -S), what is given (net, secs, exit). 2 x 2 x 9 x 5 x 6 = 1,080 plans per fire (540 per entry), three settings each: S0001 to S3240, numbered n - 1 = 1,620 x entry (fade 0, ride 1) + 810 x W (60: 0, 240: 1) + 90 x A (0.4: 0, 0.5: 1, 0.6: 2, 0.7: 3, 0.8: 4, 0.9: 5, 1: 6, 1.25: 7, 1.5: 8) + 18 x T (0.1: 0 to 0.5: 4) + 3 x S (0.5: 0, 1: 1, 1.5: 2, 2: 3, 2.5: 4, 3: 5) + what (net 0, secs 1, exit 2); named <entry>_<W>m_arm<A>_trail<T>_stop<S>_<what>. The fixed pairs: S3241 to S3248, n - 3,241 = 4 x entry + 2 x pair (+0.6 before -0.6: 0; +0.8 before -0.8: 1) + W (60: 0, 240: 1); named net_<entry>_<X>_<Y>_<W>, TRUTH_NET's form. Every setting with its plan and its name is a row of registers/SETTINGS_TRUTH_TRAIL_V1.tsv; the table shows the pattern:

| Setting | Entry | W min | Arm | Trail | Stop | What | Name |
|---|---|---|---|---|---|---|---|
| S0001 | fade | 60 | +0.4 | 0.1 | -0.5 | net | fade_60m_arm0.4_trail0.1_stop0.5_net |
| S0002 | fade | 60 | +0.4 | 0.1 | -0.5 | secs | fade_60m_arm0.4_trail0.1_stop0.5_secs |
| S0003 | fade | 60 | +0.4 | 0.1 | -0.5 | exit | fade_60m_arm0.4_trail0.1_stop0.5_exit |
| S0004 | fade | 60 | +0.4 | 0.1 | -1 | net | fade_60m_arm0.4_trail0.1_stop1_net |
| S0016 | fade | 60 | +0.4 | 0.1 | -3 | net | fade_60m_arm0.4_trail0.1_stop3_net |
| S0019 | fade | 60 | +0.4 | 0.2 | -0.5 | net | fade_60m_arm0.4_trail0.2_stop0.5_net |
| S0091 | fade | 60 | +0.5 | 0.1 | -0.5 | net | fade_60m_arm0.5_trail0.1_stop0.5_net |
| S0721 | fade | 60 | +1.5 | 0.1 | -0.5 | net | fade_60m_arm1.5_trail0.1_stop0.5_net |
| S0811 | fade | 240 | +0.4 | 0.1 | -0.5 | net | fade_240m_arm0.4_trail0.1_stop0.5_net |
| S1621 | ride | 60 | +0.4 | 0.1 | -0.5 | net | ride_60m_arm0.4_trail0.1_stop0.5_net |
| S2431 | ride | 240 | +0.4 | 0.1 | -0.5 | net | ride_240m_arm0.4_trail0.1_stop0.5_net |
| S3240 | ride | 240 | +1.5 | 0.5 | -3 | exit | ride_240m_arm1.5_trail0.5_stop3_exit |
| S3241 | fade | 60 | take +0.6 | | -0.6 | net | net_fade_0.6_0.6_60 |
| S3242 | fade | 240 | take +0.6 | | -0.6 | net | net_fade_0.6_0.6_240 |
| S3243 | fade | 60 | take +0.8 | | -0.8 | net | net_fade_0.8_0.8_60 |
| S3244 | fade | 240 | take +0.8 | | -0.8 | net | net_fade_0.8_0.8_240 |
| S3245 | ride | 60 | take +0.6 | | -0.6 | net | net_ride_0.6_0.6_60 |
| S3246 | ride | 240 | take +0.6 | | -0.6 | net | net_ride_0.6_0.6_240 |
| S3247 | ride | 60 | take +0.8 | | -0.8 | net | net_ride_0.8_0.8_60 |
| S3248 | ride | 240 | take +0.8 | | -0.8 | net | net_ride_0.8_0.8_240 |

The brief holds no metric of this producer: it is new (board item 6c); every setting is the owner's grid or his fixed pairs, and every one is in the settings file exactly once.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for the fires of a day D:

| Input | Producer, code and settings | Days |
|---|---|---|
| the fires | the caller's argument, as TRUTH_PATH's (fire_rows; the owner's ruling 1 of 5 Oct: the CUSUM EXHAUSTION triggers the engine recorded) | D |
| the path | TRUTH_PATH's path at full resolution: every state of its rule 10 (the row in force at e, then each moment of (e, e + W] at which a new row stands, with its value), for the fade and the ride, W 60 and 240, and the same on quotes; read with TRUTH_PATH's own code, prod_TRUTH_PATH_v1.py c470cd10d20d1e55 (its Book, read(), flags_of(), fee(), roster(), fire_rows()), imported unchanged and checked by its sha16 at import, through prod_reader_book_ticker_v2.py (188dc357dba91bd1) and prod_reader_quotes_v2.py (ffaced29df3c7b2c) | D; D+1 when e + W is at or after 24:00; D-1 when e is within 30 s after 00:00 (TRUTH_PATH rule 4) |
| the fee | fee_pp of E1_DIALS_V1.json (980cdc5c5d09d9bf: 0.09), through TRUTH_PATH's fee() | |

Why the states and not TRUTH_PATH's rows (OPEN-T1): its rows keep the value at each whole minute and the new highs and new lows only (CARD_TRUTH_PATH_V3 rule 10; prod_TRUTH_PATH_v1.py class Path); a trail closes on a fall of T from the high, which in general is neither a new low since e nor at a minute mark (case E8), so the rows cannot give the close exactly. The states are the ones TRUTH_PATH itself walks before it keeps its records (prod_TRUTH_PATH_v1.py fire_values: Kw, Qw); health check H3 ties every value back to TRUTH_PATH's built rows.

**Outputs**, per setting, for every fire of the rows given, keyed by its fid: one row per fire and setting (a fire producer, as TRUTH_NET: day(D) gives one row per fire of D; at(e', fire) the view at e').
- net: points net of fee, 6 decimals (the fixed pairs: +X or -Y as the owner writes them, or the close); secs: seconds, exact to the microsecond; exit: TRAIL, STOP, OUT_ARMED or OUT. Or empty with its reason.
- at(e', fire): the read at a moment e': empty NOT_YET before e + W, else the day's row.
- Beside, switched off: every setting on TRUTH_PATH's quotes path (V-QUOTES, named <setting>.quotes_off).
- Rows per day: fires x 6,496 (3,248 settings and their quotes beside): 17 Sep 213 fires 1,383,648 rows; 20 Jul 115 fires 747,040.
- Empty reasons: NO_FILE, FEED_HOLE, NOT_YET.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (TRUTH_PATH rule 16).

**The stamps**. On every value, through the stamper (prod_stamper_v2.py 3dbca3dc161f813a), TRUTH_NET's table with this producer's content:

| Stamp | Content |
|---|---|
| producer | TRUTH_TRAIL (prod_TRUTH_TRAIL_v1.py), TRUTH_PATH's code (prod_TRUTH_PATH_v1.py), the readers, the stamper and SETTINGS_TRUTH_TRAIL_V1.tsv, each with sha16 |
| source | every file read: book_ticker and quotes of each day read, the roster, the dials, the fire list's sources, each with sha16 (the manifest text) |
| as_of | e + W of the setting: the end of what it reads |
| known_at | as_of: never before e + W, never after as_of (LAH's ruling) |
| age_at_entry | e less as_of: -3,600 s or -14,400 s (hindsight) |
| max_staleness | 30 s, the book's normal gap (TRUTH_PATH rule 7) |
| stale | true only when the path is empty FEED_HOLE |
| empty_reason | none, or the reason |

In the built day (the l0b form, registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1 sections 2 and 4): each row name (the setting), the fire's coin, as_of_us = known_at_us = e + W, value, stale, empty_reason, flags with 'fid=<fid>' last; the file's banner (writer sha16, producer, edition file and sha16, day); parts/TRUTH_TRAIL.manifest.tsv (rows, names, coins, file and text sha16, T5 hash, verdict); parts/TRUTH_TRAIL.inputs.tsv (job, driver, edition, settings, writer, each with sha16). A value traces back: its setting (the settings file: entry, W, A, T, S, what) and its fid, to TRUTH_PATH's rows of the same fid and day (TRUTH_PATH.tsv.gz), to the book files named in the manifest, to the raw Tardis files.

**The health checks** (the JUDGE's FOR LYD 08:51:53Z: complete, no look-ahead, day to day, the identities, the seal). Run on every built day, after the file is written and before the seal; a failed check stops the day's seal. They read the built files only (TRUTH_TRAIL.tsv.gz, TRUTH_PATH.tsv.gz, the fire list of the day): no value is recomputed from the book.

| Check | What it reads | Holds when |
|---|---|---|
| H1 complete | the day's ruled fires (registers/RULED_FIRES_V2.tsv or its successor) and every row | rows = fires x 6,496; each (setting, fid) once; every row a value or empty with a reason, never both, never empty 0 |
| H2 no look-ahead | as_of_us, known_at_us of every row | as_of_us = known_at_us = e + W of its setting (e from the fid's fire); none known before its window closed |
| H3 tied to TRUTH_PATH | TRUTH_TRAIL and TRUTH_PATH rows of the same fid | (a) a setting is empty exactly when TRUTH_PATH's path of its entry and window is, with the same reason; (b) every OUT and OUT_ARMED net equals TRUTH_PATH's close of that path (M60 or M240) as written; (c) exit is STOP exactly when TRUTH_PATH's first new low at or below -S comes before its first new high at or above +A within W, and then secs is that low's moment less e and net its value (OPEN-T2 A); a record written within 0.0000005 of a level is reported, not failed (the written value is rounded; the plan compares the exact one); (d) exit is OUT exactly when neither comes within W; the moment of a point is its as_of_us, or its AT:<us> flag once TRUTH_PATH's option A (board 15k) is built |
| H4 identities | TRUTH_TRAIL alone | (a) STOP, with its net and secs, is the same for every T of one (entry, W, A, S); (b) a plan closed (TRAIL or STOP) within 60 minutes has the same net, secs and exit at W 60 and W 240 (when neither path is empty); (c) OUT and OUT_ARMED have secs = W x 60, TRAIL and STOP secs at most W x 60; (d) a STOP net is at or below -S; (e) a fixed pair is +X, -Y, or a close strictly between them |
| H5 day to day | per day: fires, empties per reason, exits per kind, per entry and window | printed beside the days before; judged only by norms the owner rules (none yet: this card invents no number) |
| H6 the seal | SEAL_<D>.tsv and the parts | TRUTH_TRAIL.tsv.gz and its manifest and inputs parts are listed and re-hash equal (code/l0b_seal_v1.py check) |

The code that runs H1 to H6 on built days is not in this package (no new tools): H1 to H4 run in this package's T3 and T4 on the test days (part 5); the day check of every built day is the JUDGE's to assign (FOR JUDGE).

## 3. Where the information comes from, and how it is processed

**Source.** TRUTH_PATH's path only (its card: the mid of the top of book in force at every moment from e to e + W, points net of the fee; the row in force at a moment is the last good row stamped and received by it, TRUTH_PATH rule 5), every state of it, through TRUTH_PATH's own code. No other stream is read here.

**Processing.** Each line is a requirement; its ruling is in brackets. P(u) is the entry's path value at a state u; q(u) the state's mid sum, q0 the entry's, side +1 when the entry's value rises with the mid; fee 0.09.
1. The fires are the rows the caller gives (TRUTH_PATH's fire_rows). [TRUTH_PATH rule 1; the owner's ruling 1]
2. The input of a plan is TRUTH_PATH's path of its entry and window (fade: the fire's side; ride: the mirror; W 60 or 240 minutes): every state of TRUTH_PATH rule 10, the row in force at e then every moment of (e, e + W] at which a new row stands, with its value, read with TRUTH_PATH's own code. When that path is empty, every setting of the entry and window is empty with its reason (NO_FILE not stale, or FEED_HOLE stale) and carries no flag. [the goal, board 6c; TRUTH_PATH rules 4 to 12; OPEN-T1 A]
3. Every comparison is exact, on TRUTH_PATH's integers, never on a written value: P(u) at or above L when side x (q(u) - q0) x 100 is at or above (L + fee) x q0; at or below -L when side x (q(u) - q0) x 100 is at or below (fee - L) x q0; a fall of at least T from the high H when side x (q(H) - q(u)) x 100 is at or above T x q0. [TRUTH_PATH rule 11; TRUTH_NET rule 4]
4. The arm: a trail plan (A, T, S) of a window is ARMED at the first state u in (e, e + W] with P(u) at or above +A. The entry's own value (-0.09) is never an arm: every A is at least 0.4. [the JUDGE's default for the card, 6 Oct 2026: "ARMED at the first moment the path reaches +A"]
5. The stop: the plan is STOPPED at the first state u in (e, e + W] with P(u) at or below -S, when u comes before the arm. A stop and an arm at one moment count as the stop (heat first); on TRUTH_PATH's path that moment never comes: one row stands for a moment (TRUTH_PATH rule 5) and no value is both at or above +A and at or below -S (case E14). After the arm the stop no longer applies (rule 6). [the JUDGE's default: "STOPPED at -S when the path reaches -S before arming"; "heat first"]
6. The trail: once armed at the state a, the plan closes at the first state u after a, u at most e + W, with P(u) at or below H(u) - T, H(u) the highest value of the states from a to u (P(a) included; it is the highest since e, every value before the arm being below +A). The close level H - T is at or above A - T, at least -0.1, above every stop: after the arm the trail closes first, and a state that jumps past both closes it as TRAIL (E11). [the JUDGE's default: "it CLOSES at the first moment the path falls T below its highest point since arming"]
7. Out at W: a plan neither stopped nor closed by e + W closes at e + W at P(e + W), the value of the state in force at e + W (TRUTH_PATH's close). [the JUDGE's default: "OUT at W with the path's value at e + W"; s4: "the rest close where they are at W"]
8. The fill: net is P(u) of the closing state: the level itself when the state is exactly at it, the state's value when it jumped past (never better than the level). For the trail, the JUDGE's default; for the stop, OPEN-T2 A. [the JUDGE's default: "keeping that level (the fill at the level, never better: if the path jumps past it, the path's value there)"]
9. secs: the closing state's moment less e, exact to the microsecond (TRAIL, STOP); W x 60 for OUT and OUT_ARMED. [the goal: "the seconds from the entry to the close"]
10. exit: TRAIL (rule 6 closed it), STOP (rule 5), OUT_ARMED (rule 7 after an arm), OUT (rule 7 with no arm). [OPEN-T3 A]
11. The fixed pairs (take X, stop Y, window W): TRUTH_NET's rules 2 to 6 on the same path: the first state at or above +X against the first at or below -Y, the earlier decides; the take pays +X and the stop costs -Y exactly, even when the state jumped past; neither within W: P(e + W). [the owner's pairs; TRUTH_NET rules 2 to 6 and its OPEN-N1 A, ruled; OPEN-T4 A]
12. Values written: net rounded once to 6 decimals, a half away from zero (TRUTH_PATH rule 11), the fixed pairs' +X and -Y as the owner writes them; secs exact, written without trailing zeros; exit a word. [TRUTH_PATH rule 11; TRUTH_NET rule 6]
13. Time: as_of = known_at = e + W for every setting of the window: the plan is whole only at e + W (an OUT is known then); at(e', fire) is empty NOT_YET (as_of and known_at e', not stale) when e' is before e + W, else the day's row. [brief s6; LAH's ruling: as_of and known_at both at or before the reading time]
14. Flags: the path's flags pass through to every setting of its entry and window (BAD_INPUT, OFF_ROSTER); an empty value carries none. [A1 O8; TRUTH_NET rule 8]
15. Beside every setting, switched off: rules 2 to 14 on TRUTH_PATH's quotes path (V-QUOTES, <setting>.quotes_off). [the JUDGE's ruling of 4 Oct; OPEN-T5 A]
16. A changed file stops the run (REFUSED), and nothing is written. [TRUTH_PATH rule 16; A1 rule 15]
17. A hole late in the window empties the window even when the plan closed before the hole (rule 2, TRUTH_PATH rule 9). [TRUTH_NET's OPEN-N2 A, ruled: OWNER_RULINGS_20261005_RULED_V2.md 4e2f678c75f811eb item 2]
18. The fire id form and the built day: l0b(out, fires) gives the rows the l0b driver writes: each fire's row to the fire's coin, as_of e + W, the flags with 'fid=<fid>' after them, exactly one, an empty row too; a reader keys a row by (name, coin, as_of_us, fid). [the fire id form, board 1g; the owner's ruling 17; TRUTH_NET rule 11]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-T1 The path. A: TRUTH_PATH's states, read with TRUTH_PATH's own code (imported unchanged, checked by sha16), tied back to its built rows by H3: exact, and no change to TRUTH_PATH; the book is read again (time and memory measured in step 3). B: a new TRUTH_PATH edition that hands every state on in its rows, TRUTH_TRAIL taking them as an argument: another producer's change, outside this package.
- OPEN-T2 The stop's fill. A: never better, as the trail's (rule 8): the state's value, -S or lower when the state jumped past. B: -S exactly, as TRUTH_NET counts a stop.
- OPEN-T3 The exit word. A: a third setting per plan, TRAIL, STOP, OUT_ARMED or OUT: on every row. B: the two numbers only (2,168 settings); the exit is then read from net and secs, which cannot tell a TRAIL close at e + W from an OUT, nor a jump past both levels (E11) from a STOP.
- OPEN-T4 The fixed pairs' fill. A: TRUTH_NET's (+X and -Y exactly), so the 8 pairs sit beside its 80 plans as one ladder. B: never better, as the trail plans.
- OPEN-T5 The quotes beside. A: kept, as every truth producer (6,496 rows per fire). B: left out (3,248).

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_TR_v1.py (32f299222bc49051; read again by the reading of TRUTH_TRAIL through oracle_TRUTH_PATH_v2.py's states). The base is TRUTH_NET's: D = 2026-08-21, m = 12:00 unless said, the fire f1 a LONG position of ETH at m, the book one row a second at mid 100 (bid 99.95, ask 100.05) received 2 ms after its stamp, the fee 0.09; so the fade is mid - 100.09 and the ride 99.91 - mid. A level sets the background rows stamped in its span, each standing from 2 ms after its stamp (a level from +600 stands from +600.002); a planted book row is received at its stamp unless said and stands until the next background row arrives (a row at a whole second +600 stands 2 ms, until the background row stamped +600 arrives). Times are seconds after m; secs are seconds after e. A plan is written <entry> <W> a<A> t<T> s<S> with its three settings (net, secs, exit); a fixed pair by its name. Every answer was worked by hand from part 3; the full answers of every case are the rows of registers/EDGES_TRUTH_TRAIL_V1.tsv.

**The input cases (TRUTH_TRAIL is built on TRUTH_PATH's path; N3 is the arm, stop, trail and pair edges below; N6, too little history, and N7, a market input, do not apply: a truth number reads the fire's own future and no market):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty: no book file | card:f1:ETH:0:LONG; file:ETH:BT:D:none | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net EMPTY:NO_FILE, secs EMPTY:NO_FILE, exit EMPTY:NO_FILE; fade 240 a0.4 t0.1 s0.5 (S0811): net EMPTY:NO_FILE; ride 60 a0.4 t0.1 s0.5 (S1621): net EMPTY:NO_FILE; net_fade_0.6_0.6_60 (S3241) EMPTY:NO_FILE; quotes beside: S0001:V-QUOTES=-0.09, S0003:V-QUOTES=OUT; stamps: S0001:stale=false |
| N1b | a hole after the first hour | card:f1:ETH:0:LONG; bookfeed:ETH:gap:5000:5100 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, exit OUT; fade 240 a0.4 t0.1 s0.5 (S0811 to S0813): net EMPTY:FEED_HOLE, exit EMPTY:FEED_HOLE; ride 60 a0.4 t0.1 s0.5 (S1621): net -0.09; ride 240 a0.4 t0.1 s0.5 (S2431): net EMPTY:FEED_HOLE; net_fade_0.6_0.6_240 (S3242) EMPTY:FEED_HOLE; stamps: S0811:stale=true |
| N1c | the window passes the end of the data | m:22:00; card:f1:ETH:0:LONG; file:ETH:BT:D+1:none | fade 60 a0.4 t0.1 s0.5 (S0001): net -0.09; fade 240 a0.4 t0.1 s0.5 (S0811 to S0812): net EMPTY:NO_FILE, secs EMPTY:NO_FILE; stamps: S0811:stale=false |
| N2 | the input flat: every plan out at W, the fee | card:f1:ETH:0:LONG | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, secs 3600, exit OUT; fade 240 a0.4 t0.1 s0.5 (S0811 to S0813): net -0.09, secs 14400, exit OUT; ride 60 a0.4 t0.1 s0.5 (S1621 to S1623): net -0.09, exit OUT; ride 240 a1.5 t0.5 s3 (S3240): exit OUT; net_fade_0.6_0.6_60 (S3241) -0.09; net_ride_0.8_0.8_240 (S3248) -0.09; stamps: S0001:known_at=3600,stale=false; S0811:known_at=14400 |
| N4 | a window crossing 00:00 | m:22:00; card:f1:ETH:0:LONG; level:ETH:10800:10859:101.04:101.14; level:ETH:10860:10919:100.94:101.04 | fade 240 a1 t0.1 s0.5 (S1351 to S1353): net 0.9, secs 10860.002, exit TRAIL; fade 240 a1 t0.2 s0.5 (S1369 to S1371): net -0.09, secs 10920.002, exit TRAIL; fade 240 a1.25 t0.1 s0.5 (S1441 to S1443): net -0.09, exit OUT; fade 60 a1 t0.1 s0.5 (S0541 to S0543): net -0.09, exit OUT |
| N4b | an entry 1 ms after 00:00 without D-1 | m:00:00; card:f1:ETH:0.001:LONG; file:ETH:BT:D-1:none | fade 60 a0.4 t0.1 s0.5 (S0001): net EMPTY:NO_FILE; fade 240 a0.4 t0.1 s0.5 (S0811): net EMPTY:NO_FILE |
| N4c | an entry 1 ms after 00:00 with D-1 | m:00:00; card:f1:ETH:0.001:LONG | fade 60 a0.4 t0.1 s0.5 (S0001): net -0.09; fade 240 a0.4 t0.1 s0.5 (S0811): net -0.09 |
| N5a | the read 1 microsecond before the hour | card:f1:ETH:0:LONG | fade 60 a0.4 t0.1 s0.5 (S0001): net EMPTY:NOT_YET; fade 240 a0.4 t0.1 s0.5 (S0811): net EMPTY:NOT_YET; net_fade_0.6_0.6_60 (S3241) EMPTY:NOT_YET; stamps: S0001:stale=false; read at read+3599.999999 |
| N5b | the read at the hour | card:f1:ETH:0:LONG | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, exit OUT; fade 240 a0.4 t0.1 s0.5 (S0811): net EMPTY:NOT_YET; read at read+3600 |
| N8 | a row received after its stamp stands from its arrival | card:f1:ETH:0:LONG; book:b1:ETH:599:100.54:100.64:601; book:b2:ETH:600:99.54:99.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.5, secs 600, exit STOP; fade 60 a0.5 t0.1 s1 (S0094 to S0096): net -0.09, secs 601.002, exit TRAIL |

**TRUTH_TRAIL's own cases** (the arm, the stop, the trail, the fill, the window ends, the mirror, the quotes, the flags, the fixed pairs, every plan, the fire id form):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | an arm of exactly +A, a fall of exactly T | card:f1:ETH:0:LONG; level:ETH:600:659:100.54:100.64; level:ETH:660:719:100.44:100.54 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net 0.4, secs 660.002, exit TRAIL; fade 60 a0.5 t0.2 s0.5 (S0109 to S0111): net -0.09, secs 720.002, exit TRAIL; fade 60 a0.6 t0.1 s0.5 (S0181 to S0183): net -0.09, secs 3600, exit OUT; fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net 0.4, exit TRAIL |
| E2 | just under +A | card:f1:ETH:0:LONG; level:ETH:600:659:100.539999:100.639999 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.09, exit OUT; fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, secs 660.002, exit TRAIL |
| E3 | a fall just under T | card:f1:ETH:0:LONG; level:ETH:600:659:100.54:100.64; level:ETH:660:719:100.440001:100.540001 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.09, secs 720.002, exit TRAIL |
| E4 | a stop of exactly -S | card:f1:ETH:0:LONG; level:ETH:600:659:99.54:99.64 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.5, secs 600.002, exit STOP; fade 60 a0.4 t0.5 s0.5 (S0073 to S0075): net -0.5, exit STOP; fade 60 a0.4 t0.1 s1 (S0004 to S0006): net -0.09, exit OUT |
| E5 | just above -S | card:f1:ETH:0:LONG; level:ETH:600:659:99.540001:99.640001 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, secs 3600, exit OUT |
| E6 | an armed plan that closes below its arm | card:f1:ETH:0:LONG; level:ETH:600:659:100.44:100.54; level:ETH:660:719:99.94:100.04 | fade 60 a0.4 t0.5 s0.5 (S0073 to S0075): net -0.1, secs 660.002, exit TRAIL; fade 60 a0.4 t0.4 s0.5 (S0055 to S0057): net -0.1, exit TRAIL; fade 60 a0.5 t0.5 s0.5 (S0163 to S0165): net -0.09, exit OUT |
| E7 | the trail follows a new high | card:f1:ETH:0:LONG; level:ETH:600:659:100.54:100.64; level:ETH:660:719:100.94:101.04; level:ETH:720:779:100.79:100.89; level:ETH:780:839:100.74:100.84 | fade 60 a0.5 t0.2 s0.5 (S0109 to S0111): net 0.7, secs 780.002, exit TRAIL; fade 60 a0.5 t0.1 s0.5 (S0091 to S0092): net 0.75, secs 720.002; fade 60 a0.9 t0.1 s0.5 (S0451 to S0453): net 0.75, secs 720.002, exit TRAIL; fade 60 a1 t0.1 s0.5 (S0541 to S0543): net -0.09, exit OUT |
| E8 | a dip between minute marks that is not a new low | card:f1:ETH:0:LONG; level:ETH:600:3700:101.04:101.14; book:b1:ETH:630.5:100.79:100.89 | fade 60 a1 t0.2 s0.5 (S0559 to S0561): net 0.75, secs 630.5, exit TRAIL; fade 60 a1 t0.3 s0.5 (S0577 to S0579): net 1, secs 3600, exit OUT_ARMED; fade 240 a1 t0.3 s0.5 (S1387 to S1389): net -0.09, secs 3701.002, exit TRAIL |
| E9 | a jump past the trail level | card:f1:ETH:0:LONG; level:ETH:600:659:101.04:101.14; level:ETH:660:719:100.54:100.64 | fade 60 a1 t0.1 s0.5 (S0541 to S0543): net 0.5, secs 660.002, exit TRAIL; fade 60 a1 t0.5 s0.5 (S0613 to S0615): net 0.5, exit TRAIL |
| E10 | a jump past the stop | card:f1:ETH:0:LONG; level:ETH:600:659:97.95:98.05 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -2.09, secs 600.002, exit STOP; fade 60 a0.4 t0.1 s2 (S0010 to S0012): net -2.09, exit STOP; fade 60 a0.4 t0.1 s2.5 (S0013 to S0015): net -0.09, exit OUT; net_fade_0.6_0.6_60 (S3241) -0.6; ride 60 a1.5 t0.1 s0.5 (S2341 to S2343): net -0.09, exit TRAIL; net_ride_0.6_0.6_60 (S3245) 0.6 |
| E11 | one state past both the trail level and the stop | card:f1:ETH:0:LONG; level:ETH:600:659:100.44:100.54; level:ETH:660:719:99.44:99.54 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.6, secs 660.002, exit TRAIL; fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.6, secs 660.002, exit STOP |
| E12 | a stop and an arm in one second, the stop first | card:f1:ETH:0:LONG; book:b1:ETH:600.2:99.54:99.64; book:b2:ETH:600.7:100.54:100.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.5, secs 600.2, exit STOP; fade 60 a0.5 t0.1 s1 (S0094 to S0096): net -0.09, secs 601.002, exit TRAIL |
| E13 | the arm first in one second | card:f1:ETH:0:LONG; book:b1:ETH:600.2:100.54:100.64; book:b2:ETH:600.7:99.54:99.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.5, secs 600.7, exit TRAIL |
| E14 | a stop row and an arm row at one moment | card:f1:ETH:0:LONG; book:b1:ETH:600:99.54:99.64; book:b2:ETH:600:100.54:100.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.09, secs 600.002, exit TRAIL |
| E15 | an arm at exactly 60 minutes | card:f1:ETH:0:LONG; book:b1:ETH:3600:100.54:100.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net 0.5, secs 3600, exit OUT_ARMED; fade 240 a0.5 t0.1 s0.5 (S0901 to S0903): net -0.09, secs 3600.002, exit TRAIL |
| E16 | an arm 1 microsecond after 60 minutes | card:f1:ETH:0:LONG; book:b1:ETH:3600.000001:100.54:100.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.09, secs 3600, exit OUT; fade 240 a0.5 t0.1 s0.5 (S0901 to S0903): net -0.09, secs 3600.002, exit TRAIL |
| E17 | a trail close at exactly 240 minutes | card:f1:ETH:0:LONG; level:ETH:600:14500:101.04:101.14; book:b1:ETH:14400:100.54:100.64 | fade 240 a1 t0.1 s0.5 (S1351 to S1353): net 0.5, secs 14400, exit TRAIL; fade 240 a1 t0.5 s0.5 (S1423 to S1425): net 0.5, exit TRAIL; fade 60 a1 t0.1 s0.5 (S0541 to S0543): net 1, secs 3600, exit OUT_ARMED |
| E18 | a trail close 1 microsecond after 240 minutes | card:f1:ETH:0:LONG; level:ETH:600:14500:101.04:101.14; book:b1:ETH:14400.000001:100.54:100.64 | fade 240 a1 t0.1 s0.5 (S1351 to S1353): net 1, secs 14400, exit OUT_ARMED |
| E19 | a stop at exactly 240 minutes | card:f1:ETH:0:LONG; book:b1:ETH:14400:99.54:99.64 | fade 240 a0.4 t0.1 s0.5 (S0811 to S0813): net -0.5, secs 14400, exit STOP; fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, exit OUT |
| E20 | 60 against 240 minutes | card:f1:ETH:0:LONG; level:ETH:5000:5059:101.04:101.14; level:ETH:5060:5119:100.84:100.94 | fade 240 a1 t0.2 s0.5 (S1369 to S1371): net 0.8, secs 5060.002, exit TRAIL; fade 60 a1 t0.2 s0.5 (S0559 to S0561): net -0.09, exit OUT |
| E21 | the ride is the mirror | card:f1:ETH:0:LONG; level:ETH:600:659:99.36:99.46; level:ETH:660:719:99.46:99.56 | ride 60 a0.5 t0.1 s0.5 (S1711 to S1713): net 0.4, secs 660.002, exit TRAIL; fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.68, exit STOP |
| E22 | a SHORT fire | card:f1:ETH:0:SHORT; level:ETH:600:659:99.36:99.46; level:ETH:660:719:99.46:99.56 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net 0.4, secs 660.002, exit TRAIL; ride 60 a0.5 t0.1 s0.5 (S1711 to S1713): net -0.68, exit STOP |
| E23 | the quotes beside | card:f1:ETH:0:LONG; quote:q1:ETH:600:100.54:100.64; quote:q2:ETH:600.001:100.44:100.54 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net -0.09, secs 3600, exit OUT; quotes beside: S0091:V-QUOTES=0.4, S0092:V-QUOTES=600.001, S0093:V-QUOTES=TRAIL |
| E24 | a bad row flag passes through | card:f1:ETH:0:LONG; badbook:b1:ETH:600:noask | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09 flagged BAD_INPUT:ETH, exit OUT flagged BAD_INPUT:ETH; fade 240 a0.4 t0.1 s0.5 (S0811): net -0.09 flagged BAD_INPUT:ETH; net_fade_0.6_0.6_60 (S3241) -0.09 flagged BAD_INPUT:ETH |
| E25 | the off-roster flag passes through | roster:BTC; card:f1:ETH:0:LONG | fade 240 a0.4 t0.1 s0.5 (S0811): net -0.09 flagged OFF_ROSTER:ETH; ride 240 a0.4 t0.1 s0.5 (S2431): net -0.09 flagged OFF_ROSTER:ETH |
| E26 | the fixed pairs: the take first, the stop first, neither | card:f1:ETH:0:LONG; level:ETH:600:659:100.64:100.74; level:ETH:1200:1259:99.44:99.54 | net_fade_0.6_0.6_60 (S3241) 0.6; net_fade_0.8_0.8_60 (S3243) -0.09; net_ride_0.6_0.6_60 (S3245) -0.6; net_ride_0.8_0.8_60 (S3247) -0.09 |
| E27 | a take of exactly +0.8, and its mirror | card:f1:ETH:0:LONG; level:ETH:600:659:100.84:100.94 | net_fade_0.8_0.8_60 (S3243) 0.8; net_fade_0.6_0.6_60 (S3241) 0.6; net_ride_0.8_0.8_60 (S3247) -0.8; net_ride_0.6_0.6_60 (S3245) -0.6 |
| E28 | just under +0.8 | card:f1:ETH:0:LONG; level:ETH:600:659:100.839999:100.939999 | net_fade_0.8_0.8_60 (S3243) -0.09; net_fade_0.6_0.6_60 (S3241) 0.6 |
| E29 | a fall before the arm closes nothing | card:f1:ETH:0:LONG; level:ETH:600:659:100.39:100.49; level:ETH:660:719:100.14:100.24 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net -0.09, secs 3600, exit OUT |
| E30 | arms at different heights share the high | card:f1:ETH:0:LONG; level:ETH:600:659:100.44:100.54; level:ETH:660:719:100.64:100.74; level:ETH:720:779:101.04:101.14; level:ETH:780:839:100.89:100.99 | fade 60 a0.4 t0.1 s0.5 (S0001 to S0003): net 0.85, secs 780.002, exit TRAIL; fade 60 a1 t0.1 s0.5 (S0541 to S0543): net 0.85, secs 780.002, exit TRAIL; fade 60 a0.6 t0.2 s0.5 (S0199 to S0201): net -0.09, secs 840.002, exit TRAIL; fade 60 a1.25 t0.1 s0.5 (S0631 to S0633): net -0.09, exit OUT |
| E31 | an entry at a non-whole second, armed at exactly e + 60 minutes | card:f1:ETH:0.5:LONG; book:b1:ETH:3600.5:100.54:100.64 | fade 60 a0.5 t0.1 s0.5 (S0091 to S0093): net 0.5, secs 3600, exit OUT_ARMED; fade 240 a0.5 t0.1 s0.5 (S0901 to S0903): net -0.09, secs 3600.502, exit TRAIL |
| E32 | a changed book file | card:f1:ETH:0:LONG; file:ETH:BT:D:changed | fade 60 a0.4 t0.1 s0.5 (S0001): net REFUSED; fade 240 a0.4 t0.1 s0.5 (S0811): net REFUSED; net_fade_0.6_0.6_60 (S3241) REFUSED |
| E33 | every plan: the fade armed at +1.5 for every arm, then down 0.1 a minute; the ride stopped at -1.68 | card:f1:ETH:0:LONG; level:ETH:600:659:101.54:101.64; level:ETH:660:719:101.44:101.54; level:ETH:720:779:101.34:101.44; level:ETH:780:839:101.24:101.34; level:ETH:840:899:101.14:101.24; level:ETH:900:959:101.04:101.14; level:ETH:960:14500:100.94:101.04 | every fade plan (both windows, every arm and stop): net 1.5 - T (1.4, 1.3, 1.2, 1.1, 1), secs 660.002, 720.002, 780.002, 840.002, 900.002 for T 0.1 to 0.5, TRAIL; every ride plan with a stop of 0.5, 1 or 1.5: -1.68, 600.002, STOP; with 2, 2.5 or 3: -1.08, 3600 (W 60) or 14400 (W 240), OUT; the pairs: net_fade_0.6_0.6 0.6, net_fade_0.8_0.8 0.8, net_ride_0.6_0.6 -0.6, net_ride_0.8_0.8 -0.8 (both windows) |
| E34 | two fires of one coin at the same second and microsecond, CUSUM_W30 and CUSUM_W40 (the fire id form) | list:engine; fire:f1:ETH:0.94:down:EXH:w30:E; fire:f2:ETH:0.94:down:EXH:w40:E; book:b1:ETH:600:100.54:100.64 | fade 60 a0.4 t0.1 s0.5 (S0001): net rows=2; ride 60 a0.4 t0.1 s0.5 (S1621): net rows=2 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_TR_v1.py), run through prod_TRUTH_TRAIL_v1's day() (or at() for read+) by its prover code/prove_TRUTH_TRAIL_v1.py, in a test root under ${DATA_DRIVE}/judge_scratch/work_TRT; E34 by the fire id form's checks (P1 one fid per row, P2 the two fires' rows equal but the fid, P3 the flags with fid=<fid> last, P4 keys unique) | every setting the case names gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading code/oracle_TRUTH_TRAIL_v1.py (written from this card only, on oracle_TRUTH_PATH_v2.py's states, never from the producer), before building: python3 edges_check_v14.py --producer TRUTH_TRAIL --tag TRUTH_TRAIL --card ../registers/CARD_TRUTH_TRAIL_V1.md --selftest | "SELFTEST: ALL EXPECTATIONS HOLD" and "EDGES TRUTH_TRAIL: ... PASS" |
| Breaks | one rule changed in memory in every worker (a Pool initializer), the cases it touches run again: the arm strictly above +A (rule 4); the high taken from e and reset at the arm (rule 6); the trail fill at the level, not the state (rule 8); the stop kept after the arm (rules 5 and 6); the window's last moment left out (rule 7) | every break fails (caught), its failures counted |
| T3 Real days | 20260917, 20260720 and 20260721 (the finals 20260720_r2 and 20260721_r4 read through volat_l0b/<D>): every ruled fire, fade and ride, all 3,248 settings and the quotes beside, against an independent recompute in work_TRT (the readers' rows through oracle_TRUTH_PATH_v2.reading_rows, then every plan scanned apart, named here with its sha16 when run) | every value equal; every difference explained to the row before anything else |
| T4 Stamps, empties, health | every value of T3 through stamp_rows; H1 to H4 of part 2 on the three test days, against the days' TRUTH_PATH rows | the 8 stamps filled; empty never 0; as_of = known_at = e + W; 0 refused; H1 to H4 hold |
| T5 Same bytes | day() twice on 20260917 | the same hash, written here |
| T6 Levels | from T3 | the scale written into part 1: per day, entry and window, the exits per kind and the spread of net and secs; no judgment |

The producer passes only when all hold: T2 (both lines), T1 PASS on every case, every break caught, T3 0 differences against the recompute (17 Sep at least), T4 every row stamped with 0 faults, T5 the same hash. Then and only then its days are built, on the JUDGE's go.

### TRT, 6 Oct 2026: the tests of edition 1 (prod_TRUTH_TRAIL_v1.py ee992a7e1dee0cc8)

| test | how | result |
|---|---|---|
| T2 | job 8301: edges_check_v14 (e19171305bb52189) --producer TRUTH_TRAIL --tag TRUTH_TRAIL --card ../registers/CARD_TRUTH_TRAIL_V1.md --selftest; oracle_TRUTH_TRAIL_v1.py 64d1251322d837a4 | SELFTEST: ALL EXPECTATIONS HOLD; EDGES TRUTH_TRAIL: 44 cases, 3248 settings: PASS (21 s, peak 6,200 MB) |
| T1 | job 8308: prove_TRUTH_TRAIL_v1.py (81cf38864467ca4b) --root work_TRT/t1_r1 --workers 2 | 44 cases planted (22.4 s) and run through prod_TRUTH_TRAIL_v1 (ee992a7e1dee0cc8): PASS (30.3 s) |
| breaks | job 8308: --breaks, each break in this process (no pool) | TB1 9, TB2 20, TB3 3, TB4 2, TB5 8, TB6 1, TB7 2, TB8 6 failures: EVERY BREAK CAUGHT |
| T3 20260917 | job 8309: --t3 --day 20260917 --t5 --write: the 213 ruled fires against oracle_TRUTH_TRAIL_v1.plans_rows on oracle_TRUTH_PATH_v2.reading_rows | 1,383,648 values compared, 0 differences |
| T3 20260720 | job 8310 (final 20260720_r2 read through volat_l0b/20260720) | 115 fires, 747,040 values compared, 0 differences |
| T3 20260721 | job 8311 (final 20260721_r4) | 100 fires, 649,600 values compared, 0 differences |
| T4 | the same jobs: every value through stamp_rows | 17 Sep 1,286,208 values and 97,440 empties, 20 Jul 747,040 and 0, 21 Jul 636,608 and 12,992: 0 faults |
| H1 to H4 | the same jobs, H3 against volat_l0b/<D>/TRUTH_PATH.tsv.gz | PASS on the three days; 0 records within 0.0000005 of a level |
| T5 | job 8309: day() twice on 20260917 | e12158f815121c87 and e12158f815121c87, manifests equal: PASS; digests 20 Jul bf9922cd4763fa79, 21 Jul ca3052f51500db69 |
| written (test roots) | l0b_write_v2 into work_TRT/test_<D>_r1 | 17 Sep 40fb7bc04c701a53 (text 1b7b407397b2c94c, 1,383,648 rows, 31 coins); 20 Jul 72a8c16d3a9dba5e (text 911304ee11bcf8c6, 747,040 rows, 21 coins); 21 Jul 81f43bcb3cb71038 (text b4a77ec88ed4569d, 649,600 rows, 23 coins) |
| cost | the runner's peaks (board/PEAKS_20261006.tsv) | 8309: 12,700 MB, 210 s; 8310: 12,033 MB, 67 s; 8311: 7,793 MB, 60 s; 2 cores each |

T6 (the scale, book, the 270 trail plans per entry and window, all fires; counts of exits; NO_FILE = coins with no book_ticker file, ruling 13):
- 20260917 fade 60: OUT 19,600, OUT_ARMED 3,051, STOP 11,875, TRAIL 14,884 (and NO_FILE 8,100 in every entry and window: 30 fires); fade 240: OUT 7,345, OUT_ARMED 88, STOP 15,945, TRAIL 26,032; ride 60: OUT 19,675, OUT_ARMED 799, STOP 10,760, TRAIL 18,176; ride 240: OUT 7,295, OUT_ARMED 198, STOP 16,065, TRAIL 25,852.
- 20260720 fade 60: OUT 17,030, OUT_ARMED 812, STOP 3,425, TRAIL 9,783; fade 240: OUT 6,650, OUT_ARMED 387, STOP 6,540, TRAIL 17,473; ride 60: OUT 19,225, OUT_ARMED 794, STOP 5,785, TRAIL 5,246; ride 240: OUT 9,925, OUT_ARMED 120, STOP 10,475, TRAIL 10,530.
- 20260721 fade 60: OUT 14,860, OUT_ARMED 1,618, STOP 3,385, TRAIL 6,057 (and NO_FILE 1,080 in every entry and window: 4 fires); fade 240: OUT 7,360, OUT_ARMED 535, STOP 5,230, TRAIL 12,795; ride 60: OUT 16,350, OUT_ARMED 456, STOP 4,475, TRAIL 4,639; ride 240: OUT 10,090, OUT_ARMED 99, STOP 8,270, TRAIL 7,461.
These are counts of plans, not of fires, and judge nothing: the test bed reads them per plan and per situation.
