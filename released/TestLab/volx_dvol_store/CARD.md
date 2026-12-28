# volx_dvol_store: tool card (VOLX_DVOL_STORE_V1_0)

## What it does
chains_v11.py is chains_v10 with one new argument, `--dvol-store PATH` (no default): when given, every job it files for a chain whose groups hold VOLX (VOLX, COMBO3, COMBO4) passes `--stores deribit_dvol=PATH` to the add-on pass (the A= line and the addon_day call), checks the store exists before the first addon_day call and names it in run.log, and carries `--dvol-store PATH` into the trap's re-calls, so the nightly X1.VOLX reads BTC DVOL from the SEAGATE8 store instead of the reader's Expansion default.

## Command
`/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/volx_dvol_store/src/chains_v11.py {launch|plan|file_a|file_b} [P] [D1] [D2] [every chains_v10 option, unchanged: --from --to --only --split --block --workers --cap-mb --parts --cap --dry --quota --seller --runner --code] [--dvol-store PATH]. Example: ... src/chains_v11.py file_a COMBO3 20261223 20261223 --runner <temp runner folder> --dry --dvol-store /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit. PATH has no default. Not given: every job text is byte for byte chains_v10 text for the same call, the trap file name aside. Given and not an existing folder: exit 2 at filing, nothing filed, the message names PATH. Exit codes otherwise as chains_v10.`

## Inputs
No data table is read. Inputs are the command arguments: cmd text, P text (a key of CHAINS or COMBO), D1 and D2 int days YYYYMMDD as chains_v10, --dvol-store PATH text (an absolute folder path, checked once with os.path.isdir per call), --runner a folder with job_claims/ and <lane>/IN/ as chains_v10. The DVOL files in PATH (deribit_dvol_BTC_YYYY-MM-DD.csv.gz, read later by prod_reader_deribit_dvol_v1 through addon_day_v3) are never opened by the tool. No clock is read beyond chains_v10 own claim time stamps (UTC, %Y-%m-%dT%H:%M:%SZ).

## Outputs
One job text filed in <runner>/<lane>/IN/<n>_judge_PRODUCERS_<tag>.job.sh (or printed after DRY <lane> <tag> with --dry): a shell job for one chain stage (chain block, plan, a part of one day, or b over a day range), as chains_v10 writes it. With --dvol-store and a chain whose groups hold VOLX (VOLX, COMBO3, COMBO4), the text also holds --stores deribit_dvol=PATH in the A= line and in the addon_day call, the store check [ -d PATH ] with exit 8 and the line echo "DVOL STORE PATH" before the first addon_day call, and --dvol-store PATH in every trap re-call. Text, not parquet: the runner reads only text job files (an exception to R15b, as chains_v10).  Key columns: runner lane, job number n (J), tag (p1a_<P>_<D>_<K>, p1b_<P>_<D1>, chain_<P>_<d1>, as chains_v10); one job file per (lane, n).. Receipt: as chains_v10: the claim file job_claims/J<n>.claim (PRODUCERS <tag> <UTC time>), the a-claim <claims>/<P>_<D>_<K>.a (J<n> <lane>), the printed FILED <n> <lane> <tag> or DRY <lane> <tag> line; in the job run.log the new line DVOL STORE <PATH> names the store read. No new receipt file..

## Limits
Real days: no: the tool reads no day of data, it only writes job texts and makes one isdir check of PATH per call; the DVOL days are read later by addon_day_v3 and the reader, unchanged.. Imports: argparse,datetime,fcntl,json,os,re,sys,time. Mutation survivors: chains_v11.x__file_a__mutmut_104 // chains_v11.x__file_a__mutmut_189 // chains_v11.x_check_store__mutmut_6 // chains_v11.x_launch__mutmut_37 // chains_v11.x_launch__mutmut_62 // chains_v11.x_main__mutmut_64 // chains_v11.x_main__mutmut_98 chains_v11.x__file_a__mutmut_104: equivalent, the loop days only rise and blocked is set to the day in hand, so at the top of the loop D is never equal to blocked and D greater or equal acts as D greater // chains_v11.x_main__mutmut_98: equivalent, a.cap_mb is only read as a truth value (a.cap_mb or 3800, and the guard only if cap_mb), and None and 0 are both false

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder2, tested by tester2,
kept by the TESTLAB seat.
