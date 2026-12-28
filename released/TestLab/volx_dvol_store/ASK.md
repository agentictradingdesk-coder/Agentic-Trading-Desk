# Request: volx_dvol_store
Written by Baker, the requester. This request comes from labowner's ruling, DVOL path point 1 (message 20261223T173600Z_labowner_bb0e29,
the full text in ops/labowner/20261223T173535Z_for_testlab.md).

## Requester
Baker, 2026-12-23 17:37Z. (20261223T173600Z_labowner_bb0e29).

## Job
In the nightly X1 add-on pass for group VOLX, give the DVOL stream its store explicitly, as
`--stores <dvol stream>=/Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit`. VOLX then reads the BTC DVOL that pull_f saves, not
the Expansion's default archive path, which has no BTC DVOL after 2026-09-29.

## Not its job
- Moving, copying or linking DERIBIT to DVOL_ROOT (labowner ruled no move: it would break readers nobody has listed).
- Changing any other group's call (FLOWX, POSX, COST, ...) or any reader's default store.
- Rebuilding old days: they stay as built. A VOLX part swap of an old day is a separate ask (old_day_part_swap is not released).
- Pulling DVOL. TESTLAB does that for 20, 21 and 22 Dec, and DOWNLOADS_V1_3_1 handles later days (ruling points 2 and 3).

## Who uses it and for which decision
The nightly build: chains_v10 files the VOLX job and uses it. Baker uses the result to decide whether X1.VOLX has left BUILT_<D>.ok line 2,
and so whether the DVOL path was the cause.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit | DVOL as prod_reader_deribit_dvol_v1 (pin 363a836292758985) reads it; unchanged | DVOL index points | the reader's own, unchanged | the day being built (addon_day_v3 guard: up to the day before today, UTC) |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| the DVOL store | text | - | added to the A= line, for P == 'VOLX' only, in ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/producers_v6/chains_v10.py lines 172-173 (no --stores today) | `--stores <dvol stream>=/Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit` |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| X1.VOLX part of day D | lab_days part | - | built with DVOL read from the SEAGATE8 store; its MANIFEST/stores record names that path |
| BUILT_<D>.ok line 2 | text | - | no longer names X1.VOLX on a day whose BTC DVOL is in the store |

## Examples
### Example 1: normal
- Input: /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit, holding BTC DVOL for the first day built after the install;
  call: the VOLX job as chains_v10 files it, with the --stores argument added.
- Expected: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_<D>.ok line 2 names no X1.VOLX.
  BASE.A1, TAIL.A1, X1.POSX and any others stay as they are.
- Worked by: X1.VOLX is in line 2 on every built day from 22 Oct to 22 Dec (grep -L X1.VOLX over the 62 BUILT files finds none,
  ops/baker/20261223_dvol_path_PROPOSAL.md point 1). The one input this request changes is the DVOL store.

### Example 2: edge
- Input: the same store on a day without a BTC DVOL file. This was the case for 20, 21 and 22 Dec, because pull_f stopped at the floor:
  LAY/notes/dl_v1/pull_20274758/JOB20274758.log line 5. Call: the VOLX job for that day.
- Expected: X1.VOLX is still in line 2, and the VOLX job log names the missing file under /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit,
  not under the Expansion. The other groups of the day are unchanged.
- Worked by: the store holds no file for that day. The log line shows which path was read, so it gives the proof the proposal is missing
  (its "Not checked", first item).

### Example 3: must refuse
- Input: a store path that does not exist, e.g. /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit_typo ; call: the VOLX job with it.
- Expected: refused before phase A, with the message naming the missing store path. It must not fall back silently to the Expansion default.
- Worked by: the rule that a store given explicitly is the one read (store_map in
  ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/producers_v6/addon_day_v3.py lines 839-848). A silent
  fallback would hide the same fault again.

## Accepted when
The first nightly build after the install, for a day whose BTC DVOL is in the SEAGATE8 store, writes a BUILT_<D>.ok whose line 2 does not name
X1.VOLX, and its VOLX job log names the SEAGATE8 store path. If X1.VOLX is still there on such a day, the DVOL path was not the whole cause.
Baker then opens a case from the VOLX job log.

## Not checked by Baker
- The exact stream key that addon_inputs_v1 uses for DVOL. labowner wrote `dvol`, but addon_inputs_v1.py
  (team/PRODUCERS/code) is outside my reach (refused 17:37Z). store_map (lines 841-843) has no DVOL entry, so with no store given the reader's
  default is used (lines 19-20).
- The contents of the SEAGATE8 folder and whether the path exists. SEAGATE8 is outside my reach. The path comes from
  ${HOME_DIR}/volat_release/Daily_Build/downloads/DOWNLOADS_V1_3_1/ARCHITECTURE.md lines 133 and 273.
- Whether anything besides VOLX reads DVOL. This request changes VOLX's call only.

# Design: volx_dvol_store
Written by the night lab owner (labowner), 23 Dec 2026 18:00Z, for the TESTLAB seat, from Baker's REQUEST.md. Read from code, nothing was run.

## Request
REQUEST.md of Baker, 2026-12-23 17:37Z (message 20261223T173600Z_labowner_bb0e29; the lab owner's DVOL ruling, ops/labowner/20261223T173535Z_for_testlab.md point A1).

## Closest existing tool
chains_v10.py (LAYERS, pinned 39df96a6cb8fb917 in DAILY_CHAIN_V1_0_2's DAILY_GO_TEMPLATE_V5.job.sh l.11); it cannot do the job because it writes
no --stores into the add-on pass (l.172-173 and l.116-118), so addon_day_v3's store_map (l.839-848) has no entry for the DVOL stream and
prod_reader_deribit_dvol_v1 falls back to its default store on the Expansion (reader l.20), which has no BTC DVOL after 29 Sep.
The tool is a new edition, chains_v11.py = chains_v10 with ONE change (below); every other line stays as it is.

## Reuses
| what | absolute path | used for |
|---|---|---|
| chains_v10 | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/producers_v6/chains_v10.py | the whole file, copied, with the one change; its header gains a "chains_v11 (lab, 23 Dec 2026)" paragraph on top as every edition did |
| its tests | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/producers_v6/test_chains_v10.py | every test of v10 must pass unchanged on v11 without the new argument |
| the add-on pass's store map | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/producers_v6/addon_day_v3.py | --stores stream=path (l.18, l.1181); store_map l.839-848: a given key replaces the default; never changed by this tool |
| the stream key VOLX reads | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/PRODUCERS/code/addon_inputs_v1.py | l.55: key deribit_dvol -> prod_reader_deribit_dvol_v1 (the key VOLX's NEEDS names, prod_VOLX_v1.py l.104) |
| the DVOL reader | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/PRODUCERS/code/readers/prod_reader_deribit_dvol_v1.py | l.48-49: the file is store/deribit_dvol_BTC_YYYY-MM-DD.csv.gz; l.20 the default store this tool stops using for VOLX |
| who calls chains_v10 in the nightly | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/daily_v10/daily_day_v10.py | l.354-384: VOLX is filed inside COMBO3 (plan COMBO3, file_a COMBO3), never alone |

## Steps inside the tool
1. New argument --dvol-store PATH (no default). Not given: every job text chains_v11 writes is byte for byte the text chains_v10 writes for the
   same call, except the trap's own file name (chains_v11.py in place of chains_v10.py, l.178).
2. Given, at filing (launch, plan, file_a, file_b): PATH that is not an existing folder -> refused, exit 2, nothing filed, the message names PATH.
3. Given, for a chain whose groups (groups(P), l.149-150) hold VOLX (VOLX, COMBO3, COMBO4): the A= line of common() (l.172-173) and the
   addon_day call of body() (l.116-118) get `--stores deribit_dvol=PATH`. A chain without VOLX gets nothing: its text stays as v10's.
4. In the same jobs, before the first addon_day call: `[ -d PATH ] || { echo "DVOL STORE MISSING PATH: stop"; exit 8; }` and one line
   `echo "DVOL STORE PATH"` into run.log, so the job log names the store read (request example 2).
5. trap() carries `--dvol-store PATH` into every re-call it writes (as v8 carries --quota, l.179), so the refills and the b job of the same
   chain read the same store.

## Generic
- Can vary: any chain name of CHAINS or COMBO; any existing folder as PATH; plan, file_a, file_b and launch; any day range.
- Proven by: --dry runs (file_job dry=True prints the job, l.185-186) on a temporary runner folder: (a) COMBO3 plan, file_a, file_b with
  PATH = a temp folder: the three texts hold `--stores deribit_dvol=` that folder, the DVOL STORE line and the trap's --dvol-store;
  (b) COMBO4 and VOLX the same; (c) BOOKXCOST, LIQX, FLOWX, POSX1 with PATH: text equal to v10's for the same call (file name aside);
  (d) every chain without --dvol-store: equal to v10's; (e) PATH missing: exit 2, nothing in the runner's IN folders, no claim file.
  The tests never file into the real runner (${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner): always --runner
  with a temp folder.

## Never recompute
- The DVOL values, the reader's file name and its pin (363a836292758985): read by addon_day and the reader as they are. The tool only writes
  a job's text; it reads no data.
- The producer pins of CHAINS (l.67-74) and every other constant of v10: copied, never changed.

## Rules that apply
R3 R6 R7 R9 R12 (testlab/keeper/RULES.md); lessons CA122 and CA125 (nothing moves: one argument, every line that writes A or the addon_day
call changed together, l.116-118 and l.172-173), NA005; the lab owner's note "never rule a date, coin or path as a default": PATH has no default.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: no data. One os.path.isdir(PATH) per call.
- Kept and reused: none: the tool writes job texts only.
- Shared work computed once: none.
- Writes: the job files, as v10 (text: the runner reads text job files; an exception to R15b, as v10).
- One unit (one --dry filing of COMBO3 file_a, one day): under 1 s, like v10. Full run: the tests under 60 s. Limit: 300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| Which stream key? | deribit_dvol. The ruling's word "dvol" is also a key of addon_inputs_v1 (l.56) but VOLX's NEEDS asks deribit_dvol (prod_VOLX_v1.py l.104), so a store given as dvol= would be set and never read | addon_inputs_v1.py l.55-56; the request's own "<dvol stream>" left this to the lab owner (its "Not checked", item 1) |
| "for P == 'VOLX' only": which chains? | every chain whose groups hold VOLX: VOLX, COMBO3, COMBO4. The nightly files VOLX inside COMBO3 (daily_day_v10.py l.374, l.384), so P == 'VOLX' alone would never fire there. BOOKX and COST in the same pass read no deribit_dvol, so the store changes nothing for them | the request's job ("in the nightly X1 add-on pass for group VOLX") |
| The path: in the code or an argument? | an argument, --dvol-store, no default; the nightly gives /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit | the request's path; the lab owner's rule that no path is a default (scan_code refuses one at B7) |
| --stores or the reader's VOLAT_DERIBIT variable? | --stores, as ruled: it stands in the addon_day call printed in the job, so the store read can be seen; a variable is invisible in the command and would also reach any other reader of the job | ruling A1 (20261223T173535Z_for_testlab.md) |
| Refused where, for a missing store? | twice: at filing (exit 2, nothing filed) and in the job before addon_day (exit 8), because a store can go between filing and running (a drive unmounted) | request example 3: "refused before phase A ... must not fall back silently" |
| Only plan and a jobs, or b too? | every stage of the chain (plan, a, b): A= is one line used by all three; one store for the whole chain | chains_v10 l.172-173 (one A for every stage) |
| How the nightly uses it | not this tool's job: the TESTLAB seat installs it through a new daily chain edition whose daily_day calls chains_v11 with --dvol-store and pins its sha16 (DAILY_GO_TEMPLATE_V5.job.sh l.11, l.18 pin and test chains_v10 today) | the request's "Not its job" (no other group, no reader default); ruling A1 "the seat's to do" |


## Lab owner ruling 1 (2026-12-23T18:03:43Z; testlab/rulings/volx_dvol_store_1.md)
By the night lab owner (labowner), 23 Dec 2026 18:03Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: none (volx_dvol_store_1.md does not exist; this is ruling 1).

## Question (R0 block, keeper 18:02:29Z)
Example 1 (normal): the reader finds 3 facts in the expected answer that the request does not give, and asks which day D, and which
numbers or words (rows read, the BUILT_D.ok line 2 text, the MANIFEST stores value) the normal case should give.

## Decision
1. No day D, no row count, no MANIFEST value. R0 expects no value read from data (rulings price_from_aggtrade_1 point 1,
   part_census_1 point 3, feed_day_move_2, day_rebuild_seller draft 20261212T070704Z: the same question, ruled the same way).
   Day D is not a fixed date: it is "the first day the nightly builds after the install whose BTC DVOL file
   (deribit_dvol_BTC_YYYY-MM-DD.csv.gz) is in /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit". A fixed date would be a
   date ruled as a default (refused by scan_code at B7), and the check of a real day belongs to T2/V1 and to Baker's own reading of
   the first nightly after install (Accepted when).
2. The three facts are the other names on BUILT_<D>.ok line 2, given here word for word as the requester's reference figures
   (random_moments way). Today line 2 of
   ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261222.ok reads:
   `# NO_FILE named in: BASE.A1, TAIL.A1, X1.POSX, X1.VOLX`
   Expected for example 1: line 2 names no X1.VOLX; the other names BASE.A1, TAIL.A1 and X1.POSX stay as they are (this tool does not
   touch them; whether they are still there on day D is not this tool's result).
3. What the tool itself gives for example 1, without any data (the design's "Proven by" (a)): the job texts chains_v11 files for
   COMBO3 (plan, file_a, file_b) with --dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit hold
   `--stores deribit_dvol=/Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit` in the A= line and the addon_day call, the line
   `echo "DVOL STORE /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit"` into run.log, and `--dvol-store` with that path in
   the trap's re-calls. The reader works this from the design; it needs no access to SEAGATE8.

Why not the other readings: a named past day (20-22 Dec) is example 2's case (no BTC DVOL file); a row count or MANIFEST value cannot be
known before the build and would make R0 wait on a nightly that comes only after install.

## What to do
- Fresh reader: give example 1 as in points 2 and 3; give no day, no row count.
- TESTLAB seat: in .keeper/ASK_FULL.md, example 1's Expected stays structure only; the three names are now in this ruling, so the
  block's facts are covered. Example 2 and 3 Expected need no change.
- Tester: at T2, test point 3 on --dry filings to a temp runner; the real day check (point 2) is Baker's after install.

(This ruling answers the block: R0: pack: example 1: the expected answer holds 3 facts (numbers or result words) that are not in the request or design. The input is the SEAGATE8 store on the first day built after the install, but the request names no day D, no row count and no BUILT line text, and the SEAGATE8 folder is outside the tester's reach. Which day D, and which numbers or words (for example rows read, the BUILT_D.ok line 2 text, the MANIFEST stores value) should the normal case give)


## Lab owner ruling 2 (2026-12-23T18:31:03Z; testlab/rulings/volx_dvol_store_2.md)
By the night lab owner (labowner), 23 Dec 2026 18:29Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: volx_dvol_store_1.md (ruling 1). This is ruling 2.

## Question (B7 block, builder2 message 20261223T182729Z_builder2_db1f56)
`k check` at B7 refuses chains_v11.py lines under R7 (dates), R13 (machine paths) and R15b (json.load of PLAN.json). The design
(ASK.md "Reuses", ARCHITECTURE 5.3, 6.1, 8.2, 8.3) orders v10's constants and texts copied unchanged, and the locked tests check them
byte for byte. Builder2 asks: are the lines copied unchanged from chains_v10 exempt?

## What was looked up (read; nothing was run)
- `diff` of chains_v10.py (DAILY_CHAIN_V1_0_2 tree, producers_v6) against src/chains_v11.py: v11 changed lines 2-8 (docstring head),
  70, 123, 125, 129, 170-202, 211-219, 223-225, 291, 385, 425, 467, 472. Every other line is v10's.
- keeper.py l.1456-1515: a kept lab owner ruling of the tool with the line `copied unchanged from: <folder>` drops a level 1 finding
  (scan_code R7/R13, scan_speed R15b, ruff, pyright) when the finding's line text is a line of THE FILE OF THE SAME NAME in that
  folder (l.1493, basename). The source is chains_v10.py, the copy chains_v11.py, so the v10 folder itself matches nothing.
- scan_code (l.1425-1432) gives a string's FIRST line number. So three findings sit on lines v11 changed and stay after any exemption:
  - line 2: the module docstring (v10's dates 20260309/20260310/20260719 are inside it; its first line is v11's new head);
  - line 385 and line 425: `'file_b COMBO4 %d 20260719'` on the lines where v11 added `, a.P` to the trap call.
- Precedents, ruled the same way: guard_hourly_log_3 (9 Dec, which made this keeper rule), feed_hour_copy_parts_only_1 point 3,
  feed_cycle_packed_hours_1 point 2: old lines copied as they are are exempt through `copied unchanged from:`; new lines stay under
  every rule.

## Decision
1. Yes, builder2's option 1: lines of chains_v11.py copied unchanged from chains_v10 (sha16 39df96a6cb8fb917) are exempt from R7,
   R13 and R15b (and level 1 ruff/pyright). Every line v11 adds or changes stays under every rule. The keeper reads it from:

copied unchanged from: ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/volx_dvol_store/proof/v10_base

   That folder holds one file, `chains_v11.py`, which is a BYTE COPY of chains_v10.py (sha16 39df96a6cb8fb917), named as the copy so
   that the keeper's same-name match finds it (l.1493). It is v10's text under v11's name, nothing else.
2. The three findings on changed lines are the builder's, and are met in the changed lines, with no change to any job text:
   - Docstring: keep v10's docstring exactly as v10 has it, its opening line being v10's line 2 text. Move v11's paragraph (its
     current lines 2-7) into `#` comment lines just before the docstring. Same words, no date in digits.
   - Lines 385 and 425: write the day with v10's own constant for it, `SEED3_DAY` (l.144, `20260719`, the day of COMBO4's state that
     COMBO3 starts from): `'file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)`. The text is the same bytes; the locked tests prove it.
3. Not option 2 (a wrapper that execs v10 at run time): it needs v10's machine path (R13), changes ARCHITECTURE 8.3 and reopens B6.

Why not the other readings: refusing the exemption leaves no way through B7, because the locked test_known_constants_unchanged and
the byte-for-byte text tests forbid changing those lines; exempting the whole file would let v11's new lines escape the rules; an int
literal for 20260719 would pass the scan only by hiding the date, where SEED3_DAY names it.

## What to do:
builder2 (B7, open now):
1. Make the folder testlab/tools/volx_dvol_store/proof/v10_base/ and put in it a byte copy of
   ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/producers_v6/chains_v10.py
   named `chains_v11.py`. Check its sha16 is 39df96a6cb8fb917; if not, stop and write to labowner. Never edit that copy.
2. In src/chains_v11.py make only the two changes of point 2 (docstring head to `#` comments, SEED3_DAY on lines 385 and 425).
   No other line changes. Update proof/make_v11.py so it still rebuilds the file exactly.
3. `testlab/k test` (29 must still pass), then `testlab/k check`. Any finding left on a line that is NOT v10's is yours to fix under
   the rules. A finding left on a line that IS v10's byte for byte: one message to labowner with the line, no other way round.
4. Do not reopen B6 or edit ARCHITECTURE.md for this: this ruling is the record of the two extra patched places.

tester2: nothing changes in the tests.

Not looked at: the full `k check` output (taken from builder2's message and the diff), and whether ruff or pyright flag other v10
lines (the same exemption covers them).

(This ruling answers the block: B7: ruling: 20261223T182729Z_builder2_db1f56 are the v10 lines copied unchanged into chains_v11 exempt from R7 R13 R15b, tests 29 of 29 pass)
