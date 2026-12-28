# ARCHITECTURE: cache_every_coin_zip V0.1 (builder2, 2026-12-09; B8 by builder3, 2026-12-10; status: REGISTERED at B8, equal to the code)

Sources used: testlab/tools/cache_every_coin_zip/ASK.md (request, design, lab owner rulings 1-6), SCOPE.md, answers.toml, decisions.toml,
testlab/keeper/RULES.md, the released fetch LIVE_FEED_REFILL_V1_3_1 (fr_l0_base.py, feed_v16_refill.py), and the code
src/cache_every_coin_zip.py and src/settings.json as they stand at B8.

The code as built (B8). The command (answers.toml, word for word):
```
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/cache_every_coin_zip/src/cache_every_coin_zip.py check D --settings SETTINGS_ENV (ask Input: day as YYYYMMDD and settings, the path of feed_refill settings file, from which FEED_ROOT, CACHE_TRADES and OUT are read, no path in the code, rule R7. Run with the PYTHON of that settings file, as feed_refill runs. The fetch is the released fetch of the REFILL_LIB the design Reuses names, loaded by path with its pin 15699ac599a971e2 checked)
```
Every file of src/:
| file | holds |
|---|---|
| src/cache_every_coin_zip.py | the one command: every def below |
| src/settings.json | one key, refill_base: the path of the released fr_l0_base.py (placed by the lab owner, ruling 3; read by base_path) |

Every def of src/cache_every_coin_zip.py:
| def | layer | does |
|---|---|---|
| Refused | L5 | the exception for a refusal before any output (exit 2, nothing written) |
| read_settings | L1 | KEY=value lines of feed_refill's settings file to FEED_ROOT, CACHE_TRADES, OUT; refuses a missing key or unreadable file |
| check_day | L1 | refuses a day that is not a real YYYYMMDD |
| day_dir | L2 | FEED_ROOT/sealed/day=D; refuses when missing, naming the day |
| day_coins | L2 | distinct symbols of every trade/hour=HH.parquet of the day, column symbol only, one pq.ParquetDataset read |
| is_sealed | L2 | whether SEALED_D23.ok exists |
| zip_name | L2 | SYM-trades-YYYY-MM-DD.zip |
| file_sha256 | L2 | sha256 of a file in 1 MB blocks |
| load_path | L3 | loads a module from a file path; refuses when it cannot |
| base_path | L3 | reads src/settings.json key refill_base beside this file; refuses a missing file, key or path, no default (ruling 3) |
| load_fetch | L3 | loads fr_l0_base, checks REFILL_PIN and the sha16 of REFILL_LIB equal PIN, returns feed_v16_refill.fetch |
| Opener (__init__, __call__) | L3 | urllib's urlopen for the fetch; keeps the .CHECKSUM sha256 Binance sent per zip name |
| fetch_every | L3 | for every coin: the released fetch, status ok / fetched / not_published / error; one coin's error never stops the rest (ruling 2) |
| zip_facts | L3 | size and sha256 of the zip in the cache: the .CHECKSUM value for ok and fetched, hashed by file_sha256 otherwise; 0 and '' when none |
| write_check | L4 | OUT/CACHE_CHECK_D.parquet with OUT_SCHEMA |
| verdict | L4 | exit and last line on a sealed day: CACHE ERROR 1, CACHE WAIT 3, CACHE OK 0 |
| parse_args | L5 | the check subcommand: day and --settings |
| check | L5 | the whole job in order: day, settings, folders, day folder, coin list, seal check, fetch load, fetch every coin, write, verdict |
| main | L5 | runs check, turns Refused into REFUSED exit 2, prints the last line, returns the exit code |

## 1. Identity
| field | value |
|---|---|
| tool | cache_every_coin_zip (testlab/tools/cache_every_coin_zip) |
| version | V0.1 (first edition) |
| area | Live (feed side, Baker's morning step) |
| owner seat | builder2 (code to B7), builder3 (B8), tester2 (tests), keeper (steps) |
| reviewers | the keeper's independent B6 reviewer; the tester at T3 |
| status | REGISTERED at B8 |
| asked by | Baker 9 Dec 2026 11:20:36Z (ASK.md Requester); the owner's rule: all missing data is downloaded at the end of the day, before the build |
| related | after feed_refill, before feed_fill_before_build (ASK.md "Who uses it"); calls the released fetch of feed_refill V1_3_1 |

## 2. Purpose and scope
### 2.1 The question it answers
For day D: does every coin of the sealed feed day D have its Binance trades zip in CACHE_TRADES, checked against Binance's .CHECKSUM; it fetches the missing ones and says per coin ok / fetched / not_published / error (ASK.md Job).
### 2.2 What it does NOT do
| not done | done by |
|---|---|
| refill, build, fill (ASK.md Not its job) | feed_refill, the daily build, feed_fill_before_build |
| overwrite or delete a zip in the cache | nobody; a zip once there stays |
| judge a day before SEALED_D23.ok exists | it waits: CACHE WAIT, exit 3 |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Baker | morning step, the one command (7.1) | stdout last line, exit code, OUT/CACHE_CHECK_D.parquet |
### 2.4 Done means
ASK.md Accepted when: on 20261208 it gives CACHE OK 20261208 85 coins, exit 0; on the next real day it fetches what the recorder's day lacks and gives CACHE OK (rulings 4-6); feed_fill_before_build then finds every coin's zip.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test (T2 names, tests/) | where in the code |
|---|---|---|---|
| F1 | refuse, exit 2, write nothing, when FEED_ROOT/sealed/day=D is missing (Example 3), a settings key is missing, CACHE_TRADES or OUT is not a folder, or the day is not YYYYMMDD | refuse tests | read_settings, check_day, day_dir, check |
| F2 | take the coin list only from column symbol of every sealed trade hour of D | coin list tests, test_real_* | day_coins |
| F3 | without SEALED_D23.ok: CACHE WAIT D n coins so far, exit 3, no network, nothing written (ruling 1) | wait tests, test_real_* | check (seal check before load_fetch) |
| F4 | a zip in the cache before the run is ok only when the released fetch passes it against the .CHECKSUM; a mismatch is error (zip kept, its path in the error text, exit 1); a 404 .CHECKSUM is not_published; never overwritten or deleted (ruling 2) | ok tests, planted mismatch test | fetch_every |
| F5 | for every coin the released fetch is called: no zip and a path back = fetched, None = not_published, raise = error, the rest go on (ruling 2) | planted-opener tests | fetch_every, Opener |
| F6 | write OUT/CACHE_CHECK_D.parquet once on a sealed day, one row per coin, columns of 5.2 | output tests | write_check |
| F7 | last line and exit: CACHE OK 0 / CACHE WAIT 3 / CACHE ERROR 1 / REFUSED 2 | exit tests | verdict, main |
| F8 | the released fetch base comes only from src/settings.json key refill_base, pin checked; else REFUSED exit 2 (ruling 3) | refuse tests | base_path, load_fetch |
Proof state: F1-F8 proven at B7, receipt receipts/receipts.parquet (every locked test passed, keeper level 1 and real run); the tests and planted faults proven at T3, receipt receipts/receipts.parquet; the real days are still open in this file until the V1 receipts are read by the owner (ruling 6 had cleared a judge fault of the first half).
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one day, 85 coins, 0 to fetch: about 10 s plus 85 .CHECKSUM requests; limit 300 s (ASK.md Speed budget) | test_real_* time, keeper real run |
| N2 | memory peak | one symbol column of the day's hours; zips not passed by the fetch hashed in 1 MB blocks | by design (6.6) |
| N3 | disk written per run | one parquet of 85 rows (a few KB) plus fetched zips | the file |
| N4 | cores | 1 | by design |
| N5 | same output every time | rows sorted by symbol; only at_utc differs on a re-run | re-run test |
| N6 | availability | N/A: not a live service, one run per call | - |
### 3.3 Constraints
Python of feed_refill's settings (/Library/Frameworks/Python.framework/Versions/3.11/bin/python3, card command), pyarrow installed there. Network only to data.binance.vision, only through the released fetch (ASK.md Rules that apply).
### 3.4 Owner laws that apply
- "read and write as fast as possible; read the data once; fast formats only, parquet, no text" (the owner 8 Dec 06:51Z and 07:00Z, ASK.md Speed budget).
- Nothing is deleted; network only to data.binance.vision (owner's yes 20 and 22 Oct, ASK.md Rules that apply).
- Rules R3 R6 R7 R9 R12 R15 R15b of testlab/keeper/RULES.md (card rules); R13 no machine path in src (ruling 3).

## 4. Context
```
 FEED_ROOT/sealed/day=D (trade hours, SEALED_D23.ok) --+
 CACHE_TRADES (zips)  -----------------------------+   |
 data.binance.vision (.CHECKSUM, zip, via fetch) --+---+-->  [ cache_every_coin_zip ] --> OUT/CACHE_CHECK_D.parquet, last line, exit
 src/settings.json (refill_base) ------------------+                  |                --> new zips in CACHE_TRADES (added only)
                                                                      +--> read by Baker, then feed_fill_before_build
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| recorder sealed store | in | symbol column, SEALED_D23.ok | receipts/real_sample_schema.parquet (card real_sample) | FEED |
| CACHE_TRADES | in / out | zip names, bytes; new zips added | SYM-trades-YYYY-MM-DD.zip | feed_refill |
| released fetch | call | fetch(symbol, 'YYYY-MM-DD', cache_dir, opener) | feed_v16_refill.py through fr_l0_base.REFILL_LIB, pin 15699ac599a971e2 | feed_refill V1_3_1 |
| Baker | out | last line, exit, parquet | 5.2 | Baker |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| sealed trade hours | FEED_ROOT | sealed/day=D/trade/hour=HH.parquet | parquet, column symbol (string) | ~29 MB a file, one column read | folder exists, else REFUSED exit 2 | none; the recorder (or the archive tars, ruling 6) |
| day sealed marker | FEED_ROOT | sealed/day=D/SEALED_D23.ok | exists or not | 0 | os.path.exists | none; the recorder |
| cache zips | CACHE_TRADES | SYM-trades-YYYY-MM-DD.zip | zip | 20-200 MB | listed once (os.listdir in check) | fetched by this tool |
| Binance files | none (in the released fetch) | https://data.binance.vision/data/futures/um/daily/trades/SYM/... | zip + .CHECKSUM | - | fetch checks sha256 | Binance publishes about D+1 08:00Z |
| settings file | --settings | feed_refill's SETTINGS_*.env | KEY=value text | - | FEED_ROOT, CACHE_TRADES, OUT present, CACHE_TRADES and OUT folders, else REFUSED exit 2 | - |
| fetch base path | src/settings.json | key refill_base | json | one line | exists, pin checked, else REFUSED exit 2 | the lab owner places it (ruling 3) |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| CACHE_CHECK_D.parquet | OUT from the settings | parquet | day string, symbol string, status string, zip_bytes int64, sha256 string, at_utc string (OUT_SCHEMA, card output_row) | Baker |
| last line | stdout | text line | CACHE OK D n coins / CACHE WAIT D n / CACHE ERROR D n / REFUSED reason | Baker |
| error lines | stdout, before the last line | ERROR SYM zip path: reason | one per error coin | Baker |
| new zips | CACHE_TRADES | zip, as Binance publishes it | - | feed_fill_before_build |
### 5.3 Time
D is a UTC day YYYYMMDD; the Binance file name uses YYYY-MM-DD of the same day. The day's coins are the symbols in the sealed hour files under day=D as the recorder filed them; no time column is read or cast. at_utc = the UTC wall time of the check, YYYY-MM-DDTHH:MM:SSZ. Before SEALED_D23.ok the day is never judged (ASK.md Not its job). No lookahead: the tool reads only D's own files.
### 5.4 Empty values and refusals
| case | word written | never |
|---|---|---|
| no zip after the run | zip_bytes 0, sha256 '' with status not_published or error | a made-up size |
| day folder missing | REFUSED, exit 2, no file | an empty parquet |
| day not sealed | CACHE WAIT D n coins so far, exit 3, no file | a parquet of a part day |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | read_settings, check_day | the settings file, the day | FEED_ROOT, CACHE_TRADES, OUT | the only place a data path comes from (R7) |
| L2 readers | day_dir, day_coins, is_sealed, zip_name, file_sha256 | L1 paths | day folder, symbols, bool, names, sha256 | read only |
| L3 fetch | load_path, base_path, load_fetch, Opener, fetch_every, zip_facts | src/settings.json, released library by path, pin checked | status, bytes, sha256 per coin | for every coin: fetch() checks the .CHECKSUM; only adds a zip; never deletes |
| L4 writer | write_check, verdict | rows | CACHE_CHECK_D.parquet, exit and last line | written once, only on a sealed day |
| L5 entry | Refused, parse_args, check, main | arguments | last line, exit code | refuses before any output |
### 6.2 Components
```
main --> parse_args --> check --> check_day --> read_settings --> CACHE_TRADES, OUT are folders
     --> day_dir [missing: REFUSED, exit 2] --> day_coins (pq.ParquetDataset(hours).read(columns=['symbol']))
     --> is_sealed [not sealed: CACHE WAIT D n, exit 3, no network]
     --> load_fetch (base_path -> src/settings.json refill_base -> fr_l0_base; REFILL_PIN and sha16(REFILL_LIB) == PIN -> fetch)
     --> before = os.listdir(CACHE_TRADES) --> fetch_every (for every coin: fetch(sym, day, cache, Opener); zip there before = ok if it returns,
         None = not_published, raise = error) --> zip_facts (size, sha256) --> write_check --> verdict --> last line, exit
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| coin list | day_coins | symbols | sealed trade hours of D | symbol |
| status | fetch_every | word | cache listing before the run, fetch result | status |
| zip_bytes | zip_facts | bytes | the zip in the cache | zip_bytes |
| sha256 | zip_facts | 64 hex | the .CHECKSUM the fetch passed, or the zip hashed | sha256 |
### 6.4 Processes, threads and limits
One process, one thread. The fetch uses urllib's urlopen (through Opener) as the released library does; its time limit is the library's own. Speed limit 300 s per day (ASK.md).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit / word | logged where |
|---|---|---|---|
| settings key missing, CACHE_TRADES or OUT not a folder, bad day, or day folder missing | refuses before any output | 2 REFUSED reason | stdout |
| src/settings.json missing, key missing, fetch library missing or pin differs | refuses before any fetch | 2 REFUSED reason | stdout |
| day not sealed | no network, nothing written | 3 CACHE WAIT D n coins so far | stdout |
| any coin error | parquet written, the rest went on | 1 CACHE ERROR D n error | parquet, stdout ERROR lines |
| any coin not_published, none error | parquet written | 3 CACHE WAIT D n not_published | parquet, stdout |
| every coin ok or fetched | parquet written | 0 CACHE OK D n coins | parquet, stdout |
### 6.6 Speed and memory design
The day's hour files read once together, only column symbol (pq.ParquetDataset(..).read(columns=['symbol'])), distinct values kept. The cache listed once into a set. A zip the fetch passed takes its sha256 from the .CHECKSUM Opener kept, so it is not hashed a second time; other zips are hashed in 1 MB blocks. A zip already there is never downloaded again (ASK.md Kept and reused); only its .CHECKSUM is fetched and compared by the released fetch, 85 small requests a day (ruling 2).
### 6.7 Same output every time
Rows sorted by symbol. Only at_utc changes between runs; a fetched coin becomes ok on the next run, as its meaning says; a zip that fails its .CHECKSUM stays error on every run until a person removes it (ruling 2).
### 6.8 Extension
N/A: one job, one command; a new coin needs no change (the list comes from the sealed day).

## 7. Interfaces
### 7.1 The one command
The command at the top of this file (answers.toml).

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| check | the whole job of 2.1 | D (YYYYMMDD), --settings (path of feed_refill's settings file) | OUT/CACHE_CHECK_D.parquet, new zips | 0 / 1 / 2 / 3 |
### 7.2 Files and APIs other tools read
CACHE_CHECK_D.parquet, schema of 5.2; a change is a new version of this tool.
### 7.3 TOOL.json
N/A in the test lab: the card (testlab/k page) holds command, input and output.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | 3.11 (card command) | the card's command | PSF |
| pyarrow, pyarrow.parquet | as installed | card imports (B4) | Apache 2.0 |
| hashlib, importlib.util | standard library | card imports | PSF |
| argparse, datetime, io, json, os, re, sys, urllib.request | standard library | used by the code | PSF |
| fr_l0_base.py, feed_v16_refill.py | LIVE_FEED_REFILL_V1_3_1 | card imports; path from src/settings.json; PIN 15699ac599a971e2 | lab |
### 8.2 Code rules
No machine path in code (R7, R13: data paths from the settings or the arguments, the fetch base from src/settings.json, ruling 3); run with -B; pyright and ruff clean (keeper level 1); every B4 import used; no coin name in src.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none | the fetch is loaded by path from the release, not copied | code | PIN 15699ac599a971e2 checked at load | no |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/cache_every_coin_zip/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/cache_every_coin_zip.py     the one command
  src/settings.json               refill_base (lab owner, ruling 3)
  tests/                          the tester's locked tests
  judge/                          the tester's real-days recount
  receipts/                       the keeper's receipts and real sample
```
### 9.2 Outside the home
| what | where |
|---|---|
| CACHE_CHECK_D.parquet | OUT from the settings |
| fetched zips | CACHE_TRADES from the settings |

## 10. Settings
| key | file | meaning | example | required |
|---|---|---|---|---|
| FEED_ROOT | --settings | the recorder's feed root holding sealed/ | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2 | yes |
| CACHE_TRADES | --settings | the Binance trades zip cache | /Volumes/SEAGATE8/volat_archive/binance_vision_trades_um | yes |
| OUT | --settings | where CACHE_CHECK_D.parquet goes | from SETTINGS_MAC_MINI.env | yes |
| refill_base | src/settings.json | the released fr_l0_base.py | ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/code/fr_l0_base.py | yes |
The --settings file is read as KEY=value text, nothing executed; other keys of feed_refill's file are ignored.

## 11. Running it on the Mac
### 11.1 Runner job
N/A in the test lab: Baker runs the one command in its morning step (ASK.md Who uses it).
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2 (tests/, locked); every one passed at B7, receipt receipts/receipts.parquet.
### 12.2 Proof of meaning
ASK.md Generic: a copy of real sealed hours with a scratch cache and a planted opener (one 200 with a right checksum, one 404) gives fetched and not_published, exit 3; Example 1 recount: 85 coins, 85 zips, CACHE OK. The real-days halves (judge/recount_real.py first and second, 20261208 // 20261209) are still open here: ruling 6 cleared the first half's judge fault and had the judge rerun.
### 12.3 Guards
| guard | how |
|---|---|
| paths | keeper R7 and R13 scan of src |
| type check | pyright in testlab/k check |
| real data | test_real_* (REAL GATE) |
| mutants | keeper mutant run; 2 survivors named equivalent in the card |
| nothing deleted | test: listing before and after |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The keeper's real run times one sealed day against N1.

## 13. Release and install
N/A at this stage: the test lab keeper's B8 registers the tool; release to volat_release is the owner's.

## 14. Operations
### 14.1 Watching it
Baker reads the last line and exit code each morning.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| day not sealed | CACHE WAIT, exit 3 | nothing | run later |
| Binance not published | CACHE WAIT D n, exit 3 | parquet with not_published | run later |
| checksum mismatch or network error | CACHE ERROR, exit 1, ERROR lines | parquet with error rows | Baker looks; see 19 |
| settings, src/settings.json or day missing | REFUSED, exit 2 | nothing | fix the call or the file |
| day moved to the archive | REFUSED, exit 2, naming the day | nothing | extract the day's trade hours to a FEED_ROOT (ruling 6) |
### 14.3 Runbook
Normal run and re-run: the command of 7.1 with the day. A re-run is safe: zips already there are checked again against their .CHECKSUM, never downloaded again. An error row naming a zip path: Baker removes that zip by hand, then re-runs.

## 15. Safety
Never deletes or overwrites a zip (the released fetch writes name.part then renames, only when the zip is absent). Writes only OUT and new zips. Network only to data.binance.vision.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, design and rulings 1-6 |
| SCOPE.md | what it is and is not (B1) |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract (B5) and design decisions |

## 17. Decisions
| id | decision | options | why | consequence | source |
|---|---|---|---|---|---|
| D1 | coin list from the sealed day | cache union / sealed day | ruling 2 point 1 | a coin added or dropped is followed | decisions.toml 1 |
| D2 | order refuse, coin list, seal check; WAIT n = coins so far | n = 0 / coins so far | ruling 2 point 2 (ruling 1 unchanged) | example 2 gives 85 | decisions.toml 2 |
| D3 | ok = zip there before the run AND it passes the .CHECKSUM; fetch called for every coin; mismatch = error, zip kept | ok = there / checked / delete wrong zip | ruling 2 point 3 | a wrong zip is never ok; nothing deleted | decisions.toml 3 |
| D4 | fetched / not_published / error from the released fetch | own fetch / released | ruling 2 point 4 | one checksum rule | decisions.toml 4 |
| D5 | exits 0 / 1 / 3 / 2 | - | ruling 2 point 5 | Baker's step reads them | decisions.toml 5 |
| D6 | the fetch base path from src/settings.json, pin kept in code | path in src / new argument / settings.json | ruling 3 | R13 clean, command unchanged | ruling 3 |

## 18. Words used
| word | means |
|---|---|
| sealed day | FEED_ROOT/sealed/day=D exists |
| sealed (fully) | SEALED_D23.ok exists |
| coin | a distinct symbol of the sealed trade hours of D |
| ok / fetched / not_published / error | ASK.md Output status column |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| the released fetch renames the downloaded zip into the cache before the checksum check (feed_v16_refill.py fetch, lines 82-93); closed by ruling 2: every run checks every zip, so that zip is error until a person removes it | risk, closed | ruling 2, 9 Dec 11:34Z | lab owner |
| decisions.toml sources | question, closed | ruling 2 is the source of all five | lab owner |
| the B4 list names fr_l0_base.py; the code loads it by the path in src/settings.json and takes fetch from its REFILL_LIB (feed_v16_refill.py) | closed at B7 | ruling 3 | lab owner, builder2 |
| a sealed day leaves the Mac's store once the next day is built, so a later run on it is REFUSED; the judge extracts it from the archive tars | still open for Baker's runs | ruling 6 | lab owner |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test that passed (T2, B7; receipt receipts/receipts.parquet)
- [x] Guards of 12.3 pass; mutants caught or named (T3; receipt receipts/receipts.parquet)
- [ ] Real-days halves (V1): still open in this file
- [ ] Performance within N1: still open in this file (keeper real run)
- [x] Docs of section 16 up to date
