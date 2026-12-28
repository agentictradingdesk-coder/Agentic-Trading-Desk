# ARCHITECTURE: volx_dvol_store (chains_v11.py) V1.0 (builder2, 23 Dec 2026; status: registered at B8)

Sources used throughout: ASK.md (Baker's request and the lab owner's design, 23 Dec 2026 18:00Z), ruling 1
(testlab/rulings/volx_dvol_store_1.md), ruling 2 (testlab/rulings/volx_dvol_store_2.md: lines copied unchanged from v10 are
exempt from R7, R13 and R15b; v11's head paragraph as `#` comments; SEED3_DAY on the two trap lines), answers.toml (the B5 contract), decisions.toml, and the base file
${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/producers_v6/chains_v10.py
(sha16 39df96a6cb8fb917, as pinned in DAILY_GO_TEMPLATE_V5.job.sh l.11, per the design). Line numbers "v10 l.N" are lines of that file.

## 1. Identity
| field | value |
|---|---|
| tool | volx_dvol_store: the program testlab/tools/volx_dvol_store/src/chains_v11.py |
| version | V1.0 (first edition of chains_v11; base chains_v10 39df96a6cb8fb917) |
| area | Daily_Build (the daily chain's producer filer) |
| owner seat | TESTLAB lab, built by builder2; installed in the nightly by the TESTLAB seat (SCOPE.md "Not its job") |
| reviewers | the keeper's B6 reviewer and the tester (T1-T3) |
| status | registered (B8); 66 of 66 tests passed, proven at T3, receipt .keeper/t3_outside.json |
| asked by | Baker, 2026-12-23 17:37Z, message 20261223T173600Z_labowner_bb0e29, from the lab owner's DVOL ruling point A1 (ops/labowner/20261223T173535Z_for_testlab.md) |
| related | called by daily_day_v10.py (DAILY_CHAIN_V1_0_2, l.354-384) through a future daily chain edition; calls nothing itself; the jobs it files run addon_day_v3.py, which reads DVOL through prod_reader_deribit_dvol_v1 (pin 363a836292758985) |

## 2. Purpose and scope
### 2.1 The question it answers
Which DVOL store the nightly VOLX add-on pass reads. With `--dvol-store PATH`, every job filed for a chain holding VOLX passes
`--stores deribit_dvol=PATH` to addon_day_v3, so X1.VOLX reads BTC DVOL from the SEAGATE8 store instead of the reader's Expansion default,
which has no BTC DVOL after 2026-09-29 (ASK.md Job).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| move, copy or link DERIBIT to DVOL_ROOT | nobody: the lab owner ruled no move (ASK.md Not its job) |
| change another group's call or any reader's default store | nobody: out of this ask |
| pull DVOL files | TESTLAB for 20-22 Dec; DOWNLOADS_V1_3_1 for later days |
| rebuild old days or swap an old day's VOLX part | a separate ask (old_day_part_swap) |
| install itself in the nightly | the TESTLAB seat, through a new daily chain edition that pins chains_v11's sha16 |
| read or check DVOL values | addon_day_v3 and prod_reader_deribit_dvol_v1, unchanged |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the nightly (daily_day of the next daily chain edition) | runs chains_v11 plan, file_a, file_b COMBO3 ... --dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit | the FILED line; the runner then runs the job |
| Baker | reads BUILT_D.ok line 2 and the VOLX job's run.log after the first nightly following the install | whether X1.VOLX left line 2; the DVOL STORE line names the store read |
| a seat filing by hand | the same command, any chain, with --dry to see the text | the printed DRY text |
### 2.4 Done means
- Without `--dvol-store`: every job text equals chains_v10's for the same call, byte for byte, except the trap's own file name
  (chains_v11.py for chains_v10.py). Every test of test_chains_v10.py passes on v11 unchanged (design, Reuses).
- With it, for VOLX, COMBO3 and COMBO4 (plan, file_a, file_b, launch): the text holds `--stores deribit_dvol=PATH` in the A= line or the
  addon_day call, the store check with exit 8, the line `echo "DVOL STORE PATH"` and `--dvol-store PATH` in every trap re-call
  (ruling 1 point 3).
- With it, for every other chain: text equal to v10's (file name aside).
- PATH missing or not a folder: exit 2, nothing filed, no claim file, the message names PATH.
- One --dry filing under 1 s; the tests under 60 s.

## 3. Requirements
### 3.1 Functional (tests in tests/test_chains_v11.py, the tester's; every one passed, proven at T3, receipt .keeper/t3_outside.json)
| id | the tool must | test (what proves it) |
|---|---|---|
| F1 | take `--dvol-store PATH`, no default | test_planted_no_default_store |
| F2 | without --dvol-store, write every job text byte for byte as chains_v10 for the same call, the trap file name aside | test_known_no_store_is_v10_text_every_chain, test_known_no_store_launch_is_v10_text, test_property_without_store_equal_v10, test_known_v10_tests_on_v11, test_known_constants_unchanged, test_recount_jobs_lanes_and_tags_as_v10 |
| F3 | with PATH, for VOLX, COMBO3, COMBO4: put `--stores deribit_dvol=PATH` at the end of the A= line (common) and of the addon_day call (body) | test_known_combo3_plan_a_b_hold_the_store, test_known_combo4_and_volx_hold_the_store, test_known_combo3_file_a_counts, test_known_light_volx_block_holds_the_store_in_the_call, test_recount_volx_text_is_v10_plus_the_ruled_lines_only |
| F4 | with PATH, in the same jobs, before the first addon_day call: `[ -d PATH ] \|\| { echo "DVOL STORE MISSING PATH: stop"; exit 8; }` and `echo "DVOL STORE PATH"` | test_known_filed_job_writes_the_store_line_into_run_log, test_planted_store_gone_at_run_time_stops_with_8, test_planted_v10_text_fails_the_volx_counts |
| F5 | with PATH, carry `--dvol-store PATH` into every trap re-call written by a job of a VOLX chain | test_known_combo3_plan_a_b_hold_the_store, test_property_any_store_any_chain |
| F6 | with PATH, leave the text of every chain without VOLX (BOOKXCOST, BOOKX, COST, FLOWX, LIQX, POSX, RETX, POSX1) equal to v10's | test_known_other_chains_with_store_are_v10_text, test_property_any_store_any_chain |
| F7 | with PATH not an existing folder: exit 2 before anything is filed or claimed, message names PATH | test_planted_missing_store_refused_nothing_filed[plan, file_a, file_b, launch], test_property_missing_store_always_refused, test_planted_non_volx_chain_bad_store_refused, test_extra_refused_store_message_is_one_whole_line |
| F8 | with PATH not absolute, or holding a character outside letters, digits and `_ . / -`: exit 2 the same way | test_planted_store_not_a_plain_folder_refused[file, relative, unsafe] |
| F9 | real input: run the --dry filings on the real store path named by real_sample | test_real_store_combo3_example_1, test_real_store_is_seen_as_a_folder_as_a_command: 2 passed, proven at B7, receipt .keeper/real_run.json |
| (v10) | every v10 path the base already had (file_job, file_a quota and memory, file_b, posx1_waits, launch) | the other 34 test_extra_* tests added at T3 (35 in all, one under F7) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one --dry filing under 1 s; whole test run under 60 s; limit 300 s | test_speed_one_dry_combo3_file_a_under_1s, test_speed_dry_plan_as_a_command_under_1s, test_speed_every_call_under_60s; the 66 tests ran in 1.75 s, proven at T3, receipt .keeper/t3_outside.json |
| N2 | memory peak | under 100 MB (it holds a few KB of text) | not measured separately: no data read |
| N3 | disk written per run | one job file of about 4 KB per filing, as v10; 0 with --dry | the job file size |
| N4 | cores | 1 | one process, no threads |
| N5 | same output every time | the job text depends only on the arguments and the runner's folder state, as v10; only the claim's UTC stamp and job number vary | re-run of the same --dry call gives equal text |
| N6 | availability | N/A: not a service, one short process per call | - |
| N7 | no silent fallback | a given store is the one read, or the job stops | F4, F7 |
### 3.3 Constraints
Python 3.11 at /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 (answers.toml command; the trap uses the same, v10 l.179).
Standard library only. The real runner (${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner) is never used
by tests: always `--runner` with a temp folder and `--dry`. The job text may not hold dd, rm, rmdir, sudo, git, sleep, timeout or alarm
(v10 l.156, BAD; refused when filing). SEAGATE8 may be unmounted at run time: hence the in-job check (exit 8).
### 3.4 Owner laws that apply
- R3 R6 R7 R9 R12 of testlab/keeper/RULES.md (ASK.md "Rules that apply").
- Lessons CA122 and CA125: one argument; every line that writes A or the addon_day call changes together (v10 l.116-118 and l.172-173).
- NA005 and the lab owner's note "never rule a date, coin or path as a default": PATH has no default.
- a rule of the owner: the lab owner defines, the abilities implement.
- Text job files are an exception to R15b, as chains_v10: the runner reads only text jobs (answers.toml output_row).
- Ruling 2 (testlab/rulings/volx_dvol_store_2.md): the lines of src/chains_v11.py copied unchanged from chains_v10 are exempt from R7,
  R13 and R15b, read by the keeper from `copied unchanged from:` proof/v10_base (a byte copy of chains_v10.py named chains_v11.py);
  every line v11 adds or changes stays under every rule.

## 4. Context
```
 caller (daily_day, or a seat)  --args-->  [ chains_v11.py ]  --job text-->  runner LANE/IN/N_judge_PRODUCERS_TAG.job.sh
                                                                                  |
                                       runner runs it: addon_day_v3 ... --stores deribit_dvol=PATH
                                                                                  |
                                   prod_reader_deribit_dvol_v1 reads PATH/deribit_dvol_BTC_YYYY-MM-DD.csv.gz
                                                                                  |
                                          lab_days X1.VOLX part, BUILT_D.ok  -->  Baker
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| daily_day (next daily chain edition) | in | the command and its arguments | answers.toml command | TESTLAB seat |
| runner folder | out | job file in LANE/IN, claim in job_claims/ | v10 l.182-207, unchanged | runner's |
| claims folder ${DATA_DRIVE}/judge_scratch/work_P1/claims | out | P_D_K.a claim files (file_a, not with --dry) | v10 l.210-211, 333-351, unchanged | LAYERS |
| addon_day_v3.py | out (inside the job) | `--stores deribit_dvol=PATH` | store_map l.839-848: a given key replaces the default (design, Reuses) | LAYERS |
| addon_inputs_v1.py | read by addon_day | key deribit_dvol -> prod_reader_deribit_dvol_v1 (l.55) | unchanged | PRODUCERS |
| prod_reader_deribit_dvol_v1 | read by addon_day | PATH/deribit_dvol_BTC_YYYY-MM-DD.csv.gz (l.48-49) | pin 363a836292758985, unchanged | PRODUCERS |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the DVOL store | --dvol-store | any absolute folder; the nightly gives /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit | folder of deribit_dvol_BTC_YYYY-MM-DD.csv.gz, never opened by this tool | not read | os.path.isdir once per call (exit 2), and `[ -d PATH ]` in the job (exit 8) | N/A: pulled by TESTLAB (20-22 Dec) and DOWNLOADS_V1_3_1 |
| the runner folder | --runner | job_claims/ and LANE/IN/ | folders, as v10 | listing only | as v10 (a lane with no IN is no lane, v10 l.303) | N/A |
| chain plans | none (v10 constants) | ${DATA_DRIVE}/judge_scratch/work_P1/X1_P/tmp_split/day=D/PLAN.json | json, as v10 | KB | as v10 (file_a skips a day with none) | addon_day --stage plan |
| lab_days index | none (v10 LD) | ${HOME_DIR}/volat_store/lab_days/day=D/... /index.json | as v10 | existence only | as v10 | N/A |
No data table is read (answers.toml input; real_days = no).
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| one job text per chain stage | RUNNER/LANE/IN/N_judge_PRODUCERS_TAG.job.sh, or printed after `DRY LANE TAG` with --dry | shell text (named exception to R15b, as v10) | header lines # JOB, # QUEUE, # WRITES_MB, # MEM_MB, # CORES; body as v10 plus the lines of F3-F5 | the runner |
| claim | RUNNER/job_claims/JN.claim | text `PRODUCERS TAG UTC` | as v10 | file_job's numbering |
| a-claim | claims/P_D_K.a | text `JN LANE` | as v10 | file_a |
| printed line | stdout | `FILED N LANE TAG` or `DRY LANE TAG` | as v10 | the caller |
| in the job's run.log | RC/run.log (RC = FX + RECEIPTS + /q_N) | text | the new line `DVOL STORE PATH` | Baker |
### 5.3 Time
The tool reads no clock but v10's claim stamp (time.gmtime, `%Y-%m-%dT%H:%M:%SZ`, UTC, v10 l.194). Days D1, D2 are int YYYYMMDD as v10;
no day is a default added by v11 (v10's --from 20260310 and --to 20260719 defaults are copied unchanged, as the design orders). Which DVOL
day is read is addon_day_v3's guard (up to the day before today, UTC), unchanged. No lookahead question: the tool computes no value.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| --dvol-store not given | nothing: v10's text | a default path |
| PATH not an existing folder at filing | `refused: --dvol-store PATH is not an existing folder` on stderr, exit 2 | a filed job, a claim, a fallback |
| PATH relative or with an unsafe character | `refused: --dvol-store PATH must be an absolute path of letters, digits and _ . / -` on stderr, exit 2 | a quoted or escaped path in a job |
| PATH gone when the job runs | `DVOL STORE MISSING PATH: stop` in run.log, exit 8 | running addon_day on the reader's default |
| the DVOL file of a day missing in PATH | addon_day's own message, naming the SEAGATE8 path (ASK example 2) | handled by this tool |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | the v10 constants (CHAINS, COMBO, POOL, ...), copied unchanged, plus the global DVOL (None or PATH) | - | names and limits | no path constant added (PATH comes from the argument only) |
| L2 readers | v10's folder listings (pending, mem_now, base_built, posx1_waits) | runner and chain folders | counts, existence | unchanged |
| L3 compute | text builders: body, common, trap(cmds, P=''), seed3, plus new has_volx(P), dvol_lines(P) and dvol_args(P) | chain name P, DVOL | text pieces | dvol_* return '' when DVOL is None or P holds no VOLX |
| L4 writers | file_job, plan, file_a (and its worker _file_a), file_b, launch | text | job files, claims, printed lines | unchanged but for the new text; file_job's BAD word check reads the text with PATH taken out, so a word inside the store path is no command (test_extra_file_job_word_inside_the_store_is_no_command) |
| L5 entry | main(): argparse with --dvol-store, check_store(path) (SAFE_PATH, os.path.isdir), dispatch | argv | exit code | refuses (exit 2) before any filing |
### 6.2 Components
```
main() --parse--> check_store(PATH) --exit 2 if bad-->
   |
   +--> launch / plan / file_a / file_b   (v10, unchanged flow)
            |
            +--> common(P, extra)  -- adds dvol_lines(P) before A=, and dvol_args(P) at the end of A
            +--> body(P, ...)      -- adds dvol_lines(P) before the addon_day call, dvol_args(P) at its end
            +--> trap(cmds, P)     -- adds " --dvol-store PATH" to each re-call when has_volx(P)
            +--> file_job(...)     -- unchanged (prints DRY or files)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| does chain P hold VOLX | chains_v11.has_volx(P) | bool | groups(P) (v10 l.149) | 'VOLX' in groups(P) |
| the store argument text | chains_v11.dvol_args(P) | text | DVOL, has_volx | ' --stores deribit_dvol=PATH' or '' |
| the in-job store lines | chains_v11.dvol_lines(P) | text | DVOL, has_volx | the check line (exit 8) and the echo line, or '' |
| the trap's re-call suffix | inside chains_v11.trap(cmds, P) | text | DVOL, has_volx | ' --dvol-store PATH' when not already in the call |
### 6.4 Processes, threads and limits
One process per call, no threads, no subprocess; it ends after one filing pass (seconds). The job it files is run by the runner under the
lane's own limits (declared minutes and MEM_MB as v10). file_a and file_b take v10's flock locks (l.296-297, l.364-365), unchanged.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| --dvol-store not an existing folder | refuses before any filing or claim, names PATH | 2, `refused: --dvol-store PATH is not an existing folder` | stderr |
| --dvol-store relative or unsafe | refuses the same way | 2 | stderr |
| bad argument, unknown command | argparse | 2 | stderr |
| unknown producer | as v10 (SystemExit with text) | 1, `unknown producer P` | stderr |
| forbidden word in a body | as v10, the store PATH taken out of the text before the search | 1, `refused: WORD in the body` | stderr |
| store gone when the job runs | the job stops before addon_day, no trap set yet | 8 in the job, `DVOL STORE MISSING PATH: stop` | RC/run.log |
| producer file changed | as v10 | 9 in the job | RC/run.log |
| done | FILED or DRY line printed | 0 | stdout |
### 6.6 Speed and memory design
No cache, no data read. One os.path.isdir per call; the rest is v10's folder listings. Measured at B7 by the tests' run time.
### 6.7 Same output every time
Text is built from the arguments and folder state only, in v10's fixed orders (CHAINS order, sorted parts). PATH is written exactly as
given (no normalising), so the same call gives the same text. Only the claim stamp and the job number vary, as in v10.
### 6.8 Extension
Another stream's store would be one more argument and one more (key, groups) pair beside dvol_args; nothing shared changes.

## 7. Interfaces
### 7.1 The one command
The whole command of answers.toml:

/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/volx_dvol_store/src/chains_v11.py {launch|plan|file_a|file_b} [P] [D1] [D2] [every chains_v10 option, unchanged: --from --to --only --split --block --workers --cap-mb --parts --cap --dry --quota --seller --runner --code] [--dvol-store PATH]. Example: ... src/chains_v11.py file_a COMBO3 20261223 20261223 --runner <temp runner folder> --dry --dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit. PATH has no default. Not given: every job text is byte for byte chains_v10 text for the same call, the trap file name aside. Given and not an existing folder: exit 2 at filing, nothing filed, the message names PATH. Exit codes otherwise as chains_v10.

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| launch | files light chain blocks and split chains' plan jobs, as v10 | --from --to --only --split --block --workers --cap-mb --dry --runner --code --dvol-store | job files | 0 / 1 / 2 |
| plan | one plan job of a split chain | P D1 D2, --parts --cap --dry --runner --dvol-store | one job file | 0 / 1 / 2 |
| file_a | a jobs over the pool lanes | P D1 D2, --parts --cap --quota --dry --runner --dvol-store | job files, a-claims | 0 / 1 / 2 |
| file_b | one b job in the chain lane | P D1 D2, --dry --runner --dvol-store | one job file | 0 / 1 / 2 |
check, units, read, submit: N/A, chains_v11 is one filing program, as v10.
### 7.2 Files and APIs other tools read
The job text (read by the runner) and the run.log line `DVOL STORE PATH` (read by Baker). No schema file: the text is v10's, with the
F3-F5 additions. A change of either is a new edition of chains.
### 7.3 TOOL.json
N/A: the lab's tools are described by answers.toml and this file; no TOOL.json is asked.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 | answers.toml command, and the trap's interpreter (v10 l.179) | PSF |
| standard library: argparse, datetime, fcntl, json, os, re, sys, time | with Python | - | PSF |
No outside package (B4).
### 8.2 Code rules
No new machine path in code (PATH is an argument). v10's own constants are copied unchanged by the design's order. Run with -B. Type check
and the lab's code checks at B7; new functions small with docstrings (inputs, output, refusals).
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/chains_v11.py | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/producers_v6/chains_v10.py | the whole base | base 39df96a6cb8fb917; built file bf60928d675bb414 (B7, ops/builder2/20261223T183219Z_inbox.md) | yes: v11's head paragraph as `#` comment lines before v10's own docstring (ruling 2), --dvol-store, DVOL, SAFE_PATH, has_volx, dvol_args, dvol_lines, check_store, trap(cmds, P=''), `me` = chains_v11.py, the BAD search without PATH in file_job, `'file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)` on the two trap lines (ruling 2) |
| proof/v10_base/chains_v11.py | the same chains_v10.py | byte copy under v11's name, the keeper's `copied unchanged from:` folder (ruling 2); never edited | 39df96a6cb8fb917 | no |
| proof/make_v11.py | builder2 | checks the base sha16, writes proof/v10_base/chains_v11.py and rebuilds src/chains_v11.py by exact replacements | - | - |

## 9. Where everything is placed
### 9.1 The home (testlab/tools/volx_dvol_store/)
```
volx_dvol_store/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/chains_v11.py        the program (B7), the one file of src/
  tests/                   the tester's tests (T2, T3), never edited by the builder
  proof/make_v11.py        builds src/chains_v11.py from the base (B7)
  proof/v10_base/chains_v11.py   byte copy of chains_v10.py for ruling 2's exemption
```
### 9.2 Outside the home
| what | where |
|---|---|
| job files | the --runner folder (tests: a temp folder; nightly: the real runner, set by the caller) |
| claims | ${DATA_DRIVE}/judge_scratch/work_P1/claims (v10, file_a without --dry only) |
| installed copy | team/LAYERS/scripts/producers_v6/chains_v11.py under FX, by the TESTLAB seat (the trap's `me`) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --dvol-store | the DVOL store given to addon_day for chains holding VOLX | /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit | no; absent means v10's texts |
| --runner | the runner folder | a temp folder in tests | as v10 (default v10's runner) |
| CHAINS_RECEIPTS | environment, receipts path under FX | as v10 | as v10 |
No settings file: the program takes arguments, as v10.

## 11. Running it on the Mac
### 11.1 Runner job
The tool writes runner jobs; it is not one. Each job keeps v10's header (`# JOB`, `# QUEUE LANE (declared minutes: N; P1 split)`,
`# WRITES_MB: 200`, `# MEM_MB: N`, `# CORES: 2`), v10's sha16 checks of the producer files, and no forbidden word.
### 11.2 Live services
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L3/L4 | tests/test_chains_v11.py (T2, T3) | a temp runner with job_claims/ and LANE/IN/ for every lane; a temp folder as PATH | F1-F8: 64 passed, proven at T3, receipt .keeper/t3_outside.json | k test |
| all | v10's tests run against v11 without --dvol-store (test_known_v10_tests_on_v11) | as v10's | every v10 test unchanged: passed, proven at T3, receipt .keeper/t3_outside.json | k test |
| real | test_real_store_combo3_example_1, test_real_store_is_seen_as_a_folder_as_a_command | the SEAGATE8 store path (isdir only) | F9: 2 passed, proven at B7, receipt .keeper/real_run.json | keeper real gate |
Line coverage of src/chains_v11.py: 264 statements, 0 missed (100%); planted faults: a sample of 60 of 1614, two named in the receipt's
list (x__file_a__mutmut_104, x_main__mutmut_98), proven at T3, receipt .keeper/t3_outside.json.
### 12.2 Proof of meaning
The independent answer is chains_v10 itself: for every call without --dvol-store, and for every non-VOLX chain with it, v11's --dry text
equals v10's after replacing chains_v11.py by chains_v10.py. For VOLX chains, the expected lines are those of ruling 1 point 3, word for word.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no new machine path | the lab's code scan at B7 (R7, R13) |
| nothing unused | every new function is used | each is called by common, body, trap or main |
| one definition | has_volx is the only place that decides which chains | 6.3 |
| type check | zero errors | pyright at B7 |
| same output | re-run equal | N5 |
| forbidden words | no BAD word in any text | v10's file_job check stays |
### 12.4 Change and refactor gate
v10 and v11 --dry texts side by side on the same calls, EQUAL but the file name (F2, F6).
### 12.5 Performance
The tests' run time at B7, under 60 s (N1).

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 build | B7 in testlab/tools/volx_dvol_store/src | the lab | k test, k check |
| 2 register | B8 | the lab | the keeper's tick |
| 3 install | the TESTLAB seat copies chains_v11.py to FX/team/LAYERS/scripts/producers_v6/ and makes a new daily chain edition whose daily_day calls it with --dvol-store and pins its sha16 | DAILY_CHAIN next edition | its release json |
| 4 accept | Baker reads the first BUILT_D.ok after install for a day whose BTC DVOL is in the store | LAYERS/notes/built | line 2 without X1.VOLX |
Rollback: the daily chain edition points back to chains_v10 (DAILY_CHAIN_V1_0_2).

## 14. Operations
### 14.1 Watching it
The FILED lines of the nightly's log; in each VOLX chain job's run.log the line `DVOL STORE PATH`; Baker's reading of BUILT_D.ok.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| store missing at filing | exit 2, stderr names PATH | nothing filed | mount SEAGATE8 or fix the path, file again |
| store gone at run time | exit 8 in run.log | addon_day not run, no trap re-call | mount it, file the stage again |
| DVOL file of a day missing | addon_day's log names the SEAGATE8 file | X1.VOLX still on line 2 | pull the day (TESTLAB, DOWNLOADS_V1_3_1) |
| X1.VOLX still on line 2 with the file there | Baker's reading | the DVOL path was not the whole cause | Baker opens a case from the VOLX job log (ASK Accepted when) |
### 14.3 Runbook
- See a text: `.../chains_v11.py file_a COMBO3 D D --runner R --dry --dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit`
- File: the same without --dry. Re-file a stage: the same command again (v10's claims stop doubles).
- Logs: RC/run.log of the job (RC = FX + RECEIPTS + /q_N).

## 15. Safety
The tool deletes nothing and moves nothing; it writes only new job files (open 'x', rename, as v10) and claims (O_EXCL). Tests never use
the real runner. No secret is written. The DVOL store is only checked for existence.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design, rulings 1 and 2 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (command, input, output) |
| decisions.toml | every design decision with its source |
| README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md, TOOL_CARD.md | N/A in the lab: section 3 here holds the requirements; the header paragraph of chains_v11.py is its changelog line |

## 17. Decisions
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | stream key deribit_dvol | dvol / deribit_dvol | VOLX NEEDS names deribit_dvol (prod_VOLX_v1.py l.104); a dvol= store would be set and never read | the store is read by VOLX | design Meanings row 1 |
| D2 | chains VOLX, COMBO3, COMBO4 (has_volx) | P == 'VOLX' only / every chain | the nightly files VOLX inside COMBO3 | one function decides | design row 2 |
| D3 | PATH from --dvol-store, no default | constant / argument | no path ruled as a default | the nightly names it | design row 3 |
| D4 | --stores on the A= line and the addon_day call | VOLAT_DERIBIT variable / --stores | seen in the printed command; reaches no other reader | text change only | design row 4, ruling A1 |
| D5 | refused twice: exit 2 at filing, exit 8 in the job | one place / two | a drive can go between filing and running | no fallback ever | design row 5, ASK example 3 |
| D6 | every stage (plan, a, b) and every trap re-call | a only / all | A= is one line for every stage | one store per chain | design row 6 |
| D7 | PATH must be absolute, of letters, digits and _ . / - only, else exit 2 | quote it / refuse | the job runs `cd $CH`, so a relative path would point elsewhere; an unquoted shell character would split or run in the job; quoting would change the ruled text `echo "DVOL STORE PATH"` | the SEAGATE8 path and temp folders pass | the owner |
| D8 | the store check and echo go after the producer checks and before the A= line (common) or the addon_day call (body), so before the trap is set | before / after the trap | a missing store must not re-file anything | exit 8 ends the chain quietly | the owner |
| D9 | the filing check runs whenever --dvol-store is given, for any chain | VOLX chains only / always | a VOLX job's refill re-calls other chains with the same argument; one rule is simpler and refuses a bad path early | a non-VOLX call with a bad path is refused too | the owner |
| D10 | trap adds --dvol-store only in jobs of a VOLX chain, and only to a re-call that names none | always / VOLX chains only | non-VOLX texts must stay v10's (F6) | VOLX's refills of other chains carry it, which leaves their texts unchanged (D9 checks it) | the owner |
| D11 | example 1 gives no day, row count or MANIFEST value | a fixed day / structure only | ruling 1 | tests use --dry texts | ruling: testlab/rulings/volx_dvol_store_1.md |

## 18. Words used
| word | means |
|---|---|
| PATH | the folder given with --dvol-store, written exactly as given |
| chain | a key of CHAINS or COMBO (v10 l.67-74, l.129-131) |
| VOLX chain | a chain whose groups(P) hold VOLX: VOLX, COMBO3, COMBO4 |
| stage | plan, a (file_a) or b (file_b) job of a split chain, or a block job (launch, body) of a light chain |
| job text | the shell text file_job writes or prints |
| re-call | one command in a job's trap that runs chains again (refill or b) |
| v10's text | what chains_v10 writes for the same call, the trap file name aside |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| addon_day_v3 takes --stores once with several key=path, or repeated: only one key is given here, at the end of A | risk, still open: not checked at B7 (the tests use --dry texts and never run addon_day) | the first nightly after install (VOLX job run.log) | TESTLAB seat at install, Baker |
| a VOLX light chain (launch without VOLX in --split) uses body(); COMBO3 and COMBO4 only through plan/file_a/file_b (body takes CHAINS keys only, as v10) | closed: test_known_light_volx_block_holds_the_store_in_the_call passed, proven at T3, receipt .keeper/t3_outside.json | - | - |
| the installed path of chains_v11 must match the trap's `me` | risk | install | TESTLAB seat |
| whether DVOL was the whole cause of X1.VOLX on line 2 | question | the first nightly after install | Baker |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source (B6, brought up to the code at B8)
- [x] Every functional requirement has a test that passed: 66 of 66, proven at T3, receipt .keeper/t3_outside.json; F9 proven at B7, receipt .keeper/real_run.json
- [x] Guards of 12.3 pass: the keeper's B7 check ticked under ruling 2's exemption (proven at B7, receipt .keeper/real_run.json for the same code hash 96e9a90579dcf836)
- [x] Proof of meaning: v10 and v11 texts EQUAL where they must be (test_property_without_store_equal_v10, test_known_other_chains_with_store_are_v10_text; proven at T3, receipt .keeper/t3_outside.json)
- [x] Performance within 3.2: 66 tests in 1.75 s (proven at T3, receipt .keeper/t3_outside.json)
- [ ] Tests from the install: N/A in the lab, the TESTLAB seat's install step
- [x] Docs of section 16 up to date (B8)
- [x] Reviews answered (B6 reviewer, T3)
- [ ] Registered (B8: the keeper's tick writes the row)
