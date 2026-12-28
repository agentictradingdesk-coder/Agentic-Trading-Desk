# cache_every_coin_zip: tool card (CACHE_EVERY_COIN_ZIP_V1_1)

## What it does
For one UTC day D, check that every coin of the sealed feed day D has its Binance trades zip <SYM>-trades-<YYYY-MM-DD>.zip in CACHE_TRADES, checked against Binance's .CHECKSUM, fetch the missing ones, and say per coin ok / fetched / not_published / error in OUT/CACHE_CHECK_<D>.parquet, with exit 0 complete, 3 try later, 2 refused, 1 error (ask: "## Job"; "## Output"; "Meanings decided: Exit codes").

## Command
`/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B testlab/tools/cache_every_coin_zip/src/cache_every_coin_zip.py check D --settings SETTINGS_ENV (ask Input: day as YYYYMMDD and settings, the path of feed_refill settings file, from which FEED_ROOT, CACHE_TRADES and OUT are read, no path in the code, rule R7. Run with the PYTHON of that settings file, as feed_refill runs. The fetch is the released fetch of the REFILL_LIB the design Reuses names, loaded by path with its pin 15699ac599a971e2 checked)`

## Inputs
the recorder sealed trade hours, parquet, read as stored and never cast (real sample ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261208/trade/hour=00.parquet, schema kept by the keeper in receipts/real_sample_schema.parquet; made-up tables copy it exactly): FEED_ROOT/sealed/day=<D>/trade/hour=<HH>.parquet, every hour file there, column symbol (text) only, read once. FEED_ROOT/sealed/day=<D>/SEALED_<D>23.ok, only whether it exists. CACHE_TRADES, listed once for names <SYM>-trades-<YYYY-MM-DD>.zip, and each zip of the day read in full only for its size and sha256. Network only through the released fetch, to data.binance.vision: the .CHECKSUM of every coin of the sealed day, and the zip of a coin with no zip (ruling 2). Nothing in FEED_ROOT or the cache is ever changed or deleted, a fetched zip is only added (ask Data it reads; Not its job)

## Outputs
OUT/CACHE_CHECK_<D>.parquet, one row is one coin of the sealed day D (a distinct symbol of its sealed trade hours): day (string YYYYMMDD), symbol (string), status (string: ok = its zip was in the cache before the run and the released fetch found its sha256 equal to the Binance .CHECKSUM, fetched = fetched now and its sha256 equal to the Binance .CHECKSUM, not_published = the .CHECKSUM answered 404, error = the fetch raised (a mismatch of a zip already there included: the zip is kept and its path is in the error text), the rest go on; ruling 2), zip_bytes (int64 bytes of the zip in the cache, 0 if none), sha256 (string, 64 hex of the zip in the cache, empty if none), at_utc (string, UTC time of the check, YYYY-MM-DDTHH:MM:SSZ). Written once, only on a sealed day. stdout last line: CACHE OK <D> <n coins> exit 0 when every row is ok or fetched; CACHE WAIT <D> <n not_published> exit 3; CACHE ERROR <D> <n error> exit 1 when any row is error; on a day not sealed CACHE WAIT <D> <n coins so far> exit 3 with nothing written and no network; REFUSED and the reason exit 2 with nothing written when FEED_ROOT/sealed/day=<D> is missing or the settings lack a key (ask Output, Examples 1-3, design steps 1-6, ruling 1)  Key columns: (day, symbol), one row per coin of the day. Receipt: CACHE_CHECK_<D>.parquet is the run receipt Baker reads (ask Output): day, symbol, status, zip_bytes, sha256, at_utc per coin, plus the stdout last line and the exit code. A refused run and a not-sealed run write no file, only the last line (ask Examples 2-3).

## Limits
Real days: yes: the one day D the caller names, read from the recorder sealed trade hours of D under FEED_ROOT of the settings file and the Binance trades zips of D in its CACHE_TRADES, any sealed day (ask Data it reads: days allowed any sealed day). Real sample ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261208/trade/hour=00.parquet (ask example 1, day 20261208). Imports: pyarrow,pyarrow.parquet,hashlib,importlib,${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/code/fr_l0_base.py. Mutation survivors: cache_every_coin_zip.x_write_check__mutmut_22 // cache_every_coin_zip.xǁOpenerǁ__call____mutmut_13 cache_every_coin_zip.x_write_check__mutmut_22: equivalent, the pa.array type dropped inside pa.table with a schema is cast to that schema by pyarrow // cache_every_coin_zip.xǁOpenerǁ__call____mutmut_13: equivalent, rsplit on slash without the maxsplit of 1 gives the same last part, and only the last part is taken

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder4, tested by tester4,
kept by the TESTLAB seat.
