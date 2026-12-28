#!/usr/bin/env python3
"""addon_day_v3.py (LAYERS, 22 Oct 2026; the owner 09:37/09:38 Berlin: the daily build, every day at the end of the day) = addon_day_v2.py b7d775f636f8ba3e
(team/LAYERS/scripts/producers_v1) with ONE change: LAST_OK, the last day the guard lets through, is the day before today (UTC) when the
module loads, in place of the fixed 20261019 (edit 35), and CLOSED from the day after LAST_OK (v2: from 20261020): a day can be built once
it is over, never today or a later day. v2's docstring follows.
addon_day_v2.py (LAYERS, 21 Oct 2026, PAPER F258) = team/PRODUCERS/code/addon_day_v1.py 31922d4d5b08e789 (EDGE1, edit 36b r5) with ONE
change, THE SPLIT BASE DAY: v1 asks lab_days for a part named BASE (year(), _market()); the year days from 20 Jul 2026 hold BASE.<G>
parts (ARCH 14.16 rev 22, the direct days), so v1 refuses them (J36440, J36441: "has no BASE part that day"). v2 asks lab3.parts.part_of
for the part of the group's codes that day (BASE.<G> on a split day, else BASE; a day holding both is refused by name), the ONE ROUTE
its reads (addon_days_v1 through lab3.days) already follow. HERE is v1's folder (team/PRODUCERS/code), so every default and sibling
import is v1's. v1's docstring follows.
addon_day_v1.py (EDGE1, edition 1 edit 36b r5 by EDGE1, 20 Oct 2026 (edit 36b, EDGE1, PINS only: prod_reader_book_ticker_v3 is pinned to edit 3 ab867eaf OR edit 4 5fbd995a (S6: the file inflated once, its line count on the same pass, J32066); prod_reader_book_snapshot_25_v5 is pinned to edition 5 7677e065 OR its edit 2 598c9786 (edit 1: the level members hashed into content, not kept, 0.56 to 0.60 GB less a coin, J31871; edit 2: the row rules in C, snaprules_v1, J32060, J32061), so a part started on edition 5 that checks its pins after edit 1 lands is not refused; the tuple goes back to one pin at e40) (edit 36c, EDGE1, J32142: phase B never runs again a group already sealed that day: a rerun of a day for one group (an accepted raw check, a refill) ran every group, the built ones were refused on their own CARRY and their MANIFEST and SEAL set aside; r3: stage b keeps D's temp when other groups wrote D but a group refused by its raw check (on D or earlier, still in FAILED.json) did not, so once accepted it is built from the temp without a refill (COMBO4 0612..0624 were cleared); (edit 36a, EDGE1, LAB1 15:16:54Z 'S3 lands now': PINS only: prod_reader_book_ticker_v3 is pinned to edit 2 6e113750 OR edit 3 ab867eaf (S3: the judge's decimals once a distinct value; arrays equal on 0312 to 0314, J29841, LAB4 PASS 15:08:34Z); check_pins takes a pin or a tuple of pins, because a part checks its pins on the files on disk after its raw copy: a part started on edit 2's pin that checks after edit 3 lands was refused, and its PART.json failed the day for every group; the tuple goes back to one pin at the next landing (e39); tests test_addon_day_pins_v1 Q1 to Q4) (edit 36, EDGE1, 6.9, J27587 COST 9.33 GB: the X1 writer is x1_lab_v2 and the row mapping x1_part_v4: each code's rows are handed to lab3.write one coin at a time from the day's columns (LazyRows), the tail found with integer keys, the part's coins by lab3.parts.part_coins (LAB2 item 1), an existing tail of the same sha16 accepted on a rerun (LAB2 item 2); the same bytes as edit 35 (test_x1_lab_v2); phase B frees the partials, the producer's arrays and the day table before lab3.write (memory)) (edit 35, EDGE1, kanban 6.9, LAB1 11:39:11Z, the owner 13:38 Berlin 'write the ONE format directly, no Parquet': --lab-out <root> (with --lab-days): each producer-day is written as the lab_days part X1.<G> in <root> through x1_lab_v1.write_group_lab (lab3.write, the row mapping x1_part_v3.rows_of_table, the same table and cols_sha16 as addon_write_v1), NO X1 Parquet; D-1's rows for C1's first hour are D-1's TAIL (each name and coin's rows at its last as_of), handed in memory or read from D-1's tail file named in D-1's manifest; B's first day 20250910 is no_prev; manifest, SEAL, CARRY, stats, fit, rawcheck and tail stay in --x1; x1_today (NEEDS addon_today) reads D's X1.<g> part from <root> through addon_days; a day is built when its SEAL is there; PINS and CORE add x1_lab_v1 and x1_part_v3 (numpy row columns: memory); O1 lifted (the owner 13:55 Berlin): the guard takes 20250909 to 20261019, no closed period (the research refusals bind strategy research only); a D-1 made as Parquet (RUN6's 0309) gives its tail from its Parquet, checked by sha16 (O2); tests test_x1_lab_v1 (the part = x1_part of the old Parquet, byte for byte)) (edit 34, EDGE1, kanban 6.9 (b), ARCH 14.7: --lab-days <root> [--lab3-code <dir>]: the B grids, their history and the X1 history read from lab_days through addon_days_v1 (the one adapter; lab3.days purpose 'build') in place of the B and X1 Parquet days, picked ONCE for the pass (_inputs: _FileInputs or _DaysInputs, the same dicts), so _inp_common keeps one loop; x1_today, the CARRY, stats and fit stay on the pass's own X1 files (--x1); a lab_days day with no BASE part is refused by name unless it is the job's first-carry day before B's first day (its empty grids, MARKET rows from the next BASE day, as the files give); a history day (year_hist, x1 history) on or after B's first day that lab_days never built is refused by name as a gap, never read as a missing day (FINDING J27551, J27553: RETX on 20251012 lost 3 of 4 history days that lab_days had not built; addon_days r6 built_from); a B group the BASE part does not hold is refused (the files gave empty grids); --b and --lab-days together, or neither, refused; lab3 is loaded only from --lab3-code (default team/LAB3/code beside this home), last on the path, and refused when another lab3 loads; the manifest's code list adds addon_days_v1 and every lab3 module loaded (lab3 is LAB3's home with its own BASELINE: recorded, not pinned); PINS and CORE add addon_days_v1; tests test_addon_day_lab_days_v1 L1 to L10 (planted producer TSY: its outputs are its inputs)) (edit 33, EDGE1, kanban P2: PINS only: addon_inputs_v1 61105425edae6034 names the aggTrades reader edition 3 (prod_reader_agg_trades_v3 74eb54541a291cb4 = v2 + the roots, a store of several folders in order, VOLAT_AGGTRADES=<root 1>:<root 2>; PASS EDGE2 07:56:20Z, BED 08:47:20Z) and its pin; no line of the pass changes) (edit 32, EDGE1, the 14 Nov find: --stage b joins D+1 ahead while D is written; when D's group then failed, D+1 was skipped (its group failed) but still listed as built and its temp folder cleared, so its parts had to run again (J25161, 15 Nov): a day of which NO group was written in the job (every unwritten group failed, there or on an earlier day) keeps its temp folder and is not listed as built, as edit 29 keeps a day passed by; a day with a group written is cleared and listed as before (the edit 30 suite's S5)) (edit 31, EDGE1, LAB1 00:36:58Z: a day refused ONLY by marked UNKNOWN minutes is accepted once EDGE1 posts its coin-minutes and EDGE2 looks again: a raw check refusal is let through for a group-day that <tmp>/ACCEPT_RAW.json names as "<D>:<GROUP>" with the sha16 of exactly the refused RAWCHECK text read by the leads (any other text is refused as before), an 'accepted' row with that sha16 and the ruling added to its RAWCHECK, which the day's manifest and seal name; --stage b keeps the temp folder of a day its raw check refused (once accepted, stage b alone builds it, no part again) and no longer lists among the built days a day whose group failed in that job) (edit 30, EDGE1: PINS only: addon_inputs_v1 now names the aggTrades reader edition 2 (prod_reader_agg_trades_v2 01c3a5424829dbcc, exact E-notation quantities; S10 left-outs, J23886), its new sha16 and v2's pin; no line of the pass changes) (edit 29, EDGE1, the FLOWX stop of 16:38:41Z: --stage b passes by a day whose only unwritten groups are failed ones and NEVER clears its temp folder, where parts may still be writing; a day is cleared only when every group is written (skip) or after its own phase B, as before; edit 28, SPEED: PINS only: addon_inputs_v1 d1b9cc8a972edbdf (READERS book_snapshot_25 = prod_reader_book_snapshot_25_v5) and prod_reader_book_snapshot_25_v5 7677e065da29f18e (v4 + edition 1's row rules on 4 level arrays, equal on 4 real coins J18342); edit 27, SPEED card SPEED-1MIN: PINS only: addon_inputs_v1 9d8cb77d (its READERS name prod_reader_book_snapshot_25_v4 for book_snapshot_25) and prod_reader_book_snapshot_25_v4 3333fe29 (edition 2 + a C number parser, equal on 16 real coins J18236, J18237); edit 26: the history of a year group (year_hist, the window_days before D) is read only when a producer that needs the group reads year_hist (its own source, or a module it imports from its own folder, names 'year_hist'); BOOKX and COST name the D1, D4, D2, C12 groups only for their raw checks of D (inp['year']) and never read their history, which was 20 of a part's 27 s of inputs and about 10 GB read per part (J17534, the owner 09:31 Berlin: speed it up); the days read (the longest window_days) and the names (every producer's) are as before, so a reader of year_hist gets the same arrays; edit 25: --b-max-days N (default 2): a stage b job builds at most N days and ends, so it stays under the 5-minute law (J16918 ran 12 min building 9 days); edit 24: stage b joins the parts of D+1 on a second thread while D is written (the owner 07:3x Berlin: load the next day while writing); --b-serial keeps one step at a time; edit 23: phase A (the parts) no longer reads the earlier X1 days of NEEDS addon: only phase B uses them (COST tables, VOLX fit, in stage b, in day order); a part running ahead read a day stage b was writing (J16733, 29 Sep part 7: COST of 22 Sep, parquet there, manifest not yet); edit 22: phase B of a day runs its groups in threads, each with its own copy of the shared inputs, when no group reads another group's D (NEEDS addon_today); --b-serial keeps one after another (the owner 07:2x Berlin: a day in 1 minute); edit 21: --stage raw --day D copies D's raw for every part of its plan ahead of the parts, in a light job, so no part waits on its copy (the owner 06:48 Berlin); edit 20: the liquidations store is the archive itself (BED L1: reader v7 reads D's trades and D-3 to D+3's USDC files), not copied; edit 19: a first-carry day after 10 Sep 2025 is not refused for its missing D-1 (T3MAR J16293); edit 18: --part-gb, more parts on a heavy day; edit 17: PINS addon_inputs_v1 73fa9847215929b5 (only rows on the asked grid: METRIC_AUDIT2 FIX 22:16:38Z); edit 16: the raw copy takes the coins' Binance symbols from the roster (RUN2 J16135: SHIB, PEPE, BONK are 1000...USDT and were not copied); edit 15: PINS trades_v2 edit 1 e929394e (its float check before del parts, 16/16 J16132); NEEDS addon_today, contract edition 8: D's grid of another group in phase B, the source group run first; edit 14: each producer's year_hist cut to its own window_days (J16112: POSX 30 days got VOLX's 36); PINS trades_v2 edit 1 b3eca0d7 (EDGE2 F1, F4); edit 13: PINS hl_derivative_ticker v1 34d0d2cc, which POSX imports (J16111 stopped on it); edit 12: PINS book_ticker v3 edit 2 6e113750 (EDGE2 FASTREADERS F1); edit 11, EDGE2 REVIEW_LEAD_EDGE2_ONECMD_ADDON_V1 bebf8c22: O1 a carry group's unbuilt D-1 refused, O2 PINS for every module loaded, O4 a fit known at its inputs' latest known_at, O5 a failed group-day's files moved to X1/_failed; edit 10: packs kept in memory where the reader allows (book_ticker v3 edit 1), --disk-packs to write them; edit 9: --stage plan, a, b: a day split by coin across runner jobs, joined in order (the 5-minute job law); edit 8: chunks joined BY KEY NAME, contract edition 7: 'coin.<COIN>.*' a coin's own, 'all.*' the same in every chunk, else [chunk coins x ...]; edit 7: the bench's peak_mb column after every step; edit 6: per-chunk calls only for a producer declaring NEEDS['chunk'] = True, the others one call with every coin in a second pass; edit 5 from RUN1c job 16089: inp['coins'] in phase A is the chunk, the first-carry day's empty grids have MARKET rows where the next B day has them, --chunk 0 = one call; edit 4 from RUN1b job 16087: the chunks' partials joined by join_chunks (a key one chunk gives kept, the same array in every chunk kept once, else [chunk coins x ...] joined on axis 0, else refused), a partial that is no numpy array refused by name; edit 3 from RUN1 job 16082: phase A per chunk of coins joined on axis 0 (--chunk), the year and x1 grids cut to the chunk, no B day gives empty grids, raw only for --coins; edit 1: --coins, default stores; edit 0 ad1f87a138ae6494); MX6; DRAFT for EDGE2's review; machinery: every run with the owner's go; wired into the
one command as run_day's add-on cut once reviewed). PAPER F258.
THE ADD-ON PASS OF THE ONE COMMAND (ADDON_ARCHITECTURE_V4 sections 4, 6, 7, 9; PRODUCER_BUILD_WORKPACKAGE_V1; contract addon_contract_v1 ed5):
  python3 addon_day_v1.py --from D1 --to D2 --producers <prod_X_v1.py,...> --x1 <X1 root> --raw <add-on raw root on the WDBLACK>
      --tardis <archive> --rosters <roster dir> (--b <B root> | --lab-days <lab_days root> [--lab3-code <LAB3 code dir>])
      --tmp <work folder on the WDBLACK> [--workers N] [--ahead 3]
      [--arrow-threads K] [--first-carry-day D0] [--no-write] [--stores stream=path,...] [--coins BTC,DOGE,CRV]
  --coins keeps only those roster coins (a small sample: RUN1); without it every coin of D's roster. A stream with no store given reads
  through its reader's own default store (aggTrades, Binance metrics, DVOL: their exact archive paths on the Expansion).
THE DATA FLOW (the owner: 3 days of data on the WDBLACK, used, then cleared, all in parallel):
  a RAW thread prepares the days ahead in order (addon_raw_v1.prepare: D's Tardis files of the streams the producers name, copied to
  --raw), at most --ahead days before the oldest day not yet released; aggTrades months are split once per coin-month into the packs
  folder before their first day (the agg_trades reader's split_month; edition 2 since edit 30).
  PHASE A (days in parallel, --workers processes; numpy single-threaded, pyarrow's pools at --arrow-threads): per day, the readers'
  packs into <tmp>/day=<D>/packs (each stream read once, shared by every producer), the year grids from B (addon_inputs_v1), every
  producer's phase_a(D, coins, inp) -> partials saved as <tmp>/day=<D>/partials_<GROUP>.npz (numpy arrays only); the day's raw copies
  are released (addon_raw_v1.release: deleted under rule B6 or moved) as soon as its phase A ends.
  PHASE B (day after day, in this process): per producer, carry_in (D-1's CARRY through D-1's MANIFEST_X1, or the job's own carry of
  the first-carry day), fit (stats of the days before D), phase_b(D, coins, partials, carry_in, inp without packs) -> (names,
  carry_out), stats, raw_checks; the CARRY, stats and raw-check files saved; write_group(..., extras) (refuses on any contract break;
  a raw check with refuse True refuses the group-day); the seal; then <tmp>/day=<D> is cleared (packs are derived: the owner's 'We can
  delete them', pack_roll_year_v1's rule). A failed group-day stops the group's later days (their CARRY would be missing), says why
  and goes on with the other groups.
  THE FIRST-CARRY DAY (--first-carry-day, 20250909 for B's 10 Sep 2025): its phase A and B run, only its carry_out is kept (nothing
  written: contract C4).
THE GUARD: every day in [20250909, 20260309] (B and its first-carry day); never JUL_UNSEEN (20260706 to 20260719), FINAL_BLOCK (20260920 to
20261007) or from 20260801 (refused before anything).
THE BENCH: one line per (day, phase, group): seconds, rows, the process's peak RSS after the step (edit 7: the step where it jumps holds the memory); ADDON_BENCH_<D1>_<D2>.tsv in --tmp.
"""
import argparse, datetime, hashlib, importlib.util, json, os, resource, shutil, sys, threading, time, traceback
import numpy as np
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'PRODUCERS', 'code'))   # v2: v1's folder
for _p in (HERE, os.path.join(HERE, 'readers')):   # v2: the siblings import as from v1's own folder
    if _p not in sys.path:
        sys.path.insert(0, _p)
FIRST_OK = '20250909'                                      # edit 35
LAST_OK = (__import__('datetime').datetime.now(__import__('datetime').timezone.utc).date() - __import__('datetime').timedelta(days=1)).strftime('%Y%m%d')   # v3: the day before today (UTC), never a fixed day (the owner 09:37 Berlin 22 Oct: the daily build)
B_FIRST = '20250910'                                       # B's first day: a carry group's D-1 from here on must be built (EDGE2 O1)
# EDGE2 ONECMD O2: every module the pass loads, pinned by sha16; another file STOPS with its name (the producers are recorded in each
# manifest's code list, not pinned: they are the builders' files). Change a module = change its pin here = a new edition of this file.
PINS = {
    'addon_inputs_v1': '61105425edae6034', 'addon_write_v1': '664f7cecd6108962', 'l0b_seal_v2': '6997a677d7e196f2',
    'addon_contract_v1': '13f584a326b5138b', 'addon_grid_v3': '74cc95a56777a95a', 'addon_raw_v1': '116a641fc6f92f81',
    'paths_v1': 'e76599a8904cc60c',
    'prod_reader_book_ticker_v3': ('ab867eafee4553eb', '5fbd995a7e60f155'),   # edit 36b: edit 3 or edit 4 (S6: one inflate), while edit 4 lands (36a: edit 2 or 3)
    'prod_reader_book_ticker_v2': '188dc357dba91bd1',
    'prod_reader_book_snapshot_25_v5': ('7677e065da29f18e', '598c9786b88f3e2a'),   # edit 36b: edition 5 or its edit 2 (members hashed, rules in C), while edit 2 lands   # SPEED edit 28: v5 = v4 + the row rules on level arrays (it pins v4)
    'prod_reader_book_snapshot_25_v4': '3333fe29119bfa0e',   # SPEED edit 27: v4 = v2 + the C number parser (it pins v2, v1, the .c and the .dylib)
    'prod_reader_book_snapshot_25_v2': '08751c131f72654d', 'prod_reader_book_snapshot_25_v1': 'dc08ebf5b8795e5b',
    'prod_reader_trades_v2': 'e929394efed8e7a7', 'prod_reader_liquidations_v7': '7b8d28b2543fe3cf',
    'prod_reader_derivative_ticker_v2': 'eff8ca4dd522a81c', 'prod_reader_hl_derivative_ticker_v3': '955f16fae9d768ca',
    'prod_reader_hl_derivative_ticker_v1': '34d0d2cc7ddbcab5',                 # POSX imports v1 by name (J16111)
    'prod_reader_agg_trades_v1': 'c6b21eb11e258a5f', 'prod_reader_agg_trades_v2': '01c3a5424829dbcc',   # edit 30: v2 = v1 + the E rule (it pins v1)
    'prod_reader_agg_trades_v3': '74eb54541a291cb4',   # edit 33: v3 = v2 + the roots (it pins v2)
    'prod_reader_deribit_dvol_v1': '363a836292758985',
    'prod_reader_binance_metrics_v1': '4d7110a73635f1a5',
    'addon_days_v1': 'a18e657540206999',   # edit 34: the one adapter lab_days -> the producers' input grids (lab3.days: recorded, not pinned)
    'x1_lab_v1': '64f3e2b0a47dfbc9', 'x1_part_v3': '4e77bf80773486f4',   # edit 35: X1 straight into lab_days (x1_lab_v1 writes, x1_part_v3 maps the rows)
    'x1_lab_v2': 'e68e9f8369bd02f9', 'x1_part_v4': '588962633e7a85cd',   # edit 36: one coin's rows at a time (memory)
}
CORE = ('addon_inputs_v1', 'addon_write_v1', 'l0b_seal_v2', 'addon_contract_v1', 'addon_grid_v3', 'addon_raw_v1', 'addon_days_v1', 'x1_lab_v2', 'x1_part_v4')


def check_pins(mods, cfg):
    """every core module, the reader of every stream the producers name, and any other reader or paths module loaded, against PINS;
    --pins-off only for a test whose X1 is under the temp folder"""
    if cfg.get('pins_off'):
        tmp = os.path.realpath(__import__('tempfile').gettempdir())
        if not os.path.realpath(cfg['x1']).startswith(tmp + os.sep):
            raise Refused('--pins-off is for tests only: the X1 root %s is not under %s' % (cfg['x1'], tmp))
        return []
    import addon_inputs_v1 as I
    names = list(CORE) + [I.READERS[s][0] for s in _streams(mods) if s in I.READERS]
    for n in names:
        importlib.import_module(n)
    names += [n for n in list(sys.modules) if (n.startswith('prod_reader_') or n == 'paths_v1') and n not in names]
    out = []
    for n in names:
        f = getattr(sys.modules.get(n), '__file__', None)
        if not f:
            continue
        h = sha16(f)
        if n not in PINS:
            raise Refused('%s (%s, %s) has no pin in addon_day_v1 PINS: STOP' % (n, f, h))
        want = PINS[n] if isinstance(PINS[n], tuple) else (PINS[n],)    # edit 36a: a pin, or a tuple of pins while a reader lands
        if h not in want:
            raise Refused('%s is %s, pinned %s (%s): STOP' % (n, h, ' or '.join(want), f))
        out.append((n, h))
    return out
CLOSED = (((__import__('datetime').datetime.strptime(LAST_OK, '%Y%m%d') + __import__('datetime').timedelta(days=1)).strftime('%Y%m%d'), '99991231'),)   # v3: from the day after LAST_OK (v2: from 20261020, when no later day existed)


class Refused(Exception):
    pass


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def days_of(a, b):
    out, d = [], a
    while d <= b:
        out.append(d); d = shift(d, 1)
    return out


def guard(days):
    for D in days:
        if not (len(D) == 8 and D.isdigit()):
            raise Refused('%r is not a day YYYYMMDD' % D)
        if not (FIRST_OK <= D <= LAST_OK):
            raise Refused('%s is outside B and its first-carry day (%s to %s): refused before anything' % (D, FIRST_OK, LAST_OK))
        for lo, hi in CLOSED:
            if lo <= D <= hi:
                raise Refused('%s is in a closed period (%s to %s): refused before anything' % (D, lo, hi))


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def load_module(path, name=None):
    d = os.path.dirname(os.path.abspath(path))
    if d not in sys.path:
        sys.path.insert(0, d)                               # a producer's own folder (its helpers: COST imports prod_BOOKX_v1)
    sp = importlib.util.spec_from_file_location(name or os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


def _env_threads(k):
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    try:
        import pyarrow as pa
        pa.set_cpu_count(max(1, k)); pa.set_io_thread_count(max(1, k))
    except Exception:
        pass


def _paths(cfg):
    for p in cfg['code_dirs']:
        if p not in sys.path:
            sys.path.insert(0, p)
    if cfg.get('lab_days') and cfg['lab3_code'] not in sys.path:      # edit 34: last, so it can only add the lab3 package
        sys.path.append(cfg['lab3_code'])


def _streams(mods):
    s = set()
    for m in mods:
        s |= set(m.NEEDS.get('readers', {}))
    return sorted(s)


def _year_needs(mods):
    yr = {}
    for m in mods:
        for g, names in m.NEEDS.get('year', {}).items():
            yr.setdefault(g, set()).update(names)
    return {g: sorted(v) for g, v in yr.items()}


def _market_names(b_root, D, group, names, look=3):
    """the names that have MARKET rows in the next B day of the group (the first-carry day has no B: its empty grids get the same
    rows as a real day, roster then MARKET, edit 5 from RUN1c job 16089)"""
    import pyarrow.parquet as pq
    d = D
    for _ in range(look):
        d = (datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) + datetime.timedelta(days=1)).strftime('%Y%m%d')
        f = os.path.join(b_root, 'day=%s' % d, '%s.parquet' % group)
        if os.path.isfile(f):
            t = pq.read_table(f, columns=['name', 'coin'], filters=[('name', 'in', list(names)), ('coin', '==', 'MARKET')])
            return set(t.column('name').to_pylist())
    return set()


def _empty_grids(names, coins, grid, market=()):
    import numpy as np
    import addon_contract_v1 as C
    P = C.POINTS[grid]
    out = {}
    for s in names:
        rows = list(coins) + (['MARKET'] if s in market else []); R = len(rows)
        out[s] = dict(value=np.full((R, P), np.nan), empty=np.zeros((R, P), np.int8), reasons=[], stale=np.zeros((R, P), np.int8),
                      known_at=np.full((R, P), -1, np.int64), has=np.zeros((R, P), bool), rows=rows, tie=np.zeros((R, P), bool), missing=True)
    return out


def _same(a, b):
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    return bool(np.array_equal(a, b, equal_nan=True)) if a.dtype.kind in 'fc' else bool(np.array_equal(a, b))


def drop_left_coins(tail, coins, say=None, G='', D=''):
    """D-1's tail without the coins that are not on D's roster (MARKET kept): lab3's writer refuses rows of a coin not in the day
    (20261102: BONK, OP left the roster, every X1 group refused, J48589). A coin's carried rows end the day it leaves; nothing else changes."""
    if tail is None:
        return None
    import numpy as np
    keep = np.isin(np.asarray(tail['coin']).astype(str), list(coins) + ['MARKET'])
    if keep.all():
        return tail
    if say:
        say('LEFT %s %s: D-1 tail rows of %s dropped (not on the roster of D)' % (G, D, ', '.join(sorted(set(np.asarray(tail['coin'])[~keep].astype(str).tolist())))))
    return {k: np.asarray(v)[keep] for k, v in tail.items()}


def join_chunks(parts, lens, coins=None):
    """the chunks' partials joined into one dict, BY KEY NAME (edit 8, contract edition 7: a shape rule alone cannot tell a coin row from
    a day-wide array when a chunk holds one coin, e.g. two coins with the same all-empty row): 'coin.<COIN>.*' is that coin's own (one
    chunk only, and the coin must be in it); 'all.*' is the same in every chunk (kept once; refused when they differ); every other key is
    [chunk coins x ...] (shape[0] = the chunk's coins), joined along axis 0 in chunk order. One chunk: the partials as they are."""
    if len(parts) == 1:
        return dict(parts[0])
    out = {}
    keys = {}
    for p in parts:
        for k in p:
            keys.setdefault(k, None)
    for k in keys:
        have = [(p[k], n, i) for i, (p, n) in enumerate(zip(parts, lens)) if k in p]
        if k.startswith('coin.'):
            c = k.split('.')[1]
            if len(have) != 1 or (coins is not None and c not in coins[have[0][2]]):
                raise ValueError("partials['%s']: a coin's own key comes from the one chunk that holds the coin (%d chunks give it)" % (k, len(have)))
            out[k] = have[0][0]
        elif k.startswith('all.'):
            if len(have) != len(parts) or not all(_same(have[0][0], a) for a, n, i in have[1:]):
                raise ValueError("partials['%s']: an 'all.' key is the same array in every chunk" % k)
            out[k] = have[0][0]
        else:
            if len(have) != len(parts) or not all(a.ndim >= 1 and a.shape[0] == n for a, n, i in have):
                raise ValueError("partials['%s'] is not [chunk coins x ...] in every chunk (shapes %s for chunks of %s): name a coin's own key "
                                 "'coin.<COIN>.x' and a day-wide one 'all.x'" % (k, [a.shape for a, n, i in have][:4], list(lens)[:4]))
            out[k] = np.concatenate([a for a, n, i in have], axis=0)
    return out


def _slice_rows(grids, idx, coins_chunk):
    """year or x1 grids cut to a chunk's coin rows (MARKET kept last when the name has it); a leading day axis kept"""
    out = {}
    for s, o in grids.items():
        if not isinstance(o, dict) or 'rows' not in o:
            out[s] = o; continue
        rows = o['rows']
        keep = list(idx) + ([rows.index('MARKET')] if 'MARKET' in rows else [])
        ax = 1 if o['value'].ndim == 3 else 0
        n = dict(o)
        for k in ('value', 'empty', 'stale', 'known_at', 'has', 'tie', 'value_txt'):
            if k in o:
                n[k] = np.take(o[k], keep, axis=ax)
        n['rows'] = list(coins_chunk) + (['MARKET'] if 'MARKET' in rows else [])
        out[s] = n
    return out


def _reads_hist(m):
    """edit 26: True when the producer may read inp['year_hist']: its own source, or the source of a module it imports from its own
    folder (COST imports prod_BOOKX_v1), names 'year_hist'; True as well when a source cannot be read (as before edit 26)"""
    srcs = [getattr(m, '__file__', None)]
    here = os.path.dirname(os.path.abspath(srcs[0])) if srcs[0] else None
    for v in list(vars(m).values()):
        f = getattr(v, '__file__', None) if isinstance(v, type(os)) else None
        if f and here and os.path.dirname(os.path.abspath(f)) == here:
            srcs.append(f)
    for f in srcs:
        try:
            if 'year_hist' in open(f).read():
                return True
        except (TypeError, OSError):
            return True
    return False


def _lab_days_modules(cfg):
    """edit 34: addon_days_v1 (beside this file) and lab3.days, which must come from --lab3-code (never another lab3 on the path)"""
    import addon_days_v1 as AD
    from lab3 import days as DY
    want = os.path.realpath(cfg['lab3_code'])
    if not os.path.realpath(DY.__file__).startswith(want + os.sep):
        raise Refused('lab3.days loaded from %s, not from --lab3-code %s: STOP' % (DY.__file__, want))
    return AD, DY


class _FileInputs:
    """the B grids, their history and the X1 history from the Parquet days (--b, --x1): edits 0 to 33, unchanged"""
    def __init__(self, cfg):
        import addon_inputs_v1 as I
        self.cfg, self.I = cfg, I

    def year(self, D, g, names, coins, grid):
        cfg = self.cfg
        if not os.path.isfile(os.path.join(cfg['b'], 'day=%s' % D, '%s.parquet' % g)):
            return _empty_grids(names, coins, grid, _market_names(cfg['b'], D, g, names))   # no B day (the first-carry day)
        return self.I.year_grid(D, g, names, coins, b_root=cfg['b'], grid=grid)   # a wrong sha16 refuses the day

    def year_hist(self, D, g, names, coins, nd, grid):
        return self.I.year_hist(D, g, names, coins, b_root=self.cfg['b'], ndays=nd, grid=grid)

    def x1_hist(self, D, g, names, coins, nd, grid):
        return self.I.x1_hist(D, g, names, coins, x1_root=self.cfg['x1'], ndays=nd, grid=grid)


class _DaysInputs:
    """edit 34: the same three reads from lab_days (--lab-days) through addon_days_v1, the one adapter (the same dicts as the files);
    a day with no BASE part is refused by name, except the job's first-carry day before B's first day (the files' empty grids)"""
    def __init__(self, cfg):
        import addon_inputs_v1 as I
        self.cfg, self.I = cfg, I
        self.AD, DY = _lab_days_modules(cfg)
        self.rd = DY.Days(cfg['lab_days'], 'build')

    def _market(self, D, g, names, look=3):
        """as _market_names: the names with MARKET rows in the next day whose BASE part holds the group"""
        d = D
        for _ in range(look):
            d = shift(d, 1)
            bp = self._bpart(d, g)                             # v2: BASE.<G> on a split day
            if bp in self.rd.parts(d):
                rr = self.rd.index(d, bp)['readings']
                if any(k.startswith(g + '.') for k in rr):
                    return set(s for s in names if 'MARKET' in rr.get('%s.%s' % (g, s), {}).get('coins_with_rows', []))
        return set()

    def _bpart(self, D, g):
        """v2: the part holding group g's base codes on day D: lab3.parts.part_of's ONE ROUTE (BASE.<G> on a split day, else BASE)"""
        from lab3 import parts as LP
        return LP.part_of('%s.x' % g, int(D), self.cfg['lab_days'])

    def year(self, D, g, names, coins, grid):
        if self._bpart(D, g) not in self.rd.parts(D):
            if D == self.cfg.get('first_carry_day') and D < B_FIRST:
                return _empty_grids(names, coins, grid, self._market(D, g, names))
            raise self.I.InputRefused('%s %s: lab_days %s has no BASE part that day: refused (only a first-carry day before %s reads empty '
                                      'grids)' % (D, g, self.cfg['lab_days'], B_FIRST))
        return self.AD.days_grid(self.rd, D, g, names, coins, grid=grid, kind='B')

    def year_hist(self, D, g, names, coins, nd, grid):
        return self.AD.days_hist(self.rd, D, g, names, coins, ndays=nd, grid=grid, kind='B', built_from=B_FIRST)   # a gap refused

    def x1_hist(self, D, g, names, coins, nd, grid):
        return self.AD.days_hist(self.rd, D, g, names, coins, ndays=nd, grid=grid, kind='X1', built_from=B_FIRST)   # a gap refused


def _inputs(cfg):
    """edit 34: the one choice of where the B grids, their history and the X1 history come from, made once from cfg"""
    return _DaysInputs(cfg) if cfg.get('lab_days') else _FileInputs(cfg)


def _inp_common(D, cfg, coins, symbols, mods, x1=True):
    """inp without packs: the roster, the year grids (both grids a group may hold), the history, x1, files; edit 34: the year grids,
    their history and the x1 history through _inputs(cfg) (the files or lab_days), the rest as before"""
    reads = _inputs(cfg)
    inp = dict(D=D, coins=coins, symbols=symbols, year={}, year_hist={}, x1={}, x1_today={}, files={}, fit={}, stats={})
    for g, names in _year_needs(mods).items():
        grid = '5s' if g in ('C1', 'A1') else 'minute'
        inp['year'][g] = reads.year(D, g, names, coins, grid)
    wd = max([m.NEEDS.get('window_days', 0) for m in mods] + [0])
    if wd:
        hist_g = set()                                                     # edit 26: only the groups a year_hist reader needs
        for m in mods:
            if _reads_hist(m):
                hist_g |= set(m.NEEDS.get('year', {}))
        for g, names in _year_needs(mods).items():
            if g not in hist_g:
                continue
            grid = '5s' if g in ('C1', 'A1') else 'minute'
            inp['year_hist'][g] = reads.year_hist(D, g, names, coins, wd, grid)
    for m in mods:
        for g, names in (m.NEEDS.get('addon', {}) if x1 else {}).items():   # earlier add-on days (x1), phase B only (edit 23)
            nd = max(1, m.NEEDS.get('window_days', 0))
            src = [x for x in mods if x.GROUP == g]
            grids = {}
            for nm in names:
                grids.setdefault(src[0].NAMES[nm]['grid'] if src and nm in src[0].NAMES else 'minute', []).append(nm)
            for grid, nms in grids.items():
                h = reads.x1_hist(D, g, nms, coins, nd, grid)
                inp['x1'].setdefault(g, {}).update(h)
        for k, p in m.NEEDS.get('files', {}).items():
            inp['files'][k] = (p, sha16(p) if os.path.isfile(p) else None)
    return inp


def _peak_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == 'darwin' else 1024), 1)


def phase_a_day(D, cfg):
    """one day's phase A in a worker process: packs (each stream once), year grids, every producer's phase_a, partials saved"""
    _paths(cfg); _env_threads(cfg['arrow_threads'])
    import numpy as np
    import addon_inputs_v1 as I
    import addon_contract_v1 as C
    t0 = time.time()
    bench = []
    mods = [load_module(p) for p in cfg['producers']]
    try:
        check_pins(mods, cfg)
    except Refused as e:
        return dict(D=D, ok=False, why='PINS: %s' % e, bench=bench)
    r = I.roster(D, cfg['rosters_root'])
    if r is None:
        return dict(D=D, ok=False, why='NO_ROSTER %s' % D, bench=bench)
    if cfg.get('coins'):
        r = [(c, s) for c, s in r if c in cfg['coins']]
    n_all = len(r)
    if cfg.get('part_coins') is not None:                  # edit 9: a part of a split day (--stage a)
        pc = set(cfg['part_coins']); r = [(c, s) for c, s in r if c in pc]
    coins = [c for c, s in r]; symbols = dict(r)
    skip = {}
    if len(coins) < n_all:                                 # a split day: a producer without NEEDS chunk cannot be called on part of it
        for m in mods:
            if m.NEEDS.get('chunk') is not True:
                skip[m.GROUP] = 'NO_CHUNK: NEEDS chunk not declared and %s is split by coin (this part %d of %d coins)' % (D, len(coins), n_all)
        mods = [m for m in mods if m.GROUP not in skip]
    day = cfg.get('part_dir') or os.path.join(cfg['tmp'], 'day=%s' % D)
    packs_dir = os.path.join(day, 'packs')
    os.makedirs(packs_dir, exist_ok=True)
    inp = _inp_common(D, cfg, coins, symbols, mods, x1=False)          # edit 23: phase A never reads earlier X1 days
    bench.append((D, 'A', 'inputs', round(time.time() - t0, 3), 0, _peak_mb()))
    # phase A per CHUNK of coins (ruling 21:0xZ: memory): the chunk's packs only, the partials joined by join_chunks (edit 4). Edit 6: a
    # producer is called per chunk only when it declares NEEDS['chunk'] = True (its test: per-coin calls joined = one call); the others
    # get one call with every coin, in a second pass (their packs read again from the day's pack files, not from the raw)
    chunk = cfg.get('chunk', 1)
    chunk = (len(coins) or 1) if chunk <= 0 else chunk        # 0: one chunk of every coin, for every producer
    safe = [m for m in mods if m.NEEDS.get('chunk') is True] if chunk < len(coins) else list(mods)
    whole = [m for m in mods if m not in safe]
    parts = {m.GROUP: [] for m in mods}
    lens = {m.GROUP: [] for m in mods}
    ccs = {m.GROUP: [] for m in mods}
    errs = {}
    sources = []
    for pmods, size in ((safe, chunk), (whole, len(coins) or 1)):
        if not pmods:
            continue
        for c0 in range(0, len(coins), size):
            cc = coins[c0:c0 + size]; idx = list(range(c0, c0 + len(cc)))
            ic = dict(inp); ic['packs'] = {}; perr = {}; ic['coins'] = list(cc)      # edit 5: inp['coins'] in phase A is the chunk
            ic['year'] = {g: _slice_rows(v, idx, cc) for g, v in inp['year'].items()}
            ic['year_hist'] = {g: _slice_rows(v, idx, cc) for g, v in inp['year_hist'].items()}
            ic['x1'] = {g: _slice_rows(v, idx, cc) for g, v in inp['x1'].items()}
            for s in _streams(pmods):
                t1 = time.time()
                try:
                    ic['packs'][s] = I.packs(D, s, cc, cfg['stores'].get(s), os.path.join(packs_dir, s), symbols=symbols, memory=not cfg.get('disk_packs'))
                except Exception as e:                          # one stream that cannot be read fails only the producers that name it
                    ic['packs'][s] = {}; perr[s] = '%s: %s' % (type(e).__name__, str(e)[:200])
                bench.append((D, 'A', 'read:%s:%s' % (s, ','.join(cc) if len(cc) <= 4 else '%d coins' % len(cc)), round(time.time() - t1, 3),
                              sum(len(v.get('t', v.get('T', []))) for v in ic['packs'][s].values()), _peak_mb()))
            sources += I.sources_of(ic['packs'])
            for m in pmods:
                if m.GROUP in errs:
                    continue
                t1 = time.time()
                miss = [s for s in m.NEEDS.get('readers', {}) if s in perr]
                if miss:
                    errs[m.GROUP] = 'streams not read for %s: %s' % (','.join(cc), '; '.join('%s %s' % (s, perr[s]) for s in miss)); continue
                try:
                    part = m.phase_a(D, cc, _own_window(m, ic))
                    prob = [x.replace('carry_out', 'partials') for x in C.check_carry(part)]
                    if prob:
                        raise ValueError('%d problem(s): %s' % (len(prob), '; '.join(prob[:3])))
                    parts[m.GROUP].append(part); lens[m.GROUP].append(len(cc)); ccs[m.GROUP].append(list(cc))
                except Exception as e:
                    errs[m.GROUP] = '%s: %s' % (type(e).__name__, str(e)[:300])
                bench.append((D, 'A', '%s:%s' % (m.GROUP, ','.join(cc) if len(cc) <= 4 else '%d coins' % len(cc)), round(time.time() - t1, 3), 0, _peak_mb()))
            del ic
    seen = set()
    sources = [x for x in sources if not (repr(x) in seen or seen.add(repr(x)))]
    inp['sources'] = sources
    out = {}
    for m in mods:
        if m.GROUP in errs:
            out[m.GROUP] = dict(ok=False, why=errs[m.GROUP]); continue
        try:
            joined = join_chunks(parts[m.GROUP], lens[m.GROUP], ccs[m.GROUP]) if parts[m.GROUP] else {}
            p = os.path.join(day, 'partials_%s.npz' % m.GROUP)
            np.savez(p, **joined)
            out[m.GROUP] = dict(ok=True, path=p)
        except Exception as e:
            out[m.GROUP] = dict(ok=False, why='join: %s: %s' % (type(e).__name__, str(e)[:300]))
    for G, why in skip.items():
        out[G] = dict(ok=False, why=why, skipped=True)
    peak_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == 'darwin' else 1024)
    json.dump(inp['sources'], open(os.path.join(day, 'sources.json'), 'w'))
    return dict(D=D, ok=True, groups=out, coins=coins, symbols=symbols, bench=bench, peak_mb=round(peak_mb, 1), seconds=round(time.time() - t0, 3))


class Pass:
    def __init__(self, cfg):
        self.cfg = cfg
        _paths(cfg)
        import addon_inputs_v1 as I, addon_write_v1 as W, l0b_seal_v2 as S, addon_contract_v1 as C
        self.I, self.W, self.S, self.C = I, W, S, C
        self.mods = _order_today([load_module(p) for p in cfg['producers']])
        self.pins = check_pins(self.mods, cfg)
        self.done_today = (None, set())         # (D, groups written for D in this pass): NEEDS addon_today (contract edition 8)
        self.code = [(p, sha16(p)) for p in cfg['producers']] + [(m.__file__, sha16(m.__file__)) for m in (I, W, S, C)] + [(__file__, sha16(__file__))]
        if cfg.get('lab_out'):                        # edit 35: the X1 writer and its row mapping
            import x1_lab_v2 as XL, x1_part_v4 as XP
            self.code += [(XL.__file__, sha16(XL.__file__)), (XP.__file__, sha16(XP.__file__))]
        if cfg.get('lab_days'):                       # edit 34: the adapter and every lab3 module the reads go through
            AD, DY = _lab_days_modules(cfg)
            self.code += [(AD.__file__, sha16(AD.__file__))] + sorted((m.__file__, sha16(m.__file__)) for n, m in list(sys.modules.items())
                                                                       if n.startswith('lab3.') and getattr(m, '__file__', None))
        self.failed = {}                  # group -> the first day that failed (later days of the group are not built)
        self.refused = {}                 # edit 31: group -> the day its raw check refused (not accepted): stage b keeps that day's temp
        self.mem_carry = {}               # group -> (D, carry) of the first-carry day (not written)
        self.tails = {}                   # edit 35: group -> (D, tail) of the last day built or run in this pass
        self.bench = []
        self.log = []

    def say(self, s):
        line = '[%s] %s' % (datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%SZ'), s)
        self.log.append(line); print(line, flush=True)

    def phase_b_day(self, res, write=True):
        import numpy as np
        D = res['D']; cfg = self.cfg; I, W, S, C = self.I, self.W, self.S, self.C
        coins, symbols = res['coins'], res['symbols']
        inp = _inp_common(D, cfg, coins, symbols, self.mods)
        srcs = json.load(open(os.path.join(cfg['tmp'], 'day=%s' % D, 'sources.json')))
        def one(m, inp):
            G = m.GROUP; t0 = time.time(); saved = {}
            if G in self.failed:
                self.say('SKIP %s %s: the group failed on %s' % (G, D, self.failed[G])); return
            if write and _x1_done(cfg, D, G):               # edit 36c (EDGE1, J32142): sealed by an earlier pass (a rerun of D for another
                self.done_today[1].add(G)                   # group): never run again, so never refused on its own CARRY and set aside
                self.say('ALREADY %s %s: sealed by an earlier pass, not run again' % (G, D)); return
            g = res['groups'].get(G, {})
            if not g.get('ok'):
                self.failed[G] = D; self.say('FAIL %s %s phase A: %s' % (G, D, g.get('why'))); return
            try:
                with np.load(g['path'], allow_pickle=False) as z:
                    part = {k: z[k] for k in z.files}
                prev = shift(D, -1)
                fc = _first_carry_path(cfg, G, prev)
                if G in self.mem_carry and self.mem_carry[G][0] == prev:
                    carry = self.mem_carry[G][1]
                elif os.path.isfile(fc):                    # edit 9: the first-carry day's CARRY kept by an earlier --stage b job
                    with np.load(fc, allow_pickle=False) as z:
                        carry = {k: z[k] for k in z.files} or None
                else:                                       # EDGE2 O1: D-1 at or after B's first day must be built for a carry group
                    carry = I.carry_in(cfg['x1'], G, prev, required=bool(m.NEEDS.get('carry')) and prev >= B_FIRST and write)   # edit 19: not on the first-carry day
                ns = m.NEEDS.get('stats', {})
                for sg, nd in ns.items():
                    inp['stats'][sg] = I.read_stats(cfg['x1'], sg, D, nd)
                if hasattr(m, 'fit'):
                    inp['fit'][G] = m.fit(D, coins, _own_window(m, inp))
                need = m.NEEDS.get('addon_today') or {}
                if self.done_today[0] != D:
                    self.done_today = (D, set())
                for g, nms in need.items():                 # D's own grid of another group, written earlier in this pass (edition 8)
                    if not write:
                        inp['x1_today'][g] = None; continue
                    if g not in self.done_today[1]:
                        raise I.InputRefused('%s needs %s of %s (NEEDS addon_today), which is not written in this pass' % (G, g, D))
                    src = [x for x in self.mods if x.GROUP == g][0]
                    by = {}
                    for nm in nms:
                        by.setdefault(src.NAMES[nm]['grid'], []).append(nm)
                    inp['x1_today'][g] = {}
                    for gr, ns_ in by.items():
                        if cfg.get('lab_out'):                  # edit 35: D's X1.<g> part, written earlier in this pass
                            import addon_days_v1 as AD
                            from lab3 import days as DY
                            inp['x1_today'][g].update(AD.days_grid(DY.Days(cfg['lab_out'], 'build'), D, g, ns_, coins, grid=gr, kind='X1'))
                        else:
                            inp['x1_today'][g].update(I.x1_grid(D, g, ns_, coins, x1_root=cfg['x1'], grid=gr))
                names, carry_out = m.phase_b(D, coins, part, carry, _own_window(m, inp))
                extras = {}; saved = extras
                if not write:
                    self.mem_carry[G] = (D, carry_out)
                    if cfg.get('lab_out'):                      # edit 35: its tail too, for D+1's first hour
                        import x1_lab_v2 as XL
                        self.tails[G] = (D, XL.tail_of_names(D, names, m.NAMES, coins))
                    if cfg.get('keep_first_carry'):
                        fc = _first_carry_path(cfg, D=D, G=G); os.makedirs(os.path.dirname(fc), exist_ok=True)
                        tmpf = fc + '.tmp_%d.npz' % os.getpid(); np.savez(tmpf, **(carry_out or {}))
                        if not os.path.exists(fc):
                            os.link(tmpf, fc)
                        os.unlink(tmpf)
                    self.say('CARRY %s %s kept (first-carry day, nothing written to X1)' % (G, D)); return
                if carry_out:
                    p, _ = I.carry_out(cfg['x1'], G, D, carry_out); extras['carry'] = p
                if hasattr(m, 'stats'):
                    p, _ = I.write_stats(cfg['x1'], G, D, m.stats(D, coins, part, names)); extras['stats'] = p
                if hasattr(m, 'fit') and inp['fit'].get(G):
                    ka = [int(t['__known_at_us'][0]) for sg in m.NEEDS.get('stats', {}) for t in (inp['stats'].get(sg) or {}).values() if t is not None]
                    p, _ = I.write_fit(cfg['x1'], G, D, inp['fit'][G], max(ka) if ka else C.day0_us(D) - 1); extras['fit'] = p   # EDGE2 O4
                if hasattr(m, 'raw_checks'):
                    rc = m.raw_checks(D, coins, part, carry, _own_window(m, inp))
                    prob = C.check_raw_checks(rc)
                    if prob:
                        raise ValueError('raw_checks: ' + '; '.join(prob))
                    rp = os.path.join(cfg['x1'], 'day=%s' % D, 'RAWCHECK_X1_%s_%s.tsv' % (D, G))
                    os.makedirs(os.path.dirname(rp), exist_ok=True)
                    txt = '\t'.join(rc['header']) + '\n' + ''.join('\t'.join(str(x) for x in r) + '\n' for r in rc['rows'])
                    acc = _accepted_raw(cfg, D, G, txt) if rc['refuse'] else None             # edit 31
                    if acc is not None:
                        nh = len(rc['header'])
                        txt += '\t'.join(['accepted', 'ALL'] + [''] * (nh - 3) + [acc] if nh >= 3 else ['accepted', acc] if nh == 2 else ['accepted: ' + acc]) + '\n'
                    with open(rp, 'x') as f:
                        f.write(txt)
                    extras['rawcheck'] = rp
                    if rc['refuse'] and acc is None:
                        self.refused[G] = D                                                     # edit 31: stage b keeps D's temp
                        raise ValueError('the raw check refuses %s %s (%d rows): see %s' % (G, D, len(rc['rows']), rp))
                    if acc is not None:
                        self.say('ACCEPTED %s %s: its raw check refusal let through (%s)' % (G, D, acc[:300]))
                if cfg.get('lab_out'):                          # edit 35: the part X1.<G> in lab_days, no Parquet
                    part.clear()                                # edit 36: the partials are read no more (memory: COST phase B 5.6 GB)
                    import x1_lab_v2 as XL
                    nop = D == B_FIRST
                    pt = None if nop else (self.tails[G][1] if G in self.tails and self.tails[G][0] == prev else XL.tail_in(cfg['x1'], G, prev))
                    pt = drop_left_coins(pt, coins, self.say, G, D)   # LAYERS 3 Nov 2026: a coin that left D's roster (BONK, OP on 20261102) leaves D-1's tail too (J48589)
                    row, tail = XL.write_group_lab(D, G, names, m.NAMES, coins, cfg['x1'], cfg['lab_out'], self.code, [(k, v) for k, v in srcs],
                                                   prev_tail=pt, no_prev=nop, seconds=time.time() - t0, extras=extras)
                    self.tails[G] = (D, tail); sh = row['seal_sha16']
                else:
                    row = W.write_group(D, G, names, m.NAMES, coins, cfg['x1'], self.code, [(k, v) for k, v in srcs], seconds=time.time() - t0, extras=extras)
                    sp, sh = S.seal(cfg['x1'], D, G, code=self.code)
                if self.done_today[0] != D:
                    self.done_today = (D, set())
                self.done_today[1].add(G)
                self.bench.append((D, 'B', G, round(time.time() - t0, 3), row['rows'], _peak_mb()))
                self.say('DONE %s %s: rows %d, cols %s, parquet %s, sealed %s, %.2f s' % (G, D, row['rows'], row['cols_sha16'], row['parquet_sha16'], sh, time.time() - t0))
            except Exception as e:
                self.failed[G] = D
                self.say('FAIL %s %s phase B: %s: %s' % (G, D, type(e).__name__, str(e)[:400]))
                self.log.append(traceback.format_exc()[-2000:])
                moved = _aside_failed(cfg, D, G, list(saved.values()))   # EDGE2 O5: a rerun of the day is not refused
                if moved:
                    self.say('ASIDE %s %s: %d files of the failed group-day moved to %s' % (G, D, len(moved), os.path.dirname(moved[0])))

        if self.done_today[0] != D:
            self.done_today = (D, set())
        par = write and len(self.mods) > 1 and not cfg.get('b_serial') and not any(x.NEEDS.get('addon_today') for x in self.mods)
        if par:                                             # edit 22: each group on its own thread, its own copy of the shared dicts
            from concurrent.futures import ThreadPoolExecutor
            cp = lambda: dict(inp, stats=dict(inp['stats']), fit=dict(inp['fit']), x1_today=dict(inp['x1_today']))
            with ThreadPoolExecutor(max_workers=len(self.mods)) as ex:
                list(ex.map(lambda m: one(m, cp()), self.mods))
        else:
            for m in self.mods:
                one(m, inp)

    def clear(self, D):
        d = os.path.join(self.cfg['tmp'], 'day=%s' % D)
        if os.path.isdir(d) and os.path.realpath(d).startswith(os.path.realpath(self.cfg['tmp']) + os.sep):
            shutil.rmtree(d)              # packs and partials of D: derived, made again from the raw (the owner's 'We can delete them')


def run(cfg):
    days = days_of(cfg['from'], cfg['to'])
    first = cfg.get('first_carry_day')
    alld = ([first] if first else []) + days
    guard(alld)
    P = Pass(cfg)
    import addon_raw_v1 as RAW
    streams = _streams(P.mods)
    tardis_streams = _copied(streams, RAW)
    ready = {D: threading.Event() for D in alld}
    released = set()
    lock = threading.Lock()
    stop = threading.Event()
    rawlog = []

    def raw_thread():
        try:
            for i, D in enumerate(alld):
                while not stop.is_set():
                    with lock:
                        oldest = min([x for x in alld if x not in released] or [D])
                    if alld.index(D) - alld.index(oldest) < cfg['ahead']:
                        break
                    time.sleep(0.5)
                if stop.is_set():
                    return
                if cfg.get('raw_off'):
                    ready[D].set(); continue
                r = RAW.prepare(D, tardis_streams, cfg['tardis'], cfg['raw'], cfg['rosters_root_raw'], symbols=_run_symbols(cfg, D, cfg.get('coins')))
                rawlog.append((D, r)); P.say('RAW %s: %d files, %.1f GB, copied %d, kept %d, absent %d, %.1f s' % (D, r['files'], r['bytes'] / 1e9, r['copied'], r['kept'], len(r['absent']), r['seconds']))
                ready[D].set()
        except Exception as e:
            P.say('RAW STOP: %s: %s' % (type(e).__name__, e)); stop.set()
            for ev in ready.values():
                ev.set()

    th = threading.Thread(target=raw_thread, daemon=True); th.start()
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=cfg['workers']) as ex:
        futs, nsub, nxt = {}, 0, 0
        while nxt < len(alld):
            progressed = False
            if nxt < nsub and futs[alld[nxt]].done():          # phase B, day after day, as soon as the day's phase A is done
                _phase_b(P, alld[nxt], futs[alld[nxt]], first, RAW, tardis_streams, cfg, released, lock)
                nxt += 1; progressed = True
            running = sum(1 for k in range(nxt, nsub) if not futs[alld[k]].done())
            if nsub < len(alld) and running < cfg['workers'] and ready[alld[nsub]].is_set():
                if stop.is_set():
                    P.say('STOP: the raw flow stopped; days from %s not built' % alld[nsub]); break
                futs[alld[nsub]] = ex.submit(phase_a_day, alld[nsub], cfg); nsub += 1; progressed = True
            if not progressed:
                time.sleep(0.2)
    stop.set()
    total = time.time() - t0
    bench = os.path.join(cfg['tmp'], 'ADDON_BENCH_%s_%s.tsv' % (cfg['from'], cfg['to']))
    with open(bench, 'w') as f:
        f.write('day\tphase\tpart\tseconds\trows\tpeak_mb\n' + ''.join('\t'.join(str(x) for x in b) + '\n' for b in P.bench))
    P.say('ADDON PASS %s to %s: %d days, %.1f s (%.1f s a day), failed groups %s, bench %s' % (cfg['from'], cfg['to'], len(days), total, total / max(1, len(days)), P.failed or 'none', bench))
    return 0 if not P.failed else 3


def _phase_b(P, D, fut, first, RAW, tardis_streams, cfg, released, lock):
    res = fut.result()
    P.bench.extend(res.get('bench', []))
    if not res.get('ok'):
        P.say('FAIL day %s phase A: %s' % (D, res.get('why')))
        for m in P.mods:
            P.failed.setdefault(m.GROUP, D)
    else:
        P.say('PHASE A %s: %.1f s, peak %.0f MB' % (D, res['seconds'], res['peak_mb']))
        P.phase_b_day(res, write=not (first and D == first) and not cfg.get('no_write'))
    if not cfg.get('raw_off'):
        rel = RAW.release(D, tardis_streams, cfg['tardis'], cfg['raw'], cfg['rosters_root_raw'], symbols=_run_symbols(cfg, D, cfg.get('coins')))
        P.say('RELEASE %s: deleted %d (%.1f GB), moved %d' % (D, rel['deleted'], rel['bytes'] / 1e9, len(rel['moved'])))
    with lock:
        released.add(D)
    P.clear(D)


# ---------------------------------------------------------------- edit 9: a day split by coin across runner jobs (the 5-minute job law)
# --stage plan  writes <tmp>/day=<D>/PLAN.json for every day (the first-carry day too): D's coins in roster order, cut into --parts parts
#               by the raw bytes of each coin's files (the heaviest first, each to the lightest part), each part in roster order.
# --stage a     one part of one day (--day, --part): its raw copied, phase A on its coins (producers without NEEDS chunk are skipped
#               unless the part holds every coin), its raw released, partials and PART.json in <tmp>/day=<D>/parts/<K>/ (PART.json last).
# --stage b     the days in order: a day whose parts are all done is joined (join_parts: the parts' partials by key name, then the axis-0
#               keys put back in roster order), phase B, write, seal, the day's temp folder cleared; it stops at the first day whose parts
#               are not all done (rc 4: run it again later). The first-carry day's CARRY is kept in <tmp>/carry_first; a failed group is
#               kept in <tmp>/FAILED.json, so its later days are not built by any later --stage b job (edit 29: such a day is
#               passed by and its temp folder kept, never cleared: its parts may still be writing).

def _order_today(mods):
    """the producers in the given order, except that a group named in another's NEEDS addon_today comes before it (contract edition 8);
    a cycle or a group not in the run is refused"""
    by = {m.GROUP: m for m in mods}; out = []; state = {}
    def visit(m, path):
        if state.get(m.GROUP) == 2:
            return
        if state.get(m.GROUP) == 1:
            raise Refused('NEEDS addon_today makes a cycle: %s' % ' -> '.join(path + [m.GROUP]))
        state[m.GROUP] = 1
        for g in (m.NEEDS.get('addon_today') or {}):
            if g not in by:
                raise Refused('%s needs %s of the same day (NEEDS addon_today), which is not in this run' % (m.GROUP, g))
            visit(by[g], path + [m.GROUP])
        state[m.GROUP] = 2; out.append(m)
    for m in mods:
        visit(m, [])
    return out


def _own_window(m, inp):
    """inp with year_hist cut to the producer's own NEEDS window_days (the last days before D): the day job reads the longest window
    any producer asks for (edit 14, J16112: POSX asks 30 days and got VOLX's 36)"""
    nd = int(m.NEEDS.get('window_days', 0) or 0)
    yh = inp.get('year_hist') or {}
    if not nd or not yh:
        return inp
    cut = {}
    for g, names in yh.items():
        cut[g] = {}
        for sname, o in names.items():
            if not isinstance(o, dict) or 'value' not in o or o['value'].ndim != 3 or o['value'].shape[0] <= nd:
                cut[g][sname] = o; continue
            n = dict(o)
            for k in ('value', 'empty', 'stale', 'known_at', 'has', 'tie', 'value_txt', 'day_ok'):
                if k in o and hasattr(o[k], 'shape') and len(o[k]) == o['value'].shape[0]:
                    n[k] = o[k][-nd:]
            if 'days' in o:
                n['days'] = list(o['days'])[-nd:]
            cut[g][sname] = n
    out = dict(inp); out['year_hist'] = cut
    return out


def _aside_failed(cfg, D, G, paths):
    """the files a failed group-day left in X1 (its CARRY, stats, fit, raw check, and a Parquet, manifest or seal if the failure came
    after them) moved to X1/_failed/<D>/<G>/ (mv -n: never over a file, never deleted)"""
    day = os.path.join(cfg['x1'], 'day=%s' % D)
    cands = list(paths) + [os.path.join(day, n) for n in ('%s.parquet' % G, 'MANIFEST_X1_%s_%s.tsv' % (D, G), 'SEAL_X1_%s_%s.tsv' % (D, G))]
    dst = os.path.join(cfg['x1'], '_failed', D, G); out = []
    for p in cands:
        if p and os.path.isfile(p):
            os.makedirs(dst, exist_ok=True)
            t = os.path.join(dst, os.path.basename(p)); k = 1
            while os.path.exists(t):
                t = os.path.join(dst, '%s.%d' % (os.path.basename(p), k)); k += 1
            os.rename(p, t); out.append(t)
    return out


def _run_symbols(cfg, D, coins):
    """the Binance symbols of the given coins on D's roster (SHIB is 1000SHIBUSDT), None for every coin (edit 16, RUN2 J16135)"""
    if not coins:
        return None
    import addon_inputs_v1 as I
    r = I.roster(D, cfg['rosters_root']) or []
    m = dict(r)
    return [m[c] for c in coins if c in m]


ARCHIVE_STREAMS = ('liquidations',)    # edit 20 (BED L1): read in place from the archive, never copied: reader v7 also reads D's trades file
                                        # and the USDC files of D-3 to D+3 from its store, which a copy of D's own files does not hold


def store_map(raw, tardis, extra=''):
    """the store of each stream: the raw copy for the Tardis streams, the archive itself (exact paths) for ARCHIVE_STREAMS"""
    st = {'book_ticker': os.path.join(raw, 'binance-futures'), 'trades': os.path.join(raw, 'binance-futures'),
          'book_snapshot_25': os.path.join(raw, 'binance-futures'), 'liquidations': os.path.join(raw, 'binance-futures'),
          'derivative_ticker': os.path.join(raw, 'binance-futures'), 'hl_derivative_ticker': os.path.join(raw, 'hyperliquid')}
    for s_ in ARCHIVE_STREAMS:
        st[s_] = os.path.join(tardis, 'binance-futures')
    for kv in [s_ for s_ in (extra or '').split(',') if s_]:
        k, v = kv.split('=', 1); st[k] = v
    return st


def _copied(streams, RAW):
    """the streams whose files the raw copy brings (the Tardis ones, less those read in place)"""
    return [s_ for s_ in streams if s_ in RAW.STREAM_VENUE and s_ not in ARCHIVE_STREAMS]


def _accepted_raw(cfg, D, G, txt):
    """edit 31 (LAB1 00:36:58Z): the accept note when <tmp>/ACCEPT_RAW.json names '<D>:<G>' with the sha16 of exactly this refused
    RAWCHECK text (the one the leads read and posted), else None (refused as before); the note holds that sha16 and the ruling"""
    p = os.path.join(cfg['tmp'], 'ACCEPT_RAW.json')
    if not os.path.isfile(p):
        return None
    a = (json.load(open(p)) or {}).get('%s:%s' % (D, G))
    h = hashlib.sha256(txt.encode('utf-8')).hexdigest()[:16]
    if not isinstance(a, dict) or a.get('sha16') != h:
        return None
    return 'refused rows sha16 %s accepted by ACCEPT_RAW.json: %s' % (h, ' '.join(str(a.get('why', '')).split())[:400])


def _refused_on(cfg, G, FD):
    """edit 36c r3: G failed on FD at its raw check (its RAWCHECK set aside in X1/_failed/<FD>/<G>/), so an accept can build it again;
    any other failure (phase A, NO_CHUNK, a crash) is not, and its later days' temp folders are cleared as before"""
    return os.path.isfile(os.path.join(cfg['x1'], '_failed', FD, G, 'RAWCHECK_X1_%s_%s.tsv' % (FD, G)))


def _first_carry_path(cfg, G, D):
    return os.path.join(cfg['tmp'], 'carry_first', '%s_%s.npz' % (G, D))


def _plan_path(cfg, D):
    return os.path.join(cfg['tmp'], 'day=%s' % D, 'PLAN.json')


def _part_dir(cfg, D, K):
    return os.path.join(cfg['tmp'], 'day=%s' % D, 'parts', str(K))


def _write_json_once(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmpf = path + '.tmp_%d' % os.getpid()
    with open(tmpf, 'w') as f:
        json.dump(obj, f, sort_keys=True)
    if os.path.exists(path):
        os.unlink(tmpf); return False
    os.link(tmpf, path); os.unlink(tmpf)
    return True


def _coin_bytes(D, coins, cfg, streams):
    """the raw bytes of each coin's files of D in the archive (exact paths from the year's raw roll names), the cost the plan balances"""
    out = {c: 0 for c in coins}
    try:
        import addon_raw_v1 as RAW
        ts = [x for x in streams if x in RAW.STREAM_VENUE]
        for v, name, g, kind in RAW.named(D, ts, cfg['rosters_root_raw'], coins):
            for c in coins:
                if '_%sUSDT_' % c in name:
                    try:
                        out[c] += os.stat(os.path.join(cfg['tardis'], v, name)).st_size
                    except OSError:
                        pass
                    break
    except Exception:
        pass
    return out


def plan(cfg):
    import addon_inputs_v1 as I
    _paths(cfg)
    days = days_of(cfg['from'], cfg['to']); first = cfg.get('first_carry_day')
    alld = ([first] if first else []) + days
    guard(alld)
    mods = [load_module(p) for p in cfg['producers']]
    streams = _streams(mods); n = max(1, cfg.get('parts') or 1)
    for D in alld:
        r = I.roster(D, cfg['rosters_root'])
        if r is None:
            print('PLAN %s: NO_ROSTER' % D, flush=True); continue
        if cfg.get('coins'):
            r = [(c, s_) for c, s_ in r if c in cfg['coins']]
        coins = [c for c, s_ in r]
        w = _coin_bytes(D, coins, cfg, streams)
        nd = n
        if cfg.get('part_gb'):                              # edit 18: more parts on a heavy day, each about part_gb of raw (the 5-minute law)
            nd = max(n, -(-sum(w.values()) // int(cfg['part_gb'] * 1e9)))
        load = [[0, k, []] for k in range(min(nd, max(1, len(coins))))]
        for c in sorted(coins, key=lambda c: (-w[c], coins.index(c))):
            b = min(load, key=lambda x: (x[0], len(x[2]), x[1])); b[0] += w[c]; b[2].append(c)
        parts = {str(k + 1): sorted(b[2], key=coins.index) for k, b in enumerate(load) if b[2]}
        obj = dict(D=D, coins=coins, parts=parts, bytes=w, producers=[os.path.basename(p) for p in cfg['producers']])
        new = _write_json_once(_plan_path(cfg, D), obj)
        old = json.load(open(_plan_path(cfg, D)))
        if old.get('coins') != coins or old.get('parts') != parts:
            print('PLAN %s: a different PLAN.json is there, kept as it is (%s)' % (D, _plan_path(cfg, D)), flush=True)
        print('PLAN %s: %d coins in %d parts (%s)%s' % (D, len(coins), len(parts), ', '.join('%s: %d coins %.2f GB' % (k, len(v), sum(w[c] for c in v) / 1e9)
              for k, v in parts.items()), '' if new else ' (already there)'), flush=True)
    return 0


def run_part(cfg):
    D, K = cfg['day'], str(cfg['part'])
    guard([D])
    pl = json.load(open(_plan_path(cfg, D)))
    cc = pl['parts'][K]
    pdir = _part_dir(cfg, D, K)
    if os.path.isfile(os.path.join(pdir, 'PART.json')):
        print('PART %s %s: already done' % (D, K), flush=True); return 0
    _paths(cfg)
    import addon_raw_v1 as RAW
    mods = [load_module(p) for p in cfg['producers']]
    ts = _copied(_streams(mods), RAW)
    t0 = time.time()
    if not cfg.get('raw_off'):
        r = RAW.prepare(D, ts, cfg['tardis'], cfg['raw'], cfg['rosters_root_raw'], symbols=_run_symbols(cfg, D, cc))
        print('[%s] RAW %s part %s: %d files, %.1f GB, copied %d, kept %d, absent %d, %.1f s' % (_now(), D, K, r['files'], r['bytes'] / 1e9, r['copied'], r['kept'], len(r['absent']), r['seconds']), flush=True)
    c2 = dict(cfg, part_coins=cc, part_dir=pdir)
    try:
        res = phase_a_day(D, c2)
    finally:
        if not cfg.get('raw_off'):
            rel = RAW.release(D, ts, cfg['tardis'], cfg['raw'], cfg['rosters_root_raw'], symbols=_run_symbols(cfg, D, cc))
            print('[%s] RELEASE %s part %s: deleted %d (%.1f GB), moved %d' % (_now(), D, K, rel['deleted'], rel['bytes'] / 1e9, len(rel['moved'])), flush=True)
        pk = os.path.join(pdir, 'packs')
        if os.path.isdir(pk) and os.path.realpath(pk).startswith(os.path.realpath(cfg['tmp']) + os.sep):
            shutil.rmtree(pk)
    if not res.get('ok'):                                   # the day fails for every group, as in one job (stage b reads it)
        print('PART %s %s: phase A failed: %s' % (D, K, res.get('why')), flush=True)
        _write_json_once(os.path.join(pdir, 'PART.json'), dict(D=D, part=K, coins=cc, groups={m.GROUP: dict(ok=False, why=res.get('why')) for m in mods},
                                                              bench=res.get('bench', []), peak_mb=0, seconds=round(time.time() - t0, 3), sources=[]))
        return 3
    obj = dict(D=D, part=K, coins=res['coins'], groups=res['groups'], bench=res['bench'], peak_mb=res['peak_mb'], seconds=round(time.time() - t0, 3),
               sources=json.load(open(os.path.join(pdir, 'sources.json'))))
    _write_json_once(os.path.join(pdir, 'PART.json'), obj)
    bad = {G: g.get('why') for G, g in res['groups'].items() if not g.get('ok') and not g.get('skipped')}
    print('[%s] PART %s %s: %d coins, %.1f s, peak %.0f MB, groups ok %s%s' % (_now(), D, K, len(res['coins']), obj['seconds'], res['peak_mb'],
          sorted(G for G, g in res['groups'].items() if g.get('ok')), (', failed %s' % bad) if bad else ''), flush=True)
    return 0


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%SZ')


def join_parts(parts, ccs, roster):
    """the parts' partials joined by key name (join_chunks), then every axis-0 key put back in roster order"""
    flat = [c for cc in ccs for c in cc]
    j = join_chunks(parts, [len(cc) for cc in ccs], ccs)
    if flat == list(roster):
        return j
    pos = {c: i for i, c in enumerate(flat)}
    perm = np.array([pos[c] for c in roster], dtype=np.int64)
    for k in list(j):
        if not (k.startswith('coin.') or k.startswith('all.')) and len(parts) > 1:
            j[k] = np.take(j[k], perm, axis=0)
    return j


def _x1_done(cfg, D, G):
    if cfg.get('lab_out'):                                 # edit 35: no Parquet; the SEAL is written last
        return os.path.isfile(os.path.join(cfg['x1'], 'day=%s' % D, 'SEAL_X1_%s_%s.tsv' % (D, G)))
    return os.path.isfile(os.path.join(cfg['x1'], 'day=%s' % D, '%s.parquet' % G))


def run_b(cfg):
    days = days_of(cfg['from'], cfg['to']); first = cfg.get('first_carry_day')
    alld = ([first] if first else []) + days
    guard(alld)
    cfg = dict(cfg, keep_first_carry=True)
    P = Pass(cfg)
    fpath = os.path.join(cfg['tmp'], 'FAILED.json')
    if os.path.isfile(fpath):
        P.failed.update(json.load(open(fpath)))
    t0 = time.time(); built = []; passed = []              # edit 29: passed = days passed by for a failed group, temp kept
    rc = 0

    def prep(D):                                            # edit 24: a day's join, done for D+1 while D is written
        isfirst = bool(first and D == first)
        pend = [m for m in P.mods                           # edit 29: the groups of D not written yet
                if not (os.path.isfile(_first_carry_path(cfg, m.GROUP, D)) if isfirst else _x1_done(cfg, D, m.GROUP))]
        if not pend:
            return ('skip', None)                           # every group of D written: its temp folder may go
        todo = [m for m in pend if m.GROUP not in P.failed]
        if not todo:                                        # edit 29: only failed groups left: D is passed by, its temp NEVER cleared
            return ('failed', ','.join(sorted(m.GROUP for m in pend)))
        pp = _plan_path(cfg, D)
        if not os.path.isfile(pp):
            return ('wait', 'WAIT %s: no PLAN.json (run --stage plan)' % D)
        pl = json.load(open(pp))
        miss = [K for K in pl['parts'] if not os.path.isfile(os.path.join(_part_dir(cfg, D, K), 'PART.json'))]
        if miss:
            return ('wait', 'WAIT %s: parts not done yet: %s' % (D, ','.join(miss)))
        ks = list(pl['parts'])
        if not ks:
            return ('nocoins', None)
        prt = {K: json.load(open(os.path.join(_part_dir(cfg, D, K), 'PART.json'))) for K in ks}
        day = os.path.join(cfg['tmp'], 'day=%s' % D)
        groups = {}
        for m in P.mods:
            G = m.GROUP
            gs = [prt[K]['groups'].get(G, dict(ok=False, why='not in part %s' % K)) for K in ks]
            if all(g.get('skipped') for g in gs):
                groups[G] = dict(ok=False, why=gs[0]['why']); continue
            bad = [(K, g.get('why')) for K, g in zip(ks, gs) if not g.get('ok')]
            if bad:
                groups[G] = dict(ok=False, why='part %s: %s' % bad[0]); continue
            try:
                ps = []
                for K, g in zip(ks, gs):
                    with np.load(g['path'], allow_pickle=False) as z:
                        ps.append({k: z[k] for k in z.files})
                j = join_parts(ps, [prt[K]['coins'] for K in ks], pl['coins']) if m.NEEDS.get('chunk') is True or len(ks) == 1 else None
                if j is None:
                    raise ValueError('NO_CHUNK: NEEDS chunk not declared and the day is in %d parts' % len(ks))
                p = os.path.join(day, 'partials_%s.npz' % G)
                np.savez(p, **j)
                groups[G] = dict(ok=True, path=p)
            except Exception as e:
                groups[G] = dict(ok=False, why='join: %s: %s' % (type(e).__name__, str(e)[:300]))
        seen = set(); src = []
        for K in ks:
            for x in prt[K]['sources']:
                if repr(x) not in seen:
                    seen.add(repr(x)); src.append(x)
        json.dump(src, open(os.path.join(day, 'sources.json'), 'w'))
        import addon_inputs_v1 as I
        r = I.roster(D, cfg['rosters_root']); symbols = dict(r or [])
        res = dict(D=D, ok=True, groups=groups, coins=pl['coins'], symbols={c: symbols.get(c) for c in pl['coins']})
        return ('ok', (res, isfirst, ks, prt))

    from concurrent.futures import ThreadPoolExecutor
    ex = ThreadPoolExecutor(max_workers=1)
    nxt = ex.submit(prep, alld[0]) if alld else None
    for ix, D in enumerate(alld):
        kind, val = nxt.result() if nxt is not None else prep(D)
        nxt = None
        if kind == 'wait':                                  # the parts may have ended since the look ahead: look again now
            kind, val = prep(D)
        if kind == 'wait':
            P.say(val); rc = 4; break
        ahead = ix + 1 < len(alld) and not cfg.get('b_serial')
        if kind == 'skip':
            P.clear(D)
            nxt = ex.submit(prep, alld[ix + 1]) if ix + 1 < len(alld) else None
            continue
        if kind == 'failed':                                # edit 29: passed by; its temp folder kept (parts may be writing there)
            passed.append(D)
            nxt = ex.submit(prep, alld[ix + 1]) if ix + 1 < len(alld) else None
            continue
        if kind == 'nocoins':
            P.say('FAIL day %s: no coins in its plan' % D)
            for m in P.mods:
                P.failed.setdefault(m.GROUP, D)
            nxt = ex.submit(prep, alld[ix + 1]) if ix + 1 < len(alld) else None
            continue
        res, isfirst, ks, prt = val
        for K in ks:
            P.bench.extend([tuple(b) for b in prt[K]['bench']])
        P.say('JOIN %s: %d parts, %s' % (D, len(ks), ', '.join('%s %.0f s %.0f MB' % (K, prt[K]['seconds'], prt[K]['peak_mb']) for K in ks)))
        if ahead:
            nxt = ex.submit(prep, alld[ix + 1])
        nf = dict(P.failed)
        unwritten = lambda: [] if cfg.get('no_write') else [m.GROUP for m in P.mods       # edit 32: the groups of D not written (or not kept)
                                                            if not (os.path.isfile(_first_carry_path(cfg, m.GROUP, D)) if isfirst else _x1_done(cfg, D, m.GROUP))]
        before = unwritten()
        P.phase_b_day(res, write=not isfirst and not cfg.get('no_write'))
        if P.failed != nf:
            tmpf = fpath + '.tmp_%d' % os.getpid(); json.dump(P.failed, open(tmpf, 'w'), sort_keys=True); os.replace(tmpf, fpath)
        new_f = [g for g in P.failed if P.failed[g] == D and nf.get(g) != D]             # edit 31: the groups that failed on D in this job
        left = unwritten()
        wrote = set(before) - set(left)                                                    # edit 32: written (or its CARRY kept) by this job
        if any(P.refused.get(g) == D for g in new_f):
            P.say('KEPT %s: its temp folder stays (refused by its raw check; once accepted in ACCEPT_RAW.json, stage b alone builds it)' % D)
        elif left and not wrote:
            P.say('KEPT %s: its temp folder stays (%s not written: %s)' % (D, ','.join(left), 'it failed here' if new_f else 'its group failed on an earlier day'))
        elif [g for g in left if g in P.failed and _refused_on(cfg, g, P.failed[g])]:   # edit 36c r3 (EDGE1): another group wrote D, a
            P.say('KEPT %s: its temp folder stays (%s wrote; %s not: its raw check refused it, an accept builds D from this temp)'   # group
                  % (D, ','.join(sorted(wrote)), ','.join(left)))   # refused by its raw check did not: keep D, no refill once accepted
        else:
            P.clear(D)
        if wrote or not left:
            built.append(D)
        if cfg.get('b_max_days') and len([d for d in built if d != first]) >= cfg['b_max_days']:
            break                                           # edit 25: the next stage b job goes on (5-minute law)
        if not ahead and ix + 1 < len(alld):
            nxt = None
    ex.shutdown(wait=True)
    bench = os.path.join(cfg['tmp'], 'ADDON_BENCH_B_%s_%s_%s.tsv' % (cfg['from'], cfg['to'], datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S')))
    with open(bench, 'w') as f:
        f.write('day\tphase\tpart\tseconds\trows\tpeak_mb\n' + ''.join('\t'.join(str(x) for x in b) + '\n' for b in P.bench))
    if passed:                                              # edit 29
        P.say('PASSED BY %d day(s), only failed groups left, temp kept: %s to %s' % (len(passed), passed[0], passed[-1]))
    P.say('ADDON STAGE B %s to %s: built %s, %.1f s, failed groups %s, bench %s' % (cfg['from'], cfg['to'], ','.join(built) or 'none', time.time() - t0, P.failed or 'none', bench))
    if rc:
        return rc
    return 0 if not P.failed else 3


def prefetch_day(cfg):
    """edit 21 (the owner 06:48 Berlin: no part waits on its copy): --stage raw copies D's raw files for every part of D's plan, ahead of
    the parts, in a light job; each part's own prepare then finds them kept. Parts already done are skipped; release stays with each part."""
    D = cfg['day']
    guard([D])
    pl = json.load(open(_plan_path(cfg, D)))
    if cfg.get('raw_off'):
        print('RAWAHEAD %s: --raw-off, nothing copied' % D, flush=True); return 0
    _paths(cfg)
    import addon_raw_v1 as RAW
    mods = [load_module(p) for p in cfg['producers']]
    ts = _copied(_streams(mods), RAW)
    for K in sorted(pl['parts'], key=int):
        if os.path.isfile(os.path.join(_part_dir(cfg, D, K), 'PART.json')):
            print('RAWAHEAD %s part %s: already done, skipped' % (D, K), flush=True); continue
        r = RAW.prepare(D, ts, cfg['tardis'], cfg['raw'], cfg['rosters_root_raw'], symbols=_run_symbols(cfg, D, pl['parts'][K]))
        print('[%s] RAWAHEAD %s part %s: %d files, %.1f GB, copied %d, kept %d, absent %d, %.1f s' % (_now(), D, K, r['files'], r['bytes'] / 1e9, r['copied'], r['kept'], len(r['absent']), r['seconds']), flush=True)
    return 0


def main(a=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--from', dest='frm', required=True); ap.add_argument('--to', required=True)
    ap.add_argument('--producers', required=True); ap.add_argument('--x1', required=True); ap.add_argument('--raw', required=True)
    ap.add_argument('--tardis', required=True); ap.add_argument('--rosters', required=True, help='the folder holding knowledge/roster')
    ap.add_argument('--b', default=None, help='the B root (the Parquet days); or --lab-days'); ap.add_argument('--tmp', required=True)
    ap.add_argument('--lab-days', default=None, help='edit 34: the lab_days root: the B grids, their history and the X1 history read '
                    'through addon_days_v1 and lab3.days (in place of --b)')
    ap.add_argument('--lab-out', default=None, help='edit 35 (with --lab-days): write each producer-day as part X1.<G> of this lab_days '
                    'root through x1_lab_v1, no X1 Parquet (the state files stay in --x1)')
    ap.add_argument('--lab3-code', default=os.path.join(HERE, '..', '..', 'LAB3', 'code'), help='edit 34: the folder holding lab3/')
    ap.add_argument('--workers', type=int, default=4); ap.add_argument('--ahead', type=int, default=3); ap.add_argument('--arrow-threads', type=int, default=2)
    ap.add_argument('--first-carry-day', default=None); ap.add_argument('--no-write', action='store_true')
    ap.add_argument('--stores', default='', help='stream=path,... for the readers (defaults: the raw root by venue)')
    ap.add_argument('--code-dirs', default=','.join([HERE, os.path.join(HERE, 'readers'),
                    os.environ.get('X1T_VA_CODE', '')]))  # x1_chains copy: the layer-0 code folder of the tool's tree (x1_env.sh)
    ap.add_argument('--raw-off', action='store_true', help='read the archive in place (tests)')
    ap.add_argument('--coins', default='', help='a small sample: only these roster coins')
    ap.add_argument('--chunk', type=int, default=1, help='coins per phase_a call (memory); 0 = every coin in one call')
    ap.add_argument('--pins-off', action='store_true', help='tests only (X1 under the temp folder): no PINS check')
    ap.add_argument('--disk-packs', action='store_true', help='edit 10: write and reload every pack (default: memory where the reader allows)')
    ap.add_argument('--b-max-days', type=int, default=2, help='edit 25: days one stage b job builds at most (0: all ready days)')
    ap.add_argument('--b-serial', action='store_true', help='edit 22: phase B groups one after another (default: in threads when no addon_today)')
    ap.add_argument('--stage', default='all', choices=('all', 'plan', 'a', 'b', 'raw'), help='edit 21: raw (one day\'s raw copied ahead); edit 9: plan, a (one part of one day), b (join, phase B, write), all (one job)')
    ap.add_argument('--parts', type=int, default=1, help='--stage plan: parts per day (at least)')
    ap.add_argument('--part-gb', type=float, default=0.0, help='--stage plan: more parts on a day whose raw is heavier than parts x this many GB')
    ap.add_argument('--day', default=None, help='--stage a: the day'); ap.add_argument('--part', default=None, help='--stage a: the part')
    x = ap.parse_args(a)
    if bool(x.b) == bool(x.lab_days):                  # edit 34: one source of the B inputs, picked once
        raise SystemExit('one source of the B inputs: --b <B root> or --lab-days <lab_days root>, not %s' % ('both' if x.b else 'neither'))
    if x.lab_out and not x.lab_days:                     # edit 35: lab_days in, lab_days out
        raise SystemExit('--lab-out needs --lab-days (the X1 parts are written with lab_days inputs only)')
    stores = store_map(x.raw, x.tardis, x.stores)
    cfg = {'from': x.frm, 'to': x.to, 'producers': [os.path.abspath(p) for p in x.producers.split(',')], 'x1': x.x1, 'raw': x.raw,
           'tardis': x.tardis, 'rosters_root': x.rosters, 'rosters_root_raw': os.path.join(x.rosters, 'knowledge', 'roster'), 'b': x.b,
           'tmp': x.tmp, 'workers': x.workers, 'ahead': x.ahead, 'arrow_threads': x.arrow_threads, 'first_carry_day': x.first_carry_day,
           'no_write': x.no_write, 'stores': stores, 'code_dirs': [p for p in x.code_dirs.split(',') if p], 'raw_off': x.raw_off,
           'coins': [c for c in x.coins.split(',') if c], 'chunk': x.chunk, 'parts': x.parts, 'day': x.day, 'part': x.part,
           'disk_packs': x.disk_packs, 'pins_off': x.pins_off, 'part_gb': x.part_gb, 'b_serial': x.b_serial, 'b_max_days': x.b_max_days,
           'lab_days': x.lab_days, 'lab3_code': os.path.realpath(x.lab3_code) if x.lab_days else None, 'lab_out': x.lab_out}
    os.makedirs(x.tmp, exist_ok=True)
    if x.stage == 'plan':
        return plan(cfg)
    if x.stage == 'a':
        if not (x.day and x.part):
            raise SystemExit('--stage a needs --day and --part')
        return run_part(cfg)
    if x.stage == 'b':
        return run_b(cfg)
    if x.stage == 'raw':
        if not x.day:
            raise SystemExit('--stage raw needs --day')
        return prefetch_day(cfg)
    return run(cfg)


if __name__ == '__main__':
    sys.exit(main())
