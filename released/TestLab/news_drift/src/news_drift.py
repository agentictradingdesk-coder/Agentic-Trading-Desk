"""news_drift V0.1: how far each coin kept moving 1, 4 and 24 hours after a news story could first be read, by kind, level,
stream, breadth and whether the coin was already moving, against a no-news pool and a neutral-news placebo (ASK.md, design
steps 1-10, meanings 1-14).

Usage: python -B news_drift.py --coins COINS --ref-coin COIN --days DAYS --class-root DIR --guard GUARD_PY --class-code DIR --reader-home DIR
       --for-root DIR --packs DIR --cost-line FILE --cache DIR --out DIR
Exit 0 = EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS (.parquet) and the receipt written; 2 = refused before any read (a day not
in the guard's ALLOWED_CD, a day on or after the cutoff, a coin or the --ref-coin not in COINS); 3 = a needed input cannot be read.
"""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import os
import subprocess
import sys

import numpy as np
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

US = 1_000_000
DAY_S = 86400
CUTOFF = 20260601                      # ASK Not its job: days on or after 2026-06-01 are never read (R12)
CHECKPOINTS = (0, 15, 30)              # design step 5, minutes after the first known time
HORIZONS = (60, 240, 1440)             # meaning 6, minutes
PRIOR_S = 900                          # meaning 5, the 15 minutes before the clock
CLEAN_S = 3600                         # meaning 9 and 14, no story within 60 minutes either side
FALL_S = 14400                         # design step 9, 4-hour falls, starts at least 240 minutes apart
FALL_LOOKBACK_S = 21600                # design step 9, stories known in the 6 hours before the fall
N_FALLS = 10
TONE_CUT = 3.0                         # meaning 4
MIN_N = 20                             # meaning 11
PAY_CU = 3.0                           # meaning 11, 3 cost units
DRAWS = 2000                           # design step 8
SEED = 20261208                        # design step 8
TONE_PROCS = 3                         # design step 3
PASS_LINE_UTC = '2026-12-08T22:03:34'  # the owner's agreement to the pass line (meaning 11)
PASS_LINE = ('PAYS when n >= 20 in each half, mean signed move >= 3 cost units in H1 and H2, pooled excess over the no-news '
             'pool ci_lo > 0 and pooled mean above the neutral placebo with its n >= 20')
CLASS_COLS = {'item_id': pa.string(), 'coin': pa.string(), 'stream': pa.string(), 'kind': pa.int64(), 'level': pa.string(),
              'cluster_id': pa.string(), 'n_sources': pa.int64(), 'source': pa.string(), 'family': pa.string(),
              'known_at_utc': pa.int64(), 'title': pa.string()}
LEVEL_RANK = {'P1': 1, 'P2': 2, 'P3': 3}
NO_LEVEL = 9
FALL_NOTE = 'the table holds this day'


class Stop(Exception):
    """a refusal (2) or an unreadable input (3), with the message for stderr"""

    def __init__(self, code: int, msg: str):
        super().__init__(msg)
        self.code = code


def sha16_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


# ---------------------------------------------------------------- L1 arguments

def parse_args(argv):
    p = argparse.ArgumentParser(prog='news_drift', description=__doc__.splitlines()[0] if __doc__ else None)
    for name in ('coins', 'ref-coin', 'days', 'class-root', 'guard', 'class-code', 'reader-home', 'for-root', 'packs', 'cost-line', 'cache', 'out'):
        p.add_argument('--' + name, required=True)
    return p.parse_args(argv)


def load_module(name: str, path: str, extra_path: str = ''):
    """a module from its own file (guard_v9g, adapters_v1, the news reader); exit 3 when it cannot load"""
    if extra_path and extra_path not in sys.path:
        sys.path.insert(0, extra_path)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise ImportError(path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    except (OSError, ImportError, SyntaxError) as e:
        raise Stop(3, f'cannot load {path}: {e}') from e
    return mod


def day_text(d: int) -> str:
    """YYYYMMDD -> YYYY-MM-DD"""
    s = str(d)
    return f'{s[:4]}-{s[4:6]}-{s[6:]}'


def day_int(s: str) -> int:
    return int(str(s).replace('-', ''))


def day0_of(d: int) -> int:
    """unix s of 00:00Z of YYYYMMDD"""
    return int(np.datetime64(day_text(d), 's').astype(np.int64))


def day_of_s(t: int) -> int:
    """YYYYMMDD of a unix s, by the guard's day edges (d0, d0+86400]"""
    d = np.datetime64((int(t) - 1) // DAY_S, 'D')
    return day_int(str(d))


def allowed_days(guard, coins: list[str]) -> set[int]:
    """days allowed by the guard for every asked coin"""
    per = {c: set() for c in coins}
    for c, d in guard.ALLOWED_CD:
        if c in per:
            per[c].add(day_int(d))
    sets = list(per.values())
    return set.intersection(*sets) if sets else set()


def admit(coins_arg: str, days_arg: str, guard) -> tuple[list[str], list[int], set[int]]:
    """design step 1: coins and days -> the allowed lists, refused before any read (exit 2)"""
    coins = [c.strip() for c in coins_arg.split(',') if c.strip()]
    for c in coins:
        if c not in guard.COINS:
            raise Stop(2, f'REFUSED: coin {c} is not in guard_v9g COINS')
    if not coins:
        raise Stop(2, 'REFUSED: no coin asked')
    ok = allowed_days(guard, coins)
    days: list[int] = []
    for part in [x.strip() for x in days_arg.split(',') if x.strip()]:
        if '..' in part:
            a, b = part.split('..', 1)
            for d in (check_day_text(a), check_day_text(b)):
                if d >= CUTOFF:
                    raise Stop(2, f'REFUSED: day {d}: days on or after {CUTOFF} are never read')
            span = np.arange(np.datetime64(day_text(check_day_text(a))), np.datetime64(day_text(check_day_text(b))) + 1)
            kept = [day_int(str(x)) for x in span if day_int(str(x)) in ok]
            print(f'range {part}: {len(kept)} allowed day(s) of {len(span)}')
            days += kept
            continue
        d = check_day_text(part)
        if d >= CUTOFF:
            raise Stop(2, f'REFUSED: day {d}: days on or after {CUTOFF} are never read')
        if d not in ok:
            raise Stop(2, f'REFUSED: day {d} is not an allowed day (guard_v9g ALLOWED_CD) for {",".join(coins)}')
        days.append(d)
    days = sorted(set(days))
    if not days:
        raise Stop(2, f'REFUSED: no allowed day in {days_arg}')
    return coins, days, ok


def check_day_text(s: str) -> int:
    s = s.strip()
    if len(s) != 8 or not s.isdigit():
        raise Stop(2, f'REFUSED: day {s} is not YYYYMMDD')
    return int(s)


# ---------------------------------------------------------------- L2 readers

def read_cost(path: str) -> tuple[float, dict[str, float]]:
    """the cost line 'cost 0.17% round trip (HYPE 0.13%)' -> 17 bps and {HYPE: 13} (design Never recompute); the phrase may
    sit inside a longer line, as in the real pass line 'Sizing: $10k per trade; cost 0.17% round trip (HYPE 0.13%).'"""
    try:
        with open(path, encoding='utf-8') as f:
            lines = f.read().splitlines()
    except OSError as e:
        raise Stop(3, f'cannot read the cost line file {path}: {e}') from e
    for line in lines:
        at = line.find('cost ')
        if at < 0 or 'round trip' not in line[at:]:
            continue
        s = line[at:].strip()
        head, _, tail = s.partition('(')
        words = head.split()
        if len(words) >= 2 and words[1].endswith('%'):
            base = pct_bps(words[1])
            per = {}
            for item in tail.partition(')')[0].split(','):
                w = item.split()
                if len(w) == 2 and w[1].endswith('%'):
                    per[w[0]] = pct_bps(w[1])
            return base, per
    raise Stop(3, f'no "cost ... round trip" line in {path}')


def pct_bps(s: str) -> float:
    return round(float(s.rstrip('%')) * 100, 9)


def class_csv(class_root: str, d: int) -> str:
    folder = os.path.join(class_root, f'day={d}')
    try:
        subs = sorted(x for x in os.listdir(folder) if x.startswith('class_'))
    except OSError as e:
        try:
            names = sorted(os.listdir(class_root))
            near = f'{len(names)} entries, first {names[:3]}, last {names[-3:]}, day=' + str(d) + f' listed: {f"day={d}" in names}'
        except OSError as e2:
            near = f'root unreadable: {e2}'
        raise Stop(3, f'class day folder missing: {folder} ({e}); the root {os.path.realpath(class_root)} holds {near}') from e
    for s in subs:
        p = os.path.join(folder, s, 'class.csv')
        if os.path.isfile(p):
            return p
    raise Stop(3, f'no class_*/class.csv in {folder}')


def read_class_day(class_root: str, cache: str, d: int) -> tuple[pa.Table, str]:
    """design step 2: class.csv once per day with the named columns -> CACHE/class/day=D/<sha16 of the csv>.parquet"""
    src = class_csv(class_root, d)
    try:
        key = sha16_file(src)
    except OSError as e:
        raise Stop(3, f'cannot read {src}: {e}') from e
    folder = os.path.join(cache, 'class', f'day={d}')
    cached = os.path.join(folder, key + '.parquet')
    names = list(CLASS_COLS)
    if os.path.isfile(cached):
        return pq.ParquetFile(cached).read(columns=names), cached
    try:
        reader = pacsv.open_csv(src, convert_options=pacsv.ConvertOptions(include_columns=names, column_types=CLASS_COLS))
        t = reader.read_all().select(names)
    except (OSError, pa.ArrowInvalid) as e:
        raise Stop(3, f'cannot read {src}: {e}') from e
    write_atomic(t, folder, cached)
    return t, cached


def write_atomic(t: pa.Table, folder: str, path: str) -> None:
    os.makedirs(folder, exist_ok=True)
    tmp = path + '.part'
    pq.write_table(t, tmp)
    os.replace(tmp, path)


def tone_key(packs: str, d: int) -> str:
    """the sha16 of the pack manifests of day d: names and sizes of the pack files that name the day"""
    parts = [str(d)]
    for root, _dirs, files in sorted(os.walk(packs)) if os.path.isdir(packs) else []:
        for f in sorted(files):
            if str(d) in f:
                parts.append(f'{os.path.relpath(os.path.join(root, f), packs)}:{os.path.getsize(os.path.join(root, f))}')
    return sha16_bytes('\n'.join(parts).encode())


def tone_day(class_code: str, reader_home: str, for_root: str, packs: str, d: int) -> tuple[list[str], list[float]]:
    """design step 3: one day's GDELT tone through the reader: rows not bad, item_id = sha16(id), first tone per item_id"""
    ad = load_module('adapters_v1', os.path.join(class_code, 'adapters_v1.py'), class_code)
    rd = load_module('prod_reader_news_v3', os.path.join(reader_home, 'prod_reader_news_v3.py'), reader_home)
    reader = rd.NewsReader(for_root=for_root, packs=packs, calendar='V3')   # by name: the reader's 2nd place is pull, not packs
    seen: dict[str, float] = {}
    for f in ad.FILES:
        a, _meta = ad._rows(reader, d, f)
        if not len(a):
            continue
        ids, bad, tone = a['id'], a['bad'], a['tone']
        for i in range(len(ids)):
            if bool(bad[i]):
                continue
            k = ad.sha16(str(ids[i]))
            if k not in seen:
                seen[k] = float(tone[i])
    return list(seen), list(seen.values())


def read_tones(args, days: list[int]) -> tuple[dict[str, float], list[str]]:
    """tone per item_id for the days, from CACHE/tone/day=D/<key>.parquet or the reader (at most 3 processes side by side)"""
    paths, todo = {}, []
    for d in days:
        folder = os.path.join(args.cache, 'tone', f'day={d}')
        p = os.path.join(folder, tone_key(args.packs, d) + '.parquet')
        paths[d] = (folder, p)
        if not os.path.isfile(p):
            todo.append(d)
    job = (args.class_code, args.reader_home, args.for_root, args.packs)
    got: dict[int, tuple[list[str], list[float]]] = {}
    pool = None
    if len(todo) > 1:
        try:
            pool = concurrent.futures.ProcessPoolExecutor(max_workers=min(TONE_PROCS, len(todo)))
        except OSError as e:  # no process pool here (a sandbox): the days run one after another
            print(f'news_drift: no process pool ({e}), tone days read one by one', file=sys.stderr)
    try:
        if pool is not None:
            with pool:
                futs = {d: pool.submit(tone_day, *job, d) for d in todo}
                got = {d: f.result() for d, f in futs.items()}
        else:
            got = {d: tone_day(*job, d) for d in todo}
    except Stop:
        raise
    except Exception as e:  # a reader failure stops the run with exit 3 (ARCH 6.4)
        raise Stop(3, f'the news reader failed for day(s) {todo}: {e}') from e
    for d, (ids, tones) in got.items():
        write_atomic(pa.table({'item_id': pa.array(ids, pa.string()), 'tone': pa.array(tones, pa.float64())}), *paths[d])
    tone: dict[str, float] = {}
    for d in days:
        t = pq.ParquetFile(paths[d][1]).read(columns=['item_id', 'tone'])
        for k, v in zip(t.column('item_id').to_pylist(), t.column('tone').to_pylist(), strict=True):
            if k not in tone and v is not None:
                tone[k] = float(v)
    return tone, [paths[d][1] for d in days]


class Prices:
    """design step 6: guard_v9g.prices once per coin-day; the log price at a time is the last bin ending at or before it"""

    def __init__(self, guard):
        self.guard = guard
        self.days: dict[tuple[str, int], object] = {}

    def day(self, coin: str, d0: int):
        k = (coin, d0)
        if k not in self.days:
            try:
                ends, lp = self.guard.prices(coin, d0, d0 + DAY_S)
                self.days[k] = (np.asarray(ends, dtype=np.int64), np.asarray(lp, dtype=np.float64))
            except Exception as e:  # the guard's refusal: kept as the reason, never filled (meaning 7)
                self.days[k] = str(e) or type(e).__name__
        return self.days[k]

    def at(self, coin: str, times: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """log price and refusal reason ('' when measured) for every time"""
        times = np.asarray(times, dtype=np.int64)
        lp = np.full(len(times), np.nan)
        why = np.full(len(times), '', dtype=object)
        d0s = (times - 1) // DAY_S * DAY_S
        for d0 in np.unique(d0s):
            sel = np.flatnonzero(d0s == d0)
            got = self.day(coin, int(d0))
            if isinstance(got, str):
                why[sel] = got
                continue
            ends, vals = got  # type: ignore[misc]
            idx = np.searchsorted(ends, times[sel], side='right') - 1
            ok = idx >= 0
            lp[sel[ok]] = vals[idx[ok]]
            if not ok.all():
                prev = self.day(coin, int(d0) - DAY_S)
                if isinstance(prev, str) or not len(prev[1]):  # type: ignore[index]
                    why[sel[~ok]] = prev if isinstance(prev, str) else 'no price bin'
                else:
                    lp[sel[~ok]] = prev[1][-1]  # type: ignore[index]
        return lp, why


# ---------------------------------------------------------------- L3 compute

def column(t: pa.Table, name: str) -> np.ndarray:
    return t.column(name).to_numpy(zero_copy_only=False)


def stories(rows: pa.Table, asked_flag: np.ndarray, coins: list[str], roster, market: str, tone: dict[str, float], counts: dict):
    """design step 4 and 5: stories by cluster_id and their columns at each checkpoint -> dict of per-story-checkpoint arrays"""
    n = rows.num_rows
    counts['rows_read'] = n
    cluster, coin, level = column(rows, 'cluster_id'), column(rows, 'coin'), column(rows, 'level')
    known, ns, item = column(rows, 'known_at_utc').astype(np.int64), column(rows, 'n_sources').astype(np.int64), column(rows, 'item_id')
    if n == 0:
        return None
    gid = np.unique(cluster.astype(str), return_inverse=True)[1]
    order = np.lexsort((np.arange(n), known, gid))
    g = gid[order]
    first = np.r_[True, g[1:] != g[:-1]]
    starts = np.flatnonzero(first)
    rank = np.array([LEVEL_RANK.get(str(x), NO_LEVEL) for x in level], dtype=np.int64)[order]
    best = np.minimum.reduceat(rank, starts)
    fcoin = coin[order][starts].astype(str)
    fasked = asked_flag[order][starts]
    asked_set = set(coins)
    coin_ok = np.array([c == market or c in asked_set for c in fcoin], dtype=bool)
    roster_other = np.array([c != market and c in roster and c not in asked_set for c in fcoin], dtype=bool)
    other = ~coin_ok & ~roster_other
    p0_only = best == NO_LEVEL
    counts['stories_first_row_not_on_asked_day'] = int((~fasked).sum())
    counts['stories_read'] = int(fasked.sum())
    for name, r in (('P1', 1), ('P2', 2), ('P3', 3), ('P0', NO_LEVEL)):
        counts[f'stories_best_level_{name}'] = int((fasked & (best == r)).sum())
    counts['stories_left_out_P0_only'] = int((fasked & coin_ok & p0_only).sum())
    counts['stories_left_out_other_roster_coin'] = int((fasked & roster_other).sum())
    counts['stories_left_out_other_coin'] = int((fasked & other).sum())
    keep = fasked & coin_ok & ~p0_only
    counts['stories_kept'] = int(keep.sum())
    if not keep.any():
        return None
    gi = np.cumsum(first) - 1
    rk = keep[gi]
    sel = order[rk]
    g2 = g[rk]
    first2 = np.r_[True, g2[1:] != g2[:-1]]
    st = np.flatnonzero(first2)
    gi2 = np.cumsum(first2) - 1
    kn, nsr, rnk = known[sel], ns[sel], rank[rk]
    icode = np.unique(item[sel].astype(str), return_inverse=True)[1]
    pair = gi2.astype(np.int64) * (int(icode.max()) + 1) + icode
    flag = np.zeros(len(sel), dtype=bool)
    flag[np.unique(pair, return_index=True)[1]] = True
    tn_row = np.array([tone.get(str(x), np.nan) for x in item[sel]], dtype=np.float64)
    has_tone = flag & ~np.isnan(tn_row)
    tfu = kn[st]
    out: dict = {'story_id': cluster[sel][st].astype(str), 'news_coin': coin[sel][st].astype(str),
           'kind': column(rows, 'kind').astype(np.int64)[sel][st], 'stream': column(rows, 'stream')[sel][st].astype(str),
           'title_first': column(rows, 'title')[sel][st], 't_first': tfu // US, 'cp': {}}
    dropped = 0
    for cp in CHECKPOINTS:
        m = kn <= tfu[gi2] + cp * 60 * US
        lvl = np.minimum.reduceat(np.where(m, rnk, NO_LEVEL), st)
        tw = m & has_tone
        tsum = np.add.reduceat(np.where(tw, tn_row, 0.0), st)
        tcnt = np.add.reduceat(tw.astype(np.int64), st)
        out['cp'][cp] = {'level': lvl, 'breadth': np.maximum.reduceat(np.where(m, nsr, -1), st),
                         'n_items': np.add.reduceat((m & flag).astype(np.int64), st),
                         'tone_mean': np.where(tcnt > 0, tsum / np.maximum(tcnt, 1), np.nan)}
        dropped += int((lvl == NO_LEVEL).sum())
    counts['checkpoints_left_out_no_P1_P3_yet'] = dropped
    return out


def breadth_word(b: np.ndarray) -> np.ndarray:
    return np.where(b <= 2, 'small', np.where(b <= 9, 'large', 'very large')).astype(object)


def direction_of(tone_mean: np.ndarray) -> np.ndarray:
    """meaning 4: down at <= -3, up at >= +3, else (or empty) none"""
    return np.where(tone_mean <= -TONE_CUT, 'down', np.where(tone_mean >= TONE_CUT, 'up', 'none')).astype(object)


SIGN = {'up': 1.0, 'down': -1.0, 'none': 0.0}


def state_of(prior: np.ndarray, sign: float | np.ndarray, cost: np.ndarray | float) -> np.ndarray:
    """meaning 5: with / against / flat at +1 / -1 cost unit in the direction; moving / quiet for direction none"""
    x = np.asarray(sign) * prior
    signed = np.where(x >= cost, 'with', np.where(x <= -np.asarray(cost), 'against', 'flat'))
    unsigned = np.where(np.abs(prior) >= cost, 'moving', 'quiet')
    return np.where(np.asarray(sign) == 0, unsigned, signed).astype(object)


def half_of(t: np.ndarray, split_year: int) -> np.ndarray:
    """meaning 12: H1 for a day before the guard's last calendar year, H2 within it (guard day edges)"""
    years = ((np.asarray(t, dtype=np.int64) - 1) // DAY_S).astype('datetime64[D]').astype('datetime64[Y]').astype(np.int64) + 1970
    return np.where(years < split_year, 'H1', 'H2').astype(object)


def events(st: dict, coins: list[str], market: str, prices: Prices, cost: dict[str, float], split_year: int, counts: dict,
           ref_coin: str) -> dict:
    """design step 5-6: one row per story, kept checkpoint and coin, with its moves"""
    cols: dict[str, list] = {}
    for cp in CHECKPOINTS:
        c = st['cp'][cp]
        kept = c['level'] <= 3
        for coin in coins:
            sel = np.flatnonzero(kept & ((st['news_coin'] == market) | (st['news_coin'] == coin)))
            if not len(sel):
                continue
            part = {'story_id': st['story_id'][sel], 'coin': np.full(len(sel), coin, dtype=object),
                    'news_coin': st['news_coin'][sel], 'kind': st['kind'][sel], 'stream': st['stream'][sel],
                    'checkpoint_min': np.full(len(sel), cp, dtype=np.int64), 't_first': st['t_first'][sel],
                    't_c': st['t_first'][sel] + cp * 60,
                    'level_at': np.array([f'P{x}' for x in c['level'][sel]], dtype=object),
                    'breadth': c['breadth'][sel], 'n_items': c['n_items'][sel], 'tone_mean': c['tone_mean'][sel],
                    'title_first': st['title_first'][sel]}
            for k, v in part.items():
                cols.setdefault(k, []).append(v)
    if not cols:
        return {}
    ev = {k: np.concatenate(v) for k, v in cols.items()}
    ev['breadth_word'] = breadth_word(ev['breadth'])
    ev['direction'] = direction_of(ev['tone_mean'])
    sign = np.array([SIGN[x] for x in ev['direction']])
    n = len(ev['t_c'])
    ev['cost_bps'] = np.array([cost_of(c, cost) for c in ev['coin']])
    for k in ['prior_bps', 'btc_prior_bps'] + [f'move_bps_{h}' for h in HORIZONS]:
        ev[k] = np.full(n, np.nan)
    for h in HORIZONS:
        ev[f'why_not_{h}'] = np.full(n, None, dtype=object)
    prior_refused = 0
    for coin in sorted(set(ev['coin'])):
        sel = np.flatnonzero(ev['coin'] == coin)
        tc = ev['t_c'][sel]
        p0, w0 = prices.at(coin, tc)
        pp, wp = prices.at(coin, tc - PRIOR_S)
        ev['prior_bps'][sel] = (p0 - pp) * 1e4
        prior_refused += int(((w0 != '') | (wp != '')).sum())
        for h in HORIZONS:
            ph, wh = prices.at(coin, tc + h * 60)
            ev[f'move_bps_{h}'][sel] = (ph - p0) * 1e4
            why = np.where(w0 != '', w0, wh)
            ev[f'why_not_{h}'][sel] = [w if w else None for w in why.tolist()]
    rp, rw = prices.at(ref_coin, ev['t_c'])
    rq, rv = prices.at(ref_coin, ev['t_c'] - PRIOR_S)
    ev['btc_prior_bps'] = np.where((rw == '') & (rv == ''), (rp - rq) * 1e4, np.nan)
    ev['state'] = state_of(ev['prior_bps'], sign, ev['cost_bps'])
    for h in HORIZONS:
        mv = ev[f'move_bps_{h}']
        ev[f'signed_cu_{h}'] = np.where(sign != 0, sign * mv / ev['cost_bps'], np.nan)
        ev[f'abs_cu_{h}'] = np.abs(mv) / ev['cost_bps']
        counts[f'horizon_{h}_not_measurable'] = int(np.isnan(mv).sum())
    counts['prior_not_measurable'] = prior_refused
    ev['half'] = half_of(ev['t_c'], split_year)
    ev['day'] = (ev['t_c'] - 1) // DAY_S
    counts['events'] = n
    return ev


def cost_of(coin: str, cost: dict[str, float]) -> float:
    return cost.get(coin, cost[''])


def minute_grid(days: list[int]) -> np.ndarray:
    return np.concatenate([day0_of(d) + 60 * np.arange(1, DAY_S // 60 + 1, dtype=np.int64) for d in days])


def matched_pools(ev: dict, coins: list[str], days: list[int], prices: Prices, cost: dict[str, float], split_year: int):
    """design step 7, meaning 9: minute ends with no kept story of the coin (or MARKET) known within 60 minutes either side"""
    rows, pool = [], {}
    grid = minute_grid(days)
    for coin in coins:
        tf = np.unique(ev['t_first'][ev['coin'] == coin]) if ev else np.zeros(0, dtype=np.int64)
        near = np.searchsorted(tf, grid + CLEAN_S, side='right') - np.searchsorted(tf, grid - CLEAN_S, side='left')
        m = grid[near == 0]
        c = cost_of(coin, cost)
        p0, _ = prices.at(coin, m)
        pp, _ = prices.at(coin, m - PRIOR_S)
        prior = (p0 - pp) * 1e4
        half = half_of(m, split_year)
        for h in HORIZONS:
            ph, _ = prices.at(coin, m + h * 60)
            mv = (ph - p0) * 1e4
            for d, s in SIGN.items():
                state = state_of(prior, s, c)
                sig = s * mv / c
                for hf in ('H1', 'H2'):
                    for stt in sorted(set(state[half == hf])):
                        sel = (half == hf) & (state == stt) & ~np.isnan(mv)
                        k = int(sel.sum())
                        msig = float(sig[sel].mean()) if k and s != 0 else np.nan
                        mabs = float(np.abs(mv[sel]).mean() / c) if k else np.nan
                        pool[(coin, hf, d, stt, h)] = (msig, mabs)
                        rows.append({'coin': coin, 'half': hf, 'direction': d, 'state': stt, 'horizon_min': h, 'n_minutes': k,
                                     'mean_signed_cu': msig, 'mean_abs_cu': mabs})
    return rows, pool


def matched_per_event(ev: dict, pool: dict) -> None:
    for h in HORIZONS:
        got = [pool.get((c, hf, d, s, h), (np.nan, np.nan)) for c, hf, d, s in zip(ev['coin'], ev['half'], ev['direction'], ev['state'], strict=True)]
        ev[f'msig_{h}'] = np.array([x[0] for x in got], dtype=np.float64)
        ev[f'mabs_{h}'] = np.array([x[1] for x in got], dtype=np.float64)


def boot_ci(e: np.ndarray, day: np.ndarray) -> tuple[float, float]:
    """design step 8: day-clustered bootstrap of the pooled excess, 2000 draws, seed fixed, percentiles 2.5 and 97.5"""
    if not len(e):
        return np.nan, np.nan
    u, inv = np.unique(day, return_inverse=True)
    s = np.bincount(inv, weights=e, minlength=len(u))
    c = np.bincount(inv, minlength=len(u)).astype(np.float64)
    idx = np.random.default_rng(SEED).integers(0, len(u), size=(DRAWS, len(u)))
    stat = s[idx].sum(axis=1) / c[idx].sum(axis=1)
    lo, hi = np.percentile(stat, [2.5, 97.5])
    return float(lo), float(hi)


def mean_or_nan(x: np.ndarray) -> float:
    return float(x.mean()) if len(x) else np.nan


def verdict_of(direction: str, n1: int, n2: int, m1: float, m2: float, ci_lo: float, pooled: float, pm: float, pn: int):
    """meaning 11: the pass line fixed before any result"""
    if direction == 'none':
        return 'SIZE ONLY', 'direction none: the size ratio is shown, no verdict line (meaning 11)'
    if n1 < MIN_N or n2 < MIN_N:
        return 'CANNOT TELL', f'n_h1 {n1}, n_h2 {n2}: fewer than {MIN_N} in a half'
    if pn < MIN_N:
        return 'CANNOT TELL', f'neutral placebo n {pn}: fewer than {MIN_N}'
    if np.isnan(ci_lo):
        return 'CANNOT TELL', 'no matched no-news minutes for the pooled excess'
    fails = []
    if not m1 >= PAY_CU:
        fails.append(f'mean H1 {m1:.3f} below {PAY_CU:g} cost units')
    if not m2 >= PAY_CU:
        fails.append(f'mean H2 {m2:.3f} below {PAY_CU:g} cost units')
    if not ci_lo > 0:
        fails.append(f'pooled excess ci_lo {ci_lo:.3f} not above 0')
    if not pooled > pm:
        fails.append(f'pooled mean {pooled:.3f} not above the placebo mean {pm:.3f}')
    if fails:
        return 'NO', '; '.join(fails)
    return 'PAYS', f'n {n1}/{n2} >= {MIN_N}, means {m1:.3f}/{m2:.3f} >= {PAY_CU:g}, ci_lo {ci_lo:.3f} > 0, pooled {pooled:.3f} > placebo {pm:.3f}'


def cell_row(ev: dict, sel: np.ndarray, plc: np.ndarray, d: str, state: str, h: int) -> dict:
    """one TABLE cell's numbers (design step 8)"""
    s = SIGN[d]
    half = ev['half'][sel]
    absu = ev[f'abs_cu_{h}'][sel]
    meas = ~np.isnan(absu)
    val = ev[f'signed_cu_{h}'][sel] if s != 0 else np.full(len(sel), np.nan)
    msig, mabs = ev[f'msig_{h}'][sel], ev[f'mabs_{h}'][sel]
    r: dict = {'n_days': int(len(np.unique(ev['day'][sel]))), 'not_measurable': int((~meas).sum())}
    for hf in ('H1', 'H2'):
        k = meas & (half == hf)
        x = val[k]
        tag = hf.lower()
        r[f'n_{tag}'] = int(k.sum())
        r[f'mean_cu_{tag}'] = mean_or_nan(x) if s != 0 else np.nan
        r[f'median_cu_{tag}'] = float(np.median(x)) if s != 0 and len(x) else np.nan
        r[f'share3_{tag}'] = float((x >= PAY_CU).mean()) if s != 0 and len(x) else np.nan
        mm = msig[k][~np.isnan(msig[k])]
        r[f'matched_mean_{tag}'] = mean_or_nan(mm) if s != 0 else np.nan
        r[f'excess_{tag}'] = r[f'mean_cu_{tag}'] - r[f'matched_mean_{tag}']
        ma = mabs[k][~np.isnan(mabs[k])]
        r[f'size_ratio_{tag}'] = float(absu[k].mean() / ma.mean()) if len(ma) and ma.mean() > 0 else np.nan
    pooled = mean_or_nan(val[meas]) if s != 0 else np.nan
    ok = meas & ~np.isnan(msig) if s != 0 else np.zeros(len(sel), dtype=bool)
    r['ci_lo'], r['ci_hi'] = boot_ci(val[ok] - msig[ok], ev['day'][sel][ok])
    if s != 0 and len(plc):
        pst = state_of(ev['prior_bps'][plc], s, ev['cost_bps'][plc])
        pv = s * ev[f'move_bps_{h}'][plc] / ev['cost_bps'][plc]
        pk = ~np.isnan(pv) & ((pst == state) if state != 'ALL' else True)
        r['placebo_n'], r['placebo_mean'] = int(pk.sum()), mean_or_nan(pv[pk])
    else:
        r['placebo_n'], r['placebo_mean'] = 0, np.nan
    r['verdict'], r['verdict_why'] = verdict_of(d, r['n_h1'], r['n_h2'], r['mean_cu_h1'], r['mean_cu_h2'], r['ci_lo'], pooled,
                                                r['placebo_mean'], r['placebo_n'])
    return r


def table_cells(ev: dict, coins: list[str]) -> list[dict]:
    """design step 8: cut x value x checkpoint x state (and ALL) x direction x horizon, coin ALL, and each coin for cut ALL"""
    if not ev:
        return []
    n = len(ev['t_c'])
    cuts = {'ALL': np.full(n, 'ALL', dtype=object), 'kind': ev['kind'].astype(str).astype(object), 'level': ev['level_at'],
            'stream': ev['stream'], 'breadth': ev['breadth_word']}
    scopes = [('ALL', np.arange(n))] + [(c, np.flatnonzero(ev['coin'] == c)) for c in coins]
    rows = []
    for scope, base in scopes:
        for cut, vals in cuts.items():
            if scope != 'ALL' and cut != 'ALL':
                continue
            for value in sorted(set(vals[base])):
                idx = base[vals[base] == value]
                for cp in CHECKPOINTS:
                    icp = idx[ev['checkpoint_min'][idx] == cp]
                    plc = icp[ev['direction'][icp] == 'none']
                    for d in ('down', 'up', 'none'):
                        idd = icp[ev['direction'][icp] == d]
                        if not len(idd):
                            continue
                        for state in ['ALL'] + sorted(set(ev['state'][idd])):
                            sel = idd if state == 'ALL' else idd[ev['state'][idd] == state]
                            for h in HORIZONS:
                                r: dict = {'cut': cut, 'value': str(value), 'checkpoint_min': cp, 'state': state, 'direction': d,
                                     'horizon_min': h, 'coin': scope}
                                r.update(cell_row(ev, sel, plc, d, state, h))
                                rows.append(r)
    return rows


def big_falls(ev: dict, coins: list[str], days: list[int], prices: Prices, verdicts: dict) -> list[dict]:
    """design step 9, meaning 13: per coin the 10 most negative 4-hour moves, the stories known in the 6 hours before each"""
    grid = minute_grid(days)
    out = []
    for coin in coins:
        a, _ = prices.at(coin, grid)
        b, _ = prices.at(coin, grid + FALL_S)
        mv = (b - a) * 1e4
        ok = ~np.isnan(mv) & (mv < 0)
        cand = grid[ok][np.argsort(mv[ok], kind='stable')]
        moves = dict(zip(grid[ok].tolist(), mv[ok].tolist(), strict=True))
        picked: list[int] = []
        for s in cand.tolist():
            if all(abs(s - p) >= FALL_S for p in picked):
                picked.append(s)
                if len(picked) == N_FALLS:
                    break
        for s in picked:
            base: dict = {'coin': coin, 'fall_start': s, 'fall_end': s + FALL_S, 'fall_bps': moves[s]}
            hits = {}
            if ev:
                sel = np.flatnonzero((ev['coin'] == coin) & (ev['t_c'] <= s) & (ev['t_first'] >= s - FALL_LOOKBACK_S))
                for i in sel[np.argsort(ev['t_c'][sel], kind='stable')]:
                    hits[ev['story_id'][i]] = i
            if not hits:
                out.append(dict(base, story_id=None, news_coin=None, kind=None, stream=None, checkpoint_min=None, t_c=None,
                                level_at=None, breadth_word=None, direction=None, state=None, title_first=None, verdict_240=None,
                                note='no story known in the 6 hours before the fall; ' + FALL_NOTE))
                continue
            for sid in sorted(hits):
                i = hits[sid]
                key = (int(ev['checkpoint_min'][i]), ev['state'][i], ev['direction'][i])
                out.append(dict(base, story_id=sid, news_coin=ev['news_coin'][i], kind=int(ev['kind'][i]), stream=ev['stream'][i],
                                checkpoint_min=key[0], t_c=int(ev['t_c'][i]), level_at=ev['level_at'][i],
                                breadth_word=ev['breadth_word'][i], direction=key[2], state=key[1],
                                title_first=ev['title_first'][i], verdict_240=verdicts.get(key, ''),
                                note='a description, not a test; ' + FALL_NOTE))
    return out


# ---------------------------------------------------------------- L4 writers

EVENT_COLS = [('story_id', pa.string()), ('coin', pa.string()), ('news_coin', pa.string()), ('kind', pa.int64()), ('stream', pa.string()),
              ('checkpoint_min', pa.int64()), ('t_first', pa.int64()), ('t_c', pa.int64()), ('level_at', pa.string()),
              ('breadth', pa.int64()), ('breadth_word', pa.string()), ('n_items', pa.int64()), ('tone_mean', pa.float64()),
              ('direction', pa.string()), ('cost_bps', pa.float64()), ('prior_bps', pa.float64()), ('state', pa.string()),
              ('btc_prior_bps', pa.float64())] + \
             [(f'move_bps_{h}', pa.float64()) for h in HORIZONS] + [(f'signed_cu_{h}', pa.float64()) for h in HORIZONS] + \
             [(f'abs_cu_{h}', pa.float64()) for h in HORIZONS] + [(f'why_not_{h}', pa.string()) for h in HORIZONS] + \
             [('half', pa.string()), ('title_first', pa.string())]
TABLE_COLS = [('cut', pa.string()), ('value', pa.string()), ('checkpoint_min', pa.int64()), ('state', pa.string()), ('direction', pa.string()),
              ('horizon_min', pa.int64()), ('coin', pa.string()), ('n_h1', pa.int64()), ('n_h2', pa.int64()), ('n_days', pa.int64()),
              ('mean_cu_h1', pa.float64()), ('mean_cu_h2', pa.float64()), ('median_cu_h1', pa.float64()), ('median_cu_h2', pa.float64()),
              ('share3_h1', pa.float64()), ('share3_h2', pa.float64()), ('matched_mean_h1', pa.float64()), ('matched_mean_h2', pa.float64()),
              ('excess_h1', pa.float64()), ('excess_h2', pa.float64()), ('ci_lo', pa.float64()), ('ci_hi', pa.float64()),
              ('placebo_mean', pa.float64()), ('placebo_n', pa.int64()), ('size_ratio_h1', pa.float64()), ('size_ratio_h2', pa.float64()),
              ('not_measurable', pa.int64()), ('verdict', pa.string()), ('verdict_why', pa.string())]
MATCHED_COLS = [('coin', pa.string()), ('half', pa.string()), ('direction', pa.string()), ('state', pa.string()), ('horizon_min', pa.int64()),
                ('n_minutes', pa.int64()), ('mean_signed_cu', pa.float64()), ('mean_abs_cu', pa.float64())]
FALL_COLS = [('coin', pa.string()), ('fall_start', pa.int64()), ('fall_end', pa.int64()), ('fall_bps', pa.float64()), ('story_id', pa.string()),
             ('news_coin', pa.string()), ('kind', pa.int64()), ('stream', pa.string()), ('checkpoint_min', pa.int64()), ('t_c', pa.int64()),
             ('level_at', pa.string()), ('breadth_word', pa.string()), ('direction', pa.string()), ('state', pa.string()),
             ('title_first', pa.string()), ('verdict_240', pa.string()), ('note', pa.string())]


def arrow_col(values, typ) -> pa.Array:
    v = list(values)
    if pa.types.is_floating(typ):
        return pa.array([None if x is None or x != x else float(x) for x in v], typ)
    if pa.types.is_integer(typ):
        return pa.array([None if x is None else int(x) for x in v], typ)
    return pa.array([None if x is None else str(x) for x in v], typ)


def to_table(cols: list, data: dict[str, list]) -> pa.Table:
    return pa.table({k: arrow_col(data.get(k, []), t) for k, t in cols}, schema=pa.schema(cols))


def rows_table(cols: list, rows: list[dict], keys: list[str]) -> pa.Table:
    rows = sorted(rows, key=lambda r: tuple('' if r[k] is None else str(r[k]) if isinstance(r[k], str) else f'{r[k]:024.6f}' for k in keys))
    return to_table(cols, {k: [r.get(k) for r in rows] for k, _ in cols})


def events_table(ev: dict) -> pa.Table:
    if not ev:
        return to_table(EVENT_COLS, {})
    order = np.lexsort((ev['checkpoint_min'], ev['coin'].astype(str), ev['story_id'].astype(str)))
    return to_table(EVENT_COLS, {k: ev[k][order].tolist() for k, _ in EVENT_COLS})


def run_receipt(out: str, started: int, run_s: float, inputs: list[str], tab: list[dict]) -> None:
    """the lab receipt, written by the receipt tool run as its own command"""
    tool = find_receipt_tool()
    if not tool:
        print('news_drift: receipt tool not found, no receipt written', file=sys.stderr)
        return
    judged = [r for r in tab if r['direction'] != 'none']
    n_pass = sum(1 for r in judged if r['verdict'] == 'PAYS')
    whole = all(r['verdict'] and r['verdict_why'] for r in tab)
    with open(os.path.abspath(__file__), 'rb') as f:
        tool_fp = sha16_bytes(f.read())
    ts = pa.timestamp('s', tz='UTC')
    draft = pa.table({'tool': ['news_drift'], 'tool_fp': [tool_fp], 'check': ['news_drift'],
                      'input_fp': [sha16_bytes('\n'.join(os.path.basename(p) for p in inputs).encode())], 'pass_line': [PASS_LINE],
                      'pass_line_utc': pa.array([int(np.datetime64(PASS_LINE_UTC, 's').astype(np.int64))], ts),
                      'started_utc': pa.array([started], ts), 'result': ['PASS' if whole else 'FAIL'],
                      'n_cases': pa.array([len(judged)], pa.int64()), 'n_pass': pa.array([n_pass], pa.int64()),
                      'n_fail': pa.array([len(judged) - n_pass], pa.int64()), 'run_s': pa.array([float(run_s)], pa.float64())})
    folder = os.path.join(out, 'receipts')
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(out, 'receipt_draft.parquet')
    pq.write_table(draft, path)
    try:
        p = subprocess.run([sys.executable, '-B', tool, path, folder], capture_output=True, text=True, timeout=120)
        if p.returncode != 0:
            print(f'news_drift: receipt tool exit {p.returncode}: {p.stderr.strip()}', file=sys.stderr)
    finally:
        os.remove(path)


def find_receipt_tool() -> str:
    """the receipt tool beside this tool or above the working folder (the keeper may move src/)"""
    rel = os.path.join('testlab', 'tools', 'receipt', 'src', 'receipt.py')
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for s in starts:
        cur = s
        while True:
            for cand in (os.path.join(cur, rel), os.path.join(cur, 'receipt', 'src', 'receipt.py')):
                if os.path.isfile(cand):
                    return cand
            up = os.path.dirname(cur)
            if up == cur:
                break
            cur = up
    return ''


# ---------------------------------------------------------------- L5 entry

def run(args) -> int:
    started = int(np.datetime64('now', 's').astype(np.int64))
    t0 = os.times().elapsed
    guard = load_module('guard_v9g_news_drift', args.guard)
    ref_coin = args.ref_coin.strip()
    if ref_coin not in guard.COINS:   # ruling news_drift_4 point 1: the reference coin for btc_prior_bps, refused before any read
        raise Stop(2, f'REFUSED: --ref-coin {ref_coin} is not in guard_v9g COINS')
    coins, days, ok = admit(args.coins, args.days, guard)
    base, per = read_cost(args.cost_line)
    cost = dict(per, **{'': base})
    ad = load_module('adapters_v1', os.path.join(args.class_code, 'adapters_v1.py'), args.class_code)
    market = str(ad.MARKET)
    read_days = sorted(set(days) | {day_of_s(day0_of(d) + 2 * DAY_S) for d in days if day_of_s(day0_of(d) + 2 * DAY_S) in ok})
    counts: dict[str, int] = {'days_asked': len(days), 'days_read': len(read_days)}
    tables, flags, inputs = [], [], []
    for d in read_days:
        t, p = read_class_day(args.class_root, args.cache, d)
        tables.append(t)
        flags.append(np.full(t.num_rows, d in days, dtype=bool))
        inputs.append(p)
    rows = pa.concat_tables(tables)
    tone, tone_paths = read_tones(args, read_days)
    inputs += tone_paths
    split_year = max(int(str(d)[:4]) for _c, d in ((c, day_int(x)) for c, x in guard.ALLOWED_CD))
    st = stories(rows, np.concatenate(flags), coins, set(guard.COINS), market, tone, counts)
    prices = Prices(guard)
    ev = events(st, coins, market, prices, cost, split_year, counts, ref_coin) if st else {}
    pool_rows, pool = matched_pools(ev, coins, days, prices, cost, split_year)
    if ev:
        matched_per_event(ev, pool)
    tab = table_cells(ev, coins)
    verdicts = {(r['checkpoint_min'], r['state'], r['direction']): r['verdict'] for r in tab
                if r['cut'] == 'ALL' and r['coin'] == 'ALL' and r['horizon_min'] == 240}
    falls = big_falls(ev, coins, days, prices, verdicts)
    counts['cells'] = len(tab)
    outs = {'EVENTS': events_table(ev),
            'MATCHED': rows_table(MATCHED_COLS, pool_rows, ['coin', 'half', 'direction', 'state', 'horizon_min']),
            'TABLE': rows_table(TABLE_COLS, tab, ['cut', 'value', 'checkpoint_min', 'state', 'direction', 'horizon_min', 'coin']),
            'BIG_FALLS': rows_table(FALL_COLS, falls, ['coin', 'fall_start', 'story_id']),
            'COUNTS': pa.table({'name': pa.array(sorted(counts), pa.string()),
                                'value': pa.array([counts[k] for k in sorted(counts)], pa.int64())})}
    os.makedirs(args.out, exist_ok=True)
    for name, t in outs.items():
        pq.write_table(t, os.path.join(args.out, f'{name}.parquet'))
    run_receipt(args.out, started, os.times().elapsed - t0, inputs, tab)
    print(f'news_drift: {counts.get("events", 0)} events, {len(tab)} cells, written to {args.out}')
    return 0


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        return run(args)
    except Stop as e:
        print(str(e), file=sys.stderr)
        return e.code


if __name__ == '__main__':
    sys.exit(main())
