# CARD DAY_BUILD V32: one final version per day (DB2 for the JUDGE, board 15c and 15p, 6 Oct 2026). PAPER F258.

The builder: code/day_build_v32.py f531637918e240c6 = code/day_build_v31.py 580dacc1453f6ace with one change, (12), ruled by the JUDGE (R1 to R5 in the DB2 15c prompt; his YES of 05:48:43Z in hb/JUDGE.txt). The owner's ruling: OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 item 3 ("we always used the final version of each day and it should be mechanical, no tool or agent should use the previous one").

## 1. Purpose

- volat_l0b/<D> is always the final version of day D. Mechanically, at every seal.
- Older versions, tests and bad builds leave volat_l0b for volat_l0b_old. Nothing is deleted. The owner deletes from the list.
- Why: today the plain folder <D> is the FIRST seal. The UI and every reader that opens <D> read an old version on every day 6 to 21 Jul (registers/L0B_READERS_AUDIT_V1.md section 3).

## 2. Inputs and outputs

- Reads: the names in volat_l0b, each folder's SEAL_<D>.tsv, the log registers/FINAL_DAYS_LOG.tsv, and (for the check of a folder it has just moved) that folder in volat_l0b_old.
- Writes: renames inside the same drive (volat_l0b to volat_l0b_old, with each folder's _r2roots entry); the pointer volat_l0b/<D> (a relative symlink); rows appended to the log; check roots in work_DB2/final_checkroots (one link each).
- Never: a file inside a sealed folder; a rewrite of the log; a delete.

## 3. The rules

1. A version of D is '<D>' (version 1) or '<D>_r<n>' (n at least 2). The final is the highest version that holds SEAL_<D>.tsv. Any other name of D is not a version: a test (_r3t28, _v27t4), a bad build (_r3.bad_*), an unsealed folder. (R1)
2. After 'final', volat_l0b holds per day only: the real folder <D> when version 1 is final; else the real folder <D>_r<n> and the pointer <D> -> <D>_r<n>. (R2)
3. Every other folder of D moves to ${DATA_DRIVE}/volat_l0b_old/: a sealed <D> as <D>_r1, an unsealed <D> as <D>.unsealed, the others under their own names; each _r2roots entry moves with its folder. (R2)
4. A sealed folder moves with its TOP folder's write bit set for the one rename and removed at once; then l0b_seal_v1.py check in its new place must say SEAL OK and read-only. The drive refuses the rename otherwise (job 7113). (the JUDGE 05:48:43Z)
5. Before any move: the final's own seal check, and every target name checked free. A failed check or a name already taken stops everything: no later day is touched (rc 11, 12), with 'FOR JUDGE' printed and a STOP row in the log.
6. Only the pointer is ever replaced (os.replace of a symlink). A file or a real folder where the pointer goes: refused (rc 13). (R3)
7. A member, a copy of reused parts or a close into a folder that holds SEAL_<D>.tsv: refused (rc 9). The drive also refuses (dr-xr-xr-x). (R3)
8. A day with no sealed version is left as it is, said in the print and once in the log (LEFT_NO_SEAL). Today: 20260917 and 20260722. (the JUDGE 05:48:43Z)
9. One log row per change, appended with O_APPEND, never rewritten: utc, day, final, its seal sha16, change (MOVED, ROOT_MOVED, POINTER_SET, POINTER_REPLACED, LEFT_NO_SEAL, STOP), what, from, to, mode before, mode after, seal check, job, builder sha16. (R4)
10. The same step runs right after every seal of r2day and pool. If it fails, the job ends with its rc and a 'FOR JUDGE' heartbeat line; the sealed version stays as it is. (R4)
11. At filing, r2day and pool (not --test) refuse a --tag that is not r<n> (n at least 2), or not above every version of D in volat_l0b and in the log. Tests stay in work_DB2 (--test). (R1)
12. No tool reads volat_l0b_old; the builder only seal-checks a folder it has just moved there. (R5)
13. For tests only: DB2_L0B, DB2_L0B_OLD, DB2_FINAL_LOG name another root and log. Unset: the real ones.

Command (a real run only inside a runner job): python3 day_build_v32.py final <D,D,...> [--print] [--job <id>]

## 4. Edge cases (each one planted and run; section 5 gives the result)

| id | the case | expected |
|---|---|---|
| E1 | 19 Jul as it is: first seal, r2, r3, a bad build, tests r3t31, v27t4, v27t5 | final r3; 6 folders and 5 roots leave; pointer 20260719 -> 20260719_r3 |
| E2 | 21 Jul as it is: first seal, r2, r3, r4 | final r4; 3 leave; pointer -> r4 |
| E3 | version 1 is final, a test beside it (6 Jul first seal and r3t28) | the test leaves; no pointer; 20260706 stays real |
| E4 | an unsealed r5 above a sealed r2 (7 Jul) | final r2; r5 leaves as not a version; pointer -> r2 |
| E5 | an old pointer 20260710 -> r2, and a newer sealed r3 | the pointer is replaced first, then r2 leaves |
| E6 | a day with no seal (20260722) | left as it is; one LEFT_NO_SEAL row, not repeated |
| E7 | the same command twice | no change: log and listing the same bytes |
| E8 | a moved folder fails its seal check (an extra file planted in 8 Jul's first seal) | rc 11, STOP row, the next day (9 Jul) untouched |
| E9 | a target name already in volat_l0b_old (9 Jul r2) | rc 12 before any move |
| E10 | a regular file named 20260711 | rc 13, nothing moved |
| E11 | a member, a copy of reused parts, and a plain write into a sealed final | rc 9, rc 9, Permission denied |
| E12 | tags r3t99, v27t9 (tests), r3, r2 (not above the final), r4 | refused, refused, refused, refused, allowed |
| E13 | readers through the pointer: the seal check, FIFTHS rule 3, the builder's newest_folder and part_path, the UI's 8-digit rule | each reaches the final; the UI's MANIFEST has the final's sha16 |
| E14 | a real version build by v32 (Z2) in a planted root | Z2 the same bytes as v31's; after its seal the step runs: the older final and the first seal leave, the pointer moves |
| E15 | a pool build by v32 (Z2) in the planted root | after its seal the step runs the same way |

## 5. Results (jobs; logs in work_DB2/final15c)

| test | job | result |
|---|---|---|
| E1 to E13 with the draft | 7180 (v32b 85ae1ca9ec9a22d2) | every case as expected; rc 0 in 11 s |
| E1 to E13 with the installed code | 7187 (v32c = code/day_build_v32.py f531637918e240c6) | every case as expected; rc 0 in 12 s; the log after the run 28 rows, at the end 33: MOVED 14, ROOT_MOVED 10, POINTER_SET 4, POINTER_REPLACED 1, LEFT_NO_SEAL 1, STOP 3; every sealed folder 0o555 before and after, SEAL OK in its new place |
| E7 twice | 7187 | log 25cecc9b2b98613f before and after; listing 4649fdbfdc0d2438 before and after |
| E14 byte for byte | 7179 (v31, test), 7189 (v32, test), 7191 (v32, planted version) | Z2.tsv.gz e50d9d0a6d397b29 in all three and in the real 20260719_r3 (text f27e10cfb4bb9385, t5 e2582e61ec7676e2, 14,400 rows); 7179 and 7189 PASS SAME by content |
| E14 the step after the seal | 7191 | rc 0 in 57 s; 20260719_r3 and the first seal left (0o555 both), pointer 20260719 -> 20260719_r4, 4 log rows |
| E15 the pool's step after the seal | 7192 (planted root t7188) | filed 06:12Z; the dispatcher holds it: it counts any pool job at 7022's measured 35,688 MB (board.json 'needs 35688 plus 6000 spare'); the pool calls the same final_days() as r2day (closeday, lines 'edition 32 (12)'); its result is added when it runs |
| E13 readers | 7187 | l0b_seal_v1 check 20260719 through the pointer: SEAL OK, 168 files; FIFTHS rule 3: 20260719_r3, 20260721_r4, 20260706, 20260707_r2, 20260710_r3; the UI's 8-digit rule: MANIFEST sha16 equal to the real final's on 6, 7, 8, 10, 19 and 21 Jul |
| --print on the real days | 06:13Z (FINAL_PLAN_print_0613.txt) | 51 folders to move, 16 pointers (6 to 21 Jul), 20260722 and 20260917 left as they are; the finals and their seals as the JUDGE's inventory |

T5 (twice the same) is E7. T4 (every change logged) is E1 to E10: every move, root, pointer and stop has its row.

## 6. The plan for the real days (before any move; nothing moves before 'FOR DB2: go one day')

| day | the final (SEAL) | leave volat_l0b |
|---|---|---|
| 6 Jul | 20260706_r3 (5c1fe30b478ad394) | 20260706 (as 20260706_r1), _r2, _r3.bad_*, _r3t28, _r3t29 |
| 7 to 18 Jul | <D>_r3 | <D> (as <D>_r1), <D>_r2, <D>_r3.bad_* |
| 19 Jul | 20260719_r3 (52e43006d3ad5b27) | 20260719 (as _r1), _r2, _r3.bad_*, _r3t31, _v27t4, _v27t5 |
| 20 Jul | 20260720_r2 (919f5c6cf402dc58) | 20260720 (as 20260720_r1) |
| 21 Jul | 20260721_r4 (125399e6c2275c5c) | 20260721 (as _r1), _r2, _r3 |
| 22 Jul, 17 Sep | none sealed | nothing (left as they are) |

51 folders, 36,239,756 KB (37.11 GB by du in job 7112), each with its references and a recommendation in registers/OLD_VERSIONS_DELETE_LIST_V1.tsv.

## 7. Open points for the JUDGE and the owner

- After the move the WORDS link work_DB2/wrd_l0b_20260721/20260721 -> 20260721_r3 dangles (its 10 parts are in r4 byte for byte). Recommended: register V22 with WRD_L0B=${DATA_DRIVE}/volat_l0b (each <d> is then the final).
- A pool job is counted by the dispatcher at the 14-day pool's 35,688 MB whatever its size (E15): a one-day pool waits for 41.7 GB free.
- The delete list: recommended DELETE for all 51 (no live reader after the move). The owner decides; no agent deletes.
