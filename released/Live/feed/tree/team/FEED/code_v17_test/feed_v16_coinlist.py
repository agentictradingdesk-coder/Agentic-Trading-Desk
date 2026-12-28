"""feed_v16_coinlist (team/FEED, FEED V1_6 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_6 s2.1, B08, kit row 2): the ONE coin-list admission.
admit_coinlist(tsv_path, keep_list, removals=(), limits=None) -> Admitted or raises CoinlistRefused(code, detail). The build and the live
layer import this same function by sha16. Clocks come only from the .ok (sha16, committed_at_ns, effective_from_utc); file mtime is never
used. governing(admitted_lists, t_ns) -> the list in effect at t (latest effective_from at or before t), or None (COINLIST_MISSING).
Stdlib only. No socket, no write."""
import collections, hashlib, os, re

COLUMNS = ('coin', 'binance_symbol', 'hl_name', 'stage', 'first_week')
STAGES = ('RECORD_ONLY', 'ROSTER', 'KEEP')
DAY_NS = 86400 * 10**9
SYMBOL_RX = re.compile(r'^[0-9A-Z]{2,20}USDT$')

Admitted = collections.namedtuple('Admitted', 'path sha16 committed_at_ns effective_from_ns rows')


class CoinlistRefused(Exception):
    def __init__(self, code, detail=''):
        Exception.__init__(self, '%s: %s' % (code, detail)); self.code = code; self.detail = detail


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def monday_from_name(path):
    m = re.search(r'COINLIST_(\d{8})\.tsv$', os.path.basename(path))
    if not m:
        raise CoinlistRefused('BAD_NAME', path)
    return m.group(1)


def utc_midnight_ns(yyyymmdd):
    import calendar, datetime
    d = datetime.datetime.strptime(yyyymmdd, '%Y%m%d')
    if d.weekday() != 0:
        raise CoinlistRefused('NOT_MONDAY', yyyymmdd)
    return calendar.timegm(d.timetuple()) * 10**9


def effective_from_ns(monday_ns, committed_at_ns):
    """Monday 00:00 if committed at or before it, else the first 00:00Z strictly after committed_at (s2.1)."""
    if committed_at_ns <= monday_ns:
        return monday_ns
    return (committed_at_ns // DAY_NS + 1) * DAY_NS


def read_ok(ok_path):
    """the .ok: three lines key<TAB>value: sha16, committed_at_ns, effective_from_utc_ns. Anything else refuses."""
    if not os.path.isfile(ok_path):
        raise CoinlistRefused('NOT_COMMITTED', ok_path)
    kv = {}
    with open(ok_path) as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            k, _, v = line.partition('\t')
            if k in kv or not _:
                raise CoinlistRefused('BAD_OK', line)
            kv[k] = v
    if set(kv) != {'sha16', 'committed_at_ns', 'effective_from_utc_ns'}:
        raise CoinlistRefused('BAD_OK', sorted(kv))
    try:
        return kv['sha16'], int(kv['committed_at_ns']), int(kv['effective_from_utc_ns'])
    except ValueError:
        raise CoinlistRefused('BAD_OK', 'non-integer clock')


def parse_rows(raw):
    lines = raw.decode('utf-8').split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    if not lines or tuple(lines[0].split('\t')) != COLUMNS:
        raise CoinlistRefused('BAD_COLUMNS', lines[0] if lines else '')
    rows = []
    for n, line in enumerate(lines[1:], 2):
        f = line.split('\t')
        if len(f) != len(COLUMNS):
            raise CoinlistRefused('BAD_ROW', 'line %d' % n)
        rows.append(dict(zip(COLUMNS, f)))
    return rows


def admit_coinlist(tsv_path, keep_list, removals=(), limits=None):
    """keep_list: the pinned keep-list coins; removals: coins the owner removed from KEEP (KEEP_REMOVALS rows);
    limits: {'binance_max': n, 'hl_max': n} from the venue limits (s2.3), applied to ALL rows, RECORD_ONLY included."""
    ok_sha, committed, eff = read_ok(tsv_path[:-4] + '.ok')
    with open(tsv_path, 'rb') as f:
        raw = f.read()
    if sha16_bytes(raw) != ok_sha:
        raise CoinlistRefused('SHA_MISMATCH', tsv_path)
    want = effective_from_ns(utc_midnight_ns(monday_from_name(tsv_path)), committed)
    if want != eff:
        raise CoinlistRefused('EFFECTIVE_MISMATCH', '%d != %d' % (eff, want))
    rows = parse_rows(raw)
    seen = {'coin': set(), 'binance_symbol': set(), 'hl_name': set()}
    for r in rows:
        if r['stage'] not in STAGES:
            raise CoinlistRefused('BAD_STAGE', r['coin'] + ' ' + r['stage'])
        if not SYMBOL_RX.match(r['binance_symbol']):
            raise CoinlistRefused('BAD_SYMBOL', r['binance_symbol'])
        for k in seen:
            v = r[k]
            if k == 'hl_name' and v == '':
                continue
            if v in seen[k]:
                raise CoinlistRefused('DUPLICATE_' + k.upper(), v)
            seen[k].add(v)
    keep_rows = {r['coin'] for r in rows if r['stage'] == 'KEEP'}
    missing = sorted(set(keep_list) - set(removals) - keep_rows)
    if missing:
        raise CoinlistRefused('KEEP_DROPPED', ','.join(missing))
    if limits:
        if len(rows) > limits.get('binance_max', len(rows)):
            raise CoinlistRefused('OVER_LIMIT_BINANCE', str(len(rows)))
        n_hl = sum(1 for r in rows if r['hl_name'])
        if n_hl > limits.get('hl_max', n_hl):
            raise CoinlistRefused('OVER_LIMIT_HL', str(n_hl))
    return Admitted(tsv_path, ok_sha, committed, eff, tuple(rows))


def governing(admitted, t_ns):
    """the admitted list in effect at t_ns; None means COINLIST_MISSING (first start)."""
    best = None
    for a in admitted:
        if a.effective_from_ns <= t_ns and (best is None or a.effective_from_ns > best.effective_from_ns):
            best = a
    return best


def used_by_build_and_live(a):
    return [r for r in a.rows if r['stage'] in ('ROSTER', 'KEEP')]


def recorded_by_feed(a, keep_list=()):
    """all stages; with no admitted list (a is None) the feed records the keep-list only (s2.1 first start)."""
    if a is None:
        return [{'coin': c, 'stage': 'KEEP'} for c in keep_list]
    return list(a.rows)
