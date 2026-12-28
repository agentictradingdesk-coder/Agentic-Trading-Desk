#!/usr/bin/env python3
"""u2_lab3day.py (UI, 21 Oct 2026; kanban 6.2; ADR_DAYTAB_LAB3_V1 f30625f0; tests test_u2_lab3day_v1.py): THE DAY TAB'S PAYLOAD FROM
lab_days.

ONE READER: lab3.days.Days(LAB_DAYS, 'check') (values, rows, reasons, words, parts, indexes), lab3.tb (PCT tables, BAND), lab3.bins (the
PRICE part); ONE NAMES TABLE: lab3.catalog.Catalog() on team/LAB3/METRICS_V1.tsv. No other file is opened for a value or a name; the one
exception is DAYTAB_OPENING_PICKS_V1.tsv beside this file (the opening picks, made once by opening_picks_v1.py, LAB1 12:12:14Z Q3).
THE PAYLOAD keeps today's keys (u2_read.l0b_day_page, mode 'L0B'), so static/dayone.js draws it: ids stay '<P>:<rest>' (code
'<P>.<rest>'), so the owner's saved sets and links keep working; the names shown are METRICS' (short, meaning, read_as, use_may,
use_never); 'source': 'lab_days' says where it came from.
NOTHING HERE MAKES A NUMBER: the clock form is decoded into rows (ADR section 5: one row per new answering point, as_of = t_k - o), a
float printed as its shortest text, a band's p shown as stored. Every refusal of lab3 is shown as its named word with lab3's sentence.
READ-ONLY. PAPER F258."""
import collections, csv, datetime, hashlib, math, os, sys, threading, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB3_CODE = os.environ.get('U2_LAB3_CODE', '')          # the settings (UI2 TOOL V2: no machine path in code)
LAB_DAYS = os.environ.get('U2_LAB_DAYS', '')
PICKS = os.environ.get('U2_DAYTAB_PICKS') or os.path.join(HERE, 'DAYTAB_OPENING_PICKS_V1.tsv')
DROPPED = os.environ.get('U2_DAYTAB_DROPPED') or os.path.join(HERE, 'DAYTAB_DROPPED_V1.tsv')   # DROP V1 (31 Oct 2026)
PURPOSE = 'check'                     # the owner 13:36 Berlin: every produced day up to today; the Lab tab stays 'research' (ARCH 14.4)
US = 1_000_000
MAX_SERIES = 60
ADR = 'ADR_DAYTAB_LAB3_V1'
PRICE_ROLES = (('close', 'C13.S01'), ('high', 'C13.S02'), ('low', 'C13.S03'), ('mid', 'C13.S05'))
PRICE_FROM = ('UI_NUMBERS_INTERFACE_V1.md 74f0a69142276d79 line 1714 (V1.50 RIDER 3): S01 the close as the line, S02 and S03 the '
              'minute\'s high and low as its band, S05 the mid beside; read from lab_days')
BIN_ROLES = (('close', 'px'), ('high', 'hi'), ('low', 'lo'))
NOT_IN = 'NOT_IN_LAB_DAYS'
WORDS = {'NotBuilt': 'NOT_BUILT', 'Duplicate': 'DUPLICATE', 'StaleInput': 'STALE_INPUT', 'BlockChanged': 'BLOCK_CHANGED',
         'Refused': 'REFUSED', 'WrongKind': 'WRONG_KIND', 'BadBins': 'BAD_BINS'}
TAGS_UNITS = ('word', 'flag', 'timestamp_us')
STEPS_UNITS = ('count', 'coins_qty')
I64MIN = -9223372036854775808


# ---------------------------------------------------------------- the reader, the catalog
_MODS = []
_LOCK = threading.RLock()             # one answer at a time: the kept parts below are shared by the server's request threads


def _lab3():
    """lab3's reader, band and price readers and catalog, imported once"""
    if not _MODS:
        with _LOCK:
            if not _MODS:
                if LAB3_CODE not in sys.path:
                    sys.path.append(LAB3_CODE)
                from lab3 import days as DY, tb as TB, bins as BN, catalog as CA, asof as AS
                _system_pool()
                _MODS.extend([DY, TB, BN, CA, AS])
    return _MODS[:4]


POOL = []


def _system_pool():
    """Arrow's memory from the system allocator, for this process (the SLIP of 13:27:40Z; J36371, J36373 on the real server: the
    default pool (mimalloc on macOS) killed the server in a request thread after an earlier request's thread had ended; with
    ARROW_DEFAULT_MEMORY_POOL=system the same landed files answered 50 of 50). Only this module uses pyarrow in the UI2 server."""
    import pyarrow as pa
    try:
        pa.set_memory_pool(pa.system_memory_pool())
        POOL[:] = [pa.default_memory_pool().backend_name]
    except Exception as ex:                                    # noqa: BLE001  (said on every payload, never silent)
        POOL[:] = ['NOT SET: %s: %s' % (type(ex).__name__, ex)]


def _asof():
    """lab3.asof: the value text and reason text rules, imported, never retyped (LAB1 12:23:45Z item 1, rule 32)"""
    _lab3()
    return _MODS[4]


_CAT = {}


def catalog():
    """lab3.catalog.Catalog() (METRICS_V1 and the old-to-new names), read again when either file changes"""
    _, _, _, CA = _lab3()
    key = []
    for p in (CA.METRICS, CA.OLD_TO_NEW):
        try:
            st = os.stat(p); key.append((p, st.st_mtime_ns, st.st_size))
        except OSError:
            key.append((p, None, None))
    key = tuple(key)
    with _LOCK:
        if key not in _CAT:
            _CAT.clear(); _CAT[key] = CA.Catalog()
        return _CAT[key]


def wrap(v, read_from, fold=None):
    out = {'v': v, 'read_from': read_from}
    if fold:
        out['fold'] = fold
    return out


def card(word, why, read_from, show=None):
    return {'word': word, 'why': why, 'read_from': read_from, 'show': show or '%s' % word}


def refusal(ex, read_from):
    """a lab3 refusal as its named word and lab3's own sentence; never blank, never 'no value'"""
    w = WORDS.get(type(ex).__name__, 'BREAK')
    return card(w, str(ex), read_from, show='%s<%s>' % (w, type(ex).__name__))


def split_code(code):
    """'A1.S01' -> ('A1', 'S01'); 'X1.RETX.S01' -> ('X1.RETX', 'S01'); 'LAB.CHOP_LONG' -> ('LAB', 'CHOP_LONG')"""
    s = code.split('.')
    if s[0] == 'X1' and len(s) > 2:
        return 'X1.' + s[1], '.'.join(s[2:])
    return s[0], '.'.join(s[1:])


def parse_id(sid):
    """'<P>:<rest>[@MARKET]' -> (code, market); None when it is not an id"""
    if ':' not in sid:
        return None
    mk = sid.endswith('@MARKET')
    body = sid[:-7] if mk else sid
    p, rest = body.split(':', 1)
    if not p or not rest:
        return None
    return p + '.' + rest, mk


def vtext(x):
    """a stored float as text by lab3.asof.value_text with kind 2 (WHOLE: an integral value as an integer, any other by repr): the clock
    form keeps no value kind; NaN (no value) is ''"""
    x = float(x)
    if math.isnan(x):
        return ''
    return _asof().value_text(2, int(np.array([x], np.float64).view(np.uint64)[0]), None)


def stale_split(why):
    """lab3.asof.reason_text folds stale into the reason; split it back with lab3's own texts (never typed): -> (reason, '1' | '0')"""
    AS = _asof()
    alone, suffix = AS.reason_text('', 1), AS.reason_text('x', 1)[1:]
    if why == alone:
        return '', '1'
    if suffix and why.endswith(suffix):
        return why[:-len(suffix)], '1'
    return why, '0'


def day0(D):
    return int(datetime.datetime.strptime(str(D), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def hms(us, d0):
    s = (int(us) - d0) / US
    return '%02d:%02d:%05.2f' % (int(s // 3600), int(s % 3600 // 60), s % 60)


# ---------------------------------------------------------------- the days
_IX = collections.OrderedDict()       # (index path, mtime_ns, size, inode) -> the parsed index (lab3.days' own parse), 400 kept


def answer_days(root):
    """lab3.days.Days(root, 'check') that keeps, for ONE answer, each day's part list, and reuses a part's parsed index while its
    file is the same (path, mtime_ns, size, inode): the same reader and the same sha16 checks on every block"""
    DY = _lab3()[0]

    class AnswerDays(DY.Days):
        def parts(self, day):
            pl = self.__dict__.setdefault('_pl', {})
            if day not in pl:
                pl[day] = DY.Days.parts(self, day)
            return pl[day]

        def index(self, day, part):
            key0 = (str(day), part)
            if key0 in self._ix:
                return self._ix[key0]
            p = os.path.join(self.root, 'day=%s' % day, part, 'index.json')
            st = os.stat(p); key = (p, st.st_mtime_ns, st.st_size, st.st_ino)
            hit = _IX.get(key)
            if hit is None:
                hit = DY.Days.index(self, day, part)
                _IX[key] = hit
                while len(_IX) > 400:
                    _IX.popitem(last=False)
            else:
                _IX.move_to_end(key)
            self._ix[key0] = hit
            return hit
    return AnswerDays(root, PURPOSE)


_SEEN = {}                            # root -> {day: True} once a day holds a part (parts are replaced by rename, never removed)


def offered(dy):
    """every day=D folder holding at least one part, newest included (purpose 'check' refuses none)"""
    seen = _SEEN.setdefault(dy.root, {})
    out = []
    for d in dy.days():
        if seen.get(d) or dy.parts(d):
            seen[d] = True; out.append(d)
    return out


class Day:
    """one day's parts and their indexes, read once an answer; sig = the parts and their index sha16s (the key of every cache)"""
    def __init__(self, dy, D):
        self.dy, self.D = dy, str(D)
        self.ix, self.refused = {}, {}                                    # DAYSTALE V1 (a refused index must not break
        for pt in dy.parts(self.D):                                       # the whole page): a part whose index lab3 refuses is
            try:                                                          # left out with its word, never the whole page
                self.ix[pt] = dy.index(self.D, pt)
            except Exception as ex:
                if type(ex).__name__ not in WORDS:
                    raise
                self.refused[pt] = refusal(ex, os.path.join(dy.root, 'day=%s' % self.D, pt))
        self.parts = [pt for pt in dy.parts(self.D) if pt in self.ix]
        self.sig = ((dy.root, self.D) + tuple((pt, self.ix[pt].get('_sha16', '')) for pt in self.parts)
                    + tuple(('REFUSED', pt) for pt in sorted(self.refused)))
        self.folder = os.path.join(dy.root, 'day=%s' % self.D)
        self.value = [pt for pt in self.parts if not pt.startswith('TAIL.') and self.ix[pt].get('readings')]
        self.where = {}                                                   # code -> its part (the value parts only)
        for pt in self.value:
            for c in self.ix[pt]['readings']:
                self.where.setdefault(c, []).append(pt)

    def rf(self, pt, code=None):
        s = '%s/%s/index.json@%s' % (self.folder, pt, self.ix[pt].get('_sha16', ''))
        return s + ('::readings[%s]' % code if code else '')

    def coins(self):
        src = self.value or [pt for pt in self.parts if self.ix[pt].get('coins')]
        cs = set()
        for pt in src:
            cs |= set(self.ix[pt].get('coins') or [])
        return (['MARKET'] if 'MARKET' in cs else []) + sorted(cs - {'MARKET'})

    def reading(self, code):
        pts = self.where.get(code) or []
        return (pts[0], self.ix[pts[0]]['readings'][code]) if len(pts) == 1 else (None, None)


# ---------------------------------------------------------------- the names
def row_of(scope, coin):
    """the row a code's value lives under: 'market' -> MARKET; a coin name (BTC) -> that coin; else the coin itself"""
    sc = (scope or 'coin').strip()
    if sc == 'market':
        return 'MARKET'
    if sc in ('coin', 'coin+market', ''):
        return coin
    return sc


def spaced(short):
    """ONE DISPLAY RULE for a name (LAB1 12:56:01Z: a short showed with '_' in the values and with spaces on the charts): every '_' of a METRICS short shows as a
    space, digits included. The short itself stays in nsyn (search) and the code in every hover."""
    return short.replace('_', ' ')


def forget():
    """empty every kept answer part (series, names, fires, indexes, PCT): the next answer reads lab_days again"""
    with _LOCK:
        for c in (_SER, _NAMES, _FIRES, _IX, _PCT, _PCTROW, _FRESH, _CAT, _SEEN):
            c.clear()


def is_variant(code):
    return any(x.endswith('_off') for x in code.split('.')[1:])


def base_of(code):
    return '.'.join(x for x in code.split('.') if not x.endswith('_off'))


def item(day, cat, code, pt, r, market):
    ln = cat.lines.get(code) or {}
    p, rest = split_code(code)
    unit = ln.get('unit', ''); scope = ln.get('scope', 'coin')
    word = r.get('value_kind') == 'WORD'
    kind = 'word' if word else ('count' if unit in STEPS_UNITS else 'flag' if unit == 'flag' else 'stamp' if unit == 'timestamp_us' else 'number')
    grp = unit or 'NOT-IN-CATALOGUE'
    if scope not in ('coin', 'coin+market', 'market', '') and not market:
        grp = '%s:%s' % (scope, grp)
    sw = is_variant(code)
    it = {'p': p, 'name': rest, 'id': '%s:%s%s' % (p, rest, '@MARKET' if market else ''), 'code': code, 'part': pt,
          'rows': (r.get('shape') or [0, 0])[-1], 'sw': sw, 'role': 'metric', 'group': grp,
          'group_label': ('%s · ' % scope if grp.startswith(scope + ':') else '') + (ln.get('unit_text') or grp),
          'kind': kind, 'unit': unit, 'unit_source': 'METRICS', 'scope': scope, 'label': ln.get('card_name', ''), 'setting': rest,
          'variant_of': (ln.get('base_code') or base_of(code)) if sw else '', 'cat': 'ROW' if ln else 'NOT-IN-CATALOGUE',
          'read_from': day.rf(pt, code), 'clk': 'STEP_%sS' % r.get('step'), 'cells': [],
          'plain': spaced(ln.get('short') or code), 'nmean': ln.get('meaning', ''), 'ngroup': ln.get('layer', ''),
          'nsyn': ' '.join(x for x in (ln.get('old_names', ''), code, ln.get('card_name', ''), ln.get('short', '')) if x),
          'nnamed': bool(ln), 'nwhy': '' if ln else 'not in METRICS_V1: shown by its code', 'note': ln.get('read_as', ''),
          'use_may': ln.get('use_may', ''), 'use_never': ln.get('use_never', ''), 'layer': ln.get('layer', ''),
          'vk': ['variant', 'switched off: %s' % ', '.join(x[:-4].replace('_', ' ') for x in code.split('.')[1:] if x.endswith('_off'))] if sw else None}
    if market:
        it['market'] = True
    return it


_NAMES = collections.OrderedDict()    # (day sig, catalog sha16, coin) -> names; 32 kept


def names_of(day, cat, coin):
    key = (day.sig, cat.sha16, coin)
    if key not in _NAMES:
        _NAMES[key] = _names_of(day, cat, coin)
        while len(_NAMES) > 32:
            _NAMES.popitem(last=False)
    return _NAMES[key]


def _names_of(day, cat, coin):
    """the codes the day holds for the coin (its row has rows that day), METRICS order; market codes beside as '@MARKET'"""
    order = {c: i for i, c in enumerate(cat.lines)}
    out = []
    for code, pts in day.where.items():
        if len(pts) != 1:
            continue
        pt = pts[0]; r = day.ix[pt]['readings'][code]
        if r.get('kind', 'CLOCK') != 'CLOCK':
            continue                                                          # ROWS codes are fire rows, never a chart line
        held = set(r.get('coins_with_rows') or [])
        scope = (cat.lines.get(code) or {}).get('scope', 'coin')
        if coin == 'MARKET':
            if 'MARKET' in held and scope in ('market', 'coin+market'):
                out.append(item(day, cat, code, pt, r, False))
            continue
        if scope == 'market':
            if 'MARKET' in held:
                out.append(item(day, cat, code, pt, r, True))
            continue
        if row_of(scope, coin) in held:
            out.append(item(day, cat, code, pt, r, False))
        if scope == 'coin+market' and 'MARKET' in held:
            out.append(item(day, cat, code, pt, r, True))
    out.sort(key=lambda it: (order.get(it['code'], 10 ** 6), it['code'], bool(it.get('market'))))
    return out


def groups_of(names, cat):
    rank = {}
    for c, ln in cat.lines.items():
        rank.setdefault(ln.get('unit', ''), len(rank))
    g = collections.OrderedDict()
    for it in names:
        x = g.setdefault(it['group'], {'key': it['group'], 'label': it['group_label'], 'n': 0})
        x['n'] += 1

    def where(x):
        k = x['key']
        if ':' in k:
            return 10 ** 5 + rank.get(k.split(':', 1)[1], 10 ** 4)
        return rank.get(k, 10 ** 6)
    return sorted(g.values(), key=where)


def name_groups_of(names):
    seen = collections.OrderedDict()
    for it in names:
        seen[it['ngroup']] = seen.get(it['ngroup'], 0) + 1
    return [{'id': k, 'title': k or 'not in METRICS', 'one_line': '%d metrics of layer %s (METRICS layer)' % (n, k or '-')}
            for k, n in seen.items()]


PWORDS = os.environ.get('U2_PRODUCER_WORDS') or os.path.join(HERE, 'PRODUCER_WORDS_V1.tsv')
_PW = {}


def producer_words():
    """PRODUCER_WORDS_V1.tsv beside this module: the plain name of each producer group (the owner 22:11 Berlin, 22 Oct), read again
    when it changes; {} when absent (the code is shown, as before)"""
    try:
        st = os.stat(PWORDS)
    except OSError:
        return {}
    key = (st.st_mtime_ns, st.st_size)
    if _PW.get('key') != key:
        with open(PWORDS, newline='') as f:
            rows = list(csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'))
        fams = []
        for r in rows:
            if r.get('family') and r['family'] not in fams:
                fams.append(r['family'])
        _PW.clear(); _PW.update(key=key, by={r['producer']: r['name'] for r in rows if r.get('producer') and r.get('name')},
                                fam={r['producer']: r['family'] for r in rows if r.get('producer') and r.get('family')}, order=fams)
    return _PW['by']


def regroup(names):
    """THE LIST'S TOP GROUPS BY MEANING: each name's ngroup = its producer's family in PRODUCER_WORDS_V1.tsv (else 'Other'); -> the groups in the
    table's order, in name_groups_of's shape"""
    producer_words()
    fam = _PW.get('fam') or {}
    if not fam:
        return name_groups_of(names)
    n = collections.Counter()
    for it in names:
        it['ngroup'] = fam.get(it['p'], 'Other')
        n[it['ngroup']] += 1
    order = [f for f in (_PW.get('order') or []) if n[f]] + (['Other'] if n['Other'] else [])
    return [{'id': f, 'title': f, 'one_line': '%d values about %s' % (n[f], f.lower())} for f in order]


def plain_producer(p):
    """'C2' -> 'The coin against BTC · C2'; a producer the table does not name keeps its code"""
    w = producer_words().get(p)
    return '%s · %s' % (w, p) if w else p


def pwords_of(day, cat, names):
    out = {}
    for it in names:
        p = it['p']
        if p in out:
            continue
        cards = sorted({(cat.lines.get(x['code']) or {}).get('card', '') for x in names if x['p'] == p} - {''})
        rf = day.rf(it['part'])
        out[p] = {'name': wrap(plain_producer(p), PWORDS), 'registry_name': wrap(p, rf),
                  'meaning': wrap('%s: %d codes in part %s' % (p, sum(1 for x in names if x['p'] == p), it['part']), rf),
                  'what': wrap('cards: %s' % (', '.join(cards) or 'none named'), 'METRICS_V1 card column'),
                  'settings': card(NOT_IN, 'the new catalog names each code alone (short, meaning, read_as); there is no settings '
                                   'table of columns', 'METRICS_V1')}
    return out


def picks_of(names, path=PICKS):
    """the opening picks (LAB1 12:12:14Z Q3): per rider group, the first n candidates the coin holds; a group with none, the first n
    codes of its FALLBACK unit; -> (ids, spec)"""
    if not os.path.exists(path):
        return [], card('ABSENT', 'the opening picks table is not beside the module', path)
    with open(path, newline='') as f:
        lines = [l for l in f if not l.startswith('#')]
    rows = list(csv.DictReader(lines, delimiter='\t'))
    n = int(next(r['short'] for r in rows if r['kind'] == 'N'))
    have = {it['code']: it['id'] for it in names if not it.get('market') and not it['sw']}
    groups = [r['group'] for r in rows if r['kind'] == 'FALLBACK']
    out = []
    for g in groups:
        got = [have[r['code']] for r in rows if r['kind'] == 'PICK' and r['group'] == g and r['code'] in have][:n]
        if not got:
            u = next(r['unit'] for r in rows if r['kind'] == 'FALLBACK' and r['group'] == g)
            got = [it['id'] for it in names if it['unit'] == u and not it.get('market') and not it['sw']][:n]
        out += [x for x in got if x not in out]
    with open(path, 'rb') as f:
        sha = hashlib.sha256(f.read()).hexdigest()[:16]
    return out, wrap({'groups': groups, 'n': n}, '%s@%s' % (path, sha))


# ---------------------------------------------------------------- DROP V1: a producer the owner dropped is ABSENT BY DESIGN
# LAYERS 03:19:13Z 31 Oct 2026 (FOR UI): "from the day 20261031 the nightly makes no BASE.Y3, TAIL.Y3, BAND.BASE.Y3 and no engine fires
# (131 parts, not 134). Please show the Y3 parts as absent from 31 Oct, not as a failed build." One table beside this file says which.
MON3 = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def day_text(d):
    d = str(d)
    return '%d %s %s' % (int(d[6:8]), MON3[int(d[4:6]) - 1], d[:4])


def dropped_of(D, path=None):
    """the rows of DAYTAB_DROPPED_V1.tsv in force on day D (from_day <= D) -> wrap([...]); a table that cannot be read -> its card
    (the page never falls on it; nothing is then said DROPPED)"""
    path = path or DROPPED
    if not os.path.exists(path):
        return card('ABSENT', 'the dropped producers table is not beside the module: nothing is said DROPPED', path)
    try:
        with open(path, 'rb') as f:
            raw = f.read()
        rows = list(csv.DictReader([l for l in raw.decode('utf-8').splitlines() if l.strip() and not l.startswith('#')], delimiter='\t'))
        on = []
        for r in rows:
            fd = r['from_day'].strip()
            if len(fd) != 8 or not fd.isdigit() or not r['producer'].strip():
                raise ValueError('row %r: producer and an 8-digit from_day needed' % r)
            if int(str(D)) >= int(fd):
                on.append({'producer': r['producer'].strip(), 'parts': [x for x in r['parts'].split(',') if x],
                           'fires': r['fires'].strip() == 'yes', 'from_day': fd, 'from_text': day_text(fd),
                           'ruling': r['ruling'], 'source': r['source']})
    except (KeyError, ValueError, AttributeError, UnicodeDecodeError) as ex:
        return card('REFUSED', 'the dropped producers table cannot be read (%s): nothing is said DROPPED' % ex, path)
    return wrap(on, '%s@%s' % (path, hashlib.sha256(raw).hexdigest()[:16]),
                'the producers the nightly stops making by the owner\'s ruling, in force on %s: their parts ABSENT BY DESIGN' % D)


def dropped_id(sid, prods):
    """True when the id's code belongs to a dropped producer ('<P>:<rest>', or a TAIL.<P> code)"""
    pid = parse_id(sid)
    if not pid or not prods:
        return False
    code = pid[0]
    return any(code.startswith(p + '.') or code.startswith('TAIL.' + p + '.') for p in prods)


# ---------------------------------------------------------------- a series, decoded from the clock form
LISTS = ('v', 'as_of_us', 'known_at_us', 'stale', 'empty_reason', 'flags', 'a')


def refused(out, c):
    """a series that cannot be read: its card and NO value lists (dayone.js draws the card only where s.v is absent)"""
    for k in LISTS:
        out.pop(k, None)
    out['card'] = c; out['fifths'] = c
    return out


_SER = collections.OrderedDict()      # (day sig, catalog sha16, id, coin) -> a decoded series; 64 kept (each answer reads the same files)


def _stamps(day, sid):
    """the (mtime_ns, size) of the code's block files: a block changed under an unchanged index is read again (and refused by lab3)"""
    pid = parse_id(sid)
    pt, r = day.reading(pid[0]) if pid else (None, None)
    if pt is None:
        return ()
    out = []
    for f in sorted(r.get('files') or {}):
        try:
            st = os.stat(os.path.join(day.folder, pt, '%s.%s.lz4' % (pid[0], f))); out.append((f, st.st_mtime_ns, st.st_size))
        except OSError:
            out.append((f, None, None))
    return tuple(out)


def series_of(day, cat, coin, sid, TB, DY, stats):
    pf = pct_fresh(day, TB)                                               # DAYSTALE V1: a PCT input remade on another day changes no
    key = (day.sig, cat.sha16, sid, coin, _stamps(day, sid), None if pf is None else str(pf))   # part of this day: said in the key
    hit = _SER.get(key)
    if hit is not None:
        _SER.move_to_end(key); stats['cached'] = stats.get('cached', 0) + 1
        return hit
    out = _series_of(day, cat, coin, sid, TB, DY, stats)
    f = out.get('fifths')
    if isinstance(f, dict) and f.get('band') and f.get('pct') is None and pct_refused(f.get('pct_from')):
        return out                                                        # a refused PCT is never kept: read again next answer
    _SER[key] = out
    while len(_SER) > 64:
        _SER.popitem(last=False)
    return out


def _series_of(day, cat, coin, sid, TB, DY, stats):
    pid = parse_id(sid)
    code, market = pid
    p, rest = split_code(code)
    ln = cat.lines.get(code) or {}
    rowc = 'MARKET' if market else row_of(ln.get('scope', 'coin'), coin)
    out = {'id': sid, 'p': p, 'name': rest, 'code': code, 'coin': rowc, 'v': [], 'as_of_us': [], 'known_at_us': [], 'stale': [],
           'empty_reason': [], 'flags': [], 'a': [], 'rows': 0, 'n_grid': 0, 'n_event': 0, 'unknown': {},
           'health': card(NOT_IN, 'no HEALTH code in METRICS_V1 (0 rows): a day health is not in lab_days; each value\'s own '
                          'reason (e) and age (a) are shown instead', 'METRICS_V1')}
    if market:
        out['market'] = True
    pt, r = day.reading(code)
    if pt is None:
        why = ('%s %s: no part of %s holds this code that day' % (code, day.D, day.folder) if not day.where.get(code)
               else '%s %s: held by parts %s' % (code, day.D, ', '.join(day.where[code])))
        return refused(out, card('NOT_BUILT' if not day.where.get(code) else 'DUPLICATE', why + ': refused, never served as no value', day.folder))
    rf = '%s::row %s' % (day.rf(pt, code), rowc)
    out.update(read_from=rf, file=os.path.join(day.folder, pt), sha16=day.ix[pt].get('_sha16', ''), part=pt,
               edition='lab_days part %s, FORMAT edition %s' % (pt, (day.ix[pt].get('format') or {}).get('edition', '')),
               edition_sha16=day.ix[pt].get('_sha16', ''), banner=wrap('lab_days part %s, built %s' % (pt, day.ix[pt].get('built_utc', '')), rf))
    word = r.get('value_kind') == 'WORD'
    unit = ln.get('unit', '')
    out['draw'] = 'tags' if (word or unit in TAGS_UNITS) else 'steps' if unit in STEPS_UNITS else 'line'
    out['draw_why'] = ('METRICS unit %s, index value_kind %s: %s' % (unit or '-', r.get('value_kind'),
                       {'tags': 'a tag strip, never a chart', 'steps': 'drawn as steps', 'line': 'one line, broken at every EMPTY value'}[out['draw']]))
    step = r.get('step')
    out['clock'] = {'ruled': 'STEP_%sS' % step, 'why': 'the code\'s clock in lab_days: column k = the value as known at D + %s s x k '
                    '(index step; METRICS clock %s)' % (step, ln.get('clock', '-')), 'from': rf}
    if rowc not in set(r.get('coins_with_rows') or []):
        return refused(out, card('NO_ROWS', '%s %s: part %s holds the code; row %s has no row of it that day (index coins_with_rows)'
                                 % (code, day.D, pt, rowc), rf, show='NO-ROWS<%s>' % rowc))
    try:
        vf = 'w' if word else 'v'
        flds = [vf, 'a', 'e', 'o'] + (['k'] if r.get('exact_k') else [])
        A = {f: day.dy.read(code, f, [day.D], [rowc])[0, 0] for f in flds}
        reasons = day.dy.reasons(code, day.D)
        words = day.dy.words(code, day.D) if word else []
    except Exception as ex:                                               # lab3's refusals, named
        if type(ex).__name__ not in WORDS:
            raise
        return refused(out, refusal(ex, rf))
    stats['blocks'] += len(flds)
    n = A['o'].shape[0]; d0 = day0(day.D)
    t = d0 + np.arange(n, dtype=np.int64) * int(step) * US
    o = A['o']; known = o != I64MIN
    asof = np.where(known, t - np.where(known, o, 0), I64MIN)
    new = known.copy()
    new[1:] &= asof[1:] != asof[:-1]
    ks = np.flatnonzero(new)
    unk = collections.Counter()
    for k in np.flatnonzero(~known):
        e = int(A['e'][k]); unk[reasons[e] if 0 <= e < len(reasons) else ('ABSENT' if e == 255 else 'REASON_%d' % e)] += 1
    out['unknown'] = dict(unk)
    vv = A[vf][ks]; ee = A['e'][ks]; kk = A.get('k')
    if word:                                                              # a word id -> its text (Days.words)
        wt = {w: (words[w] if 0 <= w < len(words) else '') for w in np.unique(vv).tolist()}
        V = [wt[w] for w in vv.tolist()]
    else:                                                                 # lab3.asof.value_text once a distinct value
        u, inv = np.unique(vv, return_inverse=True)
        V = np.array([vtext(x) for x in u.tolist()] + [''], dtype=object)[inv.reshape(-1)].tolist() if len(u) else []
    sp = {e: stale_split(reasons[e] if 0 <= e < len(reasons) else '') for e in np.unique(ee).tolist()}
    pairs = [sp[e] for e in ee.tolist()]
    ER = [x[0] for x in pairs]; ST = [x[1] for x in pairs]
    AS = asof[ks].astype(str).tolist()
    KN = A['k'][ks].astype(str).tolist() if kk is not None else [''] * len(V)
    out.update(v=V, as_of_us=AS, known_at_us=KN, stale=ST, empty_reason=ER, flags=[''] * len(V), a=A['a'][ks].tolist(), rows=len(V))
    out['k_note'] = ('known_at as stored (exact_k)' if kk is not None else
                     'known by its column t_k (lab_days keeps a code\'s known_at only when METRICS marks it exact_k)')
    grid = sum(1 for x in AS if (int(x) - d0) % (60 * US) == 0)
    out['n_grid'], out['n_event'] = grid, len(AS) - grid
    out['n_empty'] = wrap(sum(1 for x in V if x == ''), rf, 'count of empty over %d rows' % len(V))
    out['n_stale'] = wrap(ST.count('1'), rf, 'count of stale over %d rows' % len(V))
    out['n_flagged'] = wrap(0, rf, 'lab_days keeps no flags')
    out['fifths'] = band_of(day, code, pt, rowc, ks, TB, DY, stats)
    return out


_PCT = collections.OrderedDict()      # (index sha16, table) -> (pyarrow Table, rows by code, owners, windows); two kept
_PCTROW = {}                          # (PCT index sha16, code, row, window) -> (cuts, from)
_FRESH = collections.OrderedDict()    # DAYSTALE V1: (root, day, PCT sha16, every input index file's stat) -> lab3's input check answer; 8 kept


def pct_table(day, name, TB):
    """a PCT table as stored (lab3.tb.read_table) and its row numbers by code, with the owner and window columns as lists; kept per
    (PCT index sha16, table). NO pyarrow.compute (the SLIP of 13:27:40Z: the landed server died in pc.equal inside a request thread):
    the columns are read once as Python lists, the row is cut by slice"""
    key = (day.ix['PCT'].get('_sha16'), name)
    got = _PCT.get(key)
    if got is None:
        tb = TB.read_table(day.dy, name, day.D)
        cols = tb.column_names
        by = {}
        if 'code' in cols:
            for i, c in enumerate(tb.column('code').to_pylist()):
                by.setdefault(c, []).append(i)
        got = (tb, by, tb.column('owner').to_pylist() if 'owner' in cols else None,
               tb.column('window').to_pylist() if 'window' in cols else None)
        _PCT[key] = got
        while len(_PCT) > 2:
            _PCT.popitem(last=False)
    return got


def pct_word(ex, name):
    """DAYSTALE V1: a refused PCT read as its cells say it: '<table>: <WORD>' (+ ', being rebuilt' for STALE_INPUT: an input part was
    remade after the PCT; the PCT is made again after it) and lab3's own sentence"""
    w = WORDS[type(ex).__name__]
    return '%s: %s%s: %s' % (name, w, ', being rebuilt' if w == 'STALE_INPUT' else '', ex)


def pct_refused(txt):
    """DAYSTALE V1: True when a pct_from text is a refusal made by pct_word ('<table>: <WORD>[, being rebuilt]: ...')"""
    head = (txt or '').split(': ', 2)
    return len(head) > 1 and head[1].split(',')[0] in WORDS.values()


def pct_fresh(day, TB):
    """DAYSTALE V1: lab3's own input check of the day's PCT part (lab3.tb._check_inputs), once an answer. The kept tables (_PCT) and rows
    (_PCTROW) are keyed by the PCT index sha16 only, so an input part remade AFTER a table was kept would be served stale without it.
    None = fresh (or lab3 has no such check: then read_table checks on every table not kept); else the refusal"""
    if '_pct_ex' in day.__dict__:
        return day._pct_ex
    ex = None
    if 'PCT' not in day.ix:
        day._pct_ex = None
        return None
    chk = getattr(TB, '_check_inputs', None)
    if chk is not None:
        sig = [day.dy.root, day.D, day.ix['PCT'].get('_sha16')]           # the check is lab3's; only its answer is kept, by the input
        for src in sorted(day.ix['PCT'].get('inputs') or {}):              # index files' (path, mtime_ns, size, inode): a remade input
            d, pt = src.split('/', 1)                                      # part is checked again at once
            f = os.path.join(day.dy.root, 'day=%s' % d, pt, 'index.json')
            try:
                st = os.stat(f); sig.append((f, st.st_mtime_ns, st.st_size, st.st_ino))
            except OSError:
                sig.append((f, None))
        key = tuple(sig)
        if key in _FRESH:
            ex = _FRESH[key]; _FRESH.move_to_end(key)
        else:
            try:
                chk(day.dy, day.D, getattr(TB, 'PCT', 'PCT'))
            except Exception as e:
                if type(e).__name__ not in WORDS:
                    raise
                ex = e
            _FRESH[key] = ex
            while len(_FRESH) > 8:
                _FRESH.popitem(last=False)
    day._pct_ex = ex
    return ex


def pct_row(day, code, rowc, window, TB):
    """the PCT cut row of code for the row's coin and the band's window (PCT24, then PCTX), as stored; None when the day holds none.
    The match is the stored one: code equal; owner equal to the row's coin where the table has owners; window equal where the band
    names one and the table has windows; the first matching row in the table's order, the count of matching rows said"""
    if 'PCT' not in day.ix:
        return None, 'no PCT part that day'
    ex = pct_fresh(day, TB)
    if ex is not None:
        return None, pct_word(ex, 'PCT')
    rkey = (day.ix['PCT'].get('_sha16'), code, rowc, window)
    if rkey in _PCTROW:
        return _PCTROW[rkey]
    for name in sorted(day.ix['PCT'].get('tables', {})):
        try:
            tb, by, owners, windows = pct_table(day, name, TB)
        except Exception as ex:                                           # lab3's refusals, named; never kept (read again next answer)
            if type(ex).__name__ not in WORDS:
                raise
            return None, pct_word(ex, name)
        if 'code' not in tb.column_names:
            continue
        hit = [i for i in by.get(code, ()) if (owners is None or owners[i] == rowc)
               and (window is None or windows is None or windows[i] == window)]
        if hit:
            row = tb.slice(hit[0], 1).to_pylist()[0]
            got = ({k: row[k] for k in tb.column_names if k.startswith('c_')}, '%s/PCT/%s.t.lz4 (table %s, %d rows matched)' % (
                day.folder, name, name, len(hit)))
            break
    else:
        got = (None, 'no row of %s, %s, window %s in the PCT tables' % (code, rowc, window))
    _PCTROW[rkey] = got
    while len(_PCTROW) > 4000:
        _PCTROW.pop(next(iter(_PCTROW)))
    return got


def band_of(day, code, pt, rowc, ks, TB, DY, stats):
    """NEW (the owner: the new values): the BAND p of the code at each shown row, as stored (lab3.tb.read_band), with its PCT cuts"""
    bp = 'BAND.' + pt
    if bp not in day.ix or code not in day.ix[bp].get('bands', {}):
        return card('NOT_BUILT', '%s %s: no band of it (part %s): refused, never served as no band' % (code, day.D, bp), day.folder,
                    show='NO-BAND<%s>' % code)
    try:
        pb = TB.read_band(day.dy, code, [day.D], [rowc])[0, 0]
    except Exception as ex:
        if type(ex).__name__ not in WORDS:
            raise
        return refusal(ex, day.rf(bp, code))
    stats['blocks'] += 1
    w = day.ix[bp]['bands'][code].get('window')
    g = [None if int(pb[k]) in (-128, 127) else int(pb[k]) for k in ks.tolist()]
    why = ['' if x is not None else ('NO_BAND' if int(pb[k]) == -128 else 'ABSENT') for x, k in zip(g, ks.tolist())]
    cuts, cuts_from = pct_row(day, code, rowc, w, TB)
    return {'band': True, 'key': code, 'grades': g, 'grade_why': why, 'window': w, 'pct': cuts, 'pct_from': cuts_from,
            'scale': 'BAND p, window %s d: 0 the none value, 1 to 24 the percent steps of the base days (PCT), the minus kept' % w,
            'graded_by': 'lab3 band maker (part %s), as stored' % bp, 'chip': day.rf(bp), 'read_from': day.rf(bp, code),
            'unit_word': 'band'}


# ---------------------------------------------------------------- the price, the fires
def price_of(day, cat, coin, TB, DY, BN, stats):
    if day.where.get(PRICE_ROLES[0][1]):
        ser = [series_of(day, cat, coin, '%s:%s' % split_code(c), TB, DY, stats) for _, c in PRICE_ROLES]
        out = {'roles': {r: '%s:%s' % split_code(c) for r, c in PRICE_ROLES}, 'series': ser, 'read_from': PRICE_FROM}
        if ser[0].get('card'):
            out['card'] = ser[0]['card']
        return out, wrap({'producer': 'C13', 'close': 'S01', 'high': 'S02', 'low': 'S03', 'mid': 'S05'}, PRICE_FROM)
    spec = wrap({'producer': 'PRICE', 'close': 'px', 'high': 'hi', 'low': 'lo', 'mid': ''},
                'the PRICE part (3 s bins, lab3.bins) where the day holds no C13 (%s)' % ADR)
    if 'PRICE' not in day.ix:
        return {'card': card('NOT_BUILT', '%s: neither C13.S01 nor a PRICE part that day' % day.D, day.folder)}, spec
    rf = day.rf('PRICE')
    try:
        off, arr = BN.read_bins(day.dy, day.D, [coin])
    except Exception as ex:
        if type(ex).__name__ not in WORDS:
            raise
        return {'card': refusal(ex, rf)}, spec
    stats['blocks'] += 6
    te = [str(int(x)) for x in arr['te']]
    ser = []
    for role, f in BIN_ROLES:
        ser.append({'id': 'PRICE:%s' % f, 'p': 'PRICE', 'name': f, 'code': 'PRICE.%s' % f, 'coin': coin, 'v': [vtext(x) for x in arr[f]],
                    'as_of_us': te, 'known_at_us': [''] * len(te), 'stale': ['0'] * len(te), 'empty_reason': [''] * len(te),
                    'flags': [''] * len(te), 'rows': len(te), 'draw': 'line', 'read_from': '%s::%s %s (BIN.%s)' % (rf, coin, f, f),
                    'file': os.path.join(day.folder, 'PRICE'), 'sha16': day.ix['PRICE'].get('_sha16', ''),
                    'clock': {'ruled': 'BIN_3S', 'why': 'the PRICE part\'s 3 s bins, each at its bin end te, as stored', 'from': rf},
                    'n_grid': sum(1 for x in arr['te'] if (int(x) - day0(day.D)) % (60 * US) == 0), 'n_event': 0,
                    'health': card(NOT_IN, 'no HEALTH of PRICE', rf), 'fifths': card('NOT_BUILT', 'no band of PRICE', rf)})
        ser[-1]['n_event'] = len(te) - ser[-1]['n_grid']
    out = {'roles': {r: 'PRICE:%s' % f for r, f in BIN_ROLES}, 'series': ser, 'read_from': spec['read_from']}
    if not te:
        out['card'] = card('NO_ROWS', 'the PRICE part holds no bin of %s that day' % coin, rf)
        for x in ser:
            refused(x, out['card'])
    return out, spec


_FIRES = collections.OrderedDict()    # (day sig, catalog sha16) -> (fires, rows by fid, notes); 16 kept


def fires_of(day, cat, coins):
    key = (day.sig, cat.sha16, tuple(coins))
    if key not in _FIRES:
        _FIRES[key] = _fires_of(day, cat, coins)
        while len(_FIRES) > 16:
            _FIRES.popitem(last=False)
    return _FIRES[key]


def _fires_of(day, cat, coins):
    """the ROWS codes of the day (Y3, scope fire): one fire a (coin, as_of); its rows as dayone.js reads them"""
    fires = collections.OrderedDict(); rows_by = collections.defaultdict(list); notes = []
    d0 = day0(day.D)
    for code, pts in sorted(day.where.items()):
        if len(pts) != 1 or day.ix[pts[0]]['readings'][code].get('kind') != 'ROWS':
            continue
        pt = pts[0]; ln = cat.lines.get(code) or {}
        p, rest = split_code(code)
        held = [c for c in coins if c in set(day.ix[pt]['readings'][code].get('coins_with_rows') or [])]
        try:
            got = day.dy.rows(code, day.D, held)
        except Exception as ex:
            if type(ex).__name__ not in WORDS:
                raise
            notes.append('%s: %s' % (WORDS[type(ex).__name__], ex)); continue
        for coin in held:
            col = got.get(coin)
            if not col:
                continue
            for i in range(len(col['as_of_us'])):
                a = int(col['as_of_us'][i]); fid = '%s_%d' % (coin, a // US)
                f = fires.setdefault(fid, {'fid': fid, 'coin': coin, 't_us': str(a), 'trigger': '',
                                           'label': '%s %s UTC' % (coin, hms(a, d0)), 't_from': 'the as_of_us of its rows (lab_days ROWS)',
                                           'files': [], 'rows': 0})
                if p not in f['files']:
                    f['files'].append(p)
                f['rows'] += 1
                txt = col['value_txt'][i]
                if txt is None:
                    b = col['value_bits'][i]
                    txt = '' if b is None or col['value_kind'][i] == 0 else vtext(np.array([b], np.uint64).view(np.float64)[0])
                rows_by[fid].append([p, ln.get('short') or rest, str(a), txt, str(col['known_at_us'][i]), str(col['stale'][i]),
                                     col['empty_reason'][i] or '', ''])
    return list(fires.values()), rows_by, notes


# ---------------------------------------------------------------- THE PAGE
def day_page(params, root=None, catalog_obj=None, catalog=None):
    """THE DAY TAB'S PAYLOAD (today's keys, mode 'L0B'), from lab_days only. One answer at a time (_LOCK): the server answers in
    threads, and every kept part here (series, names, fires, indexes, PCT tables, the lab3 reader) is shared between them"""
    with _LOCK:
        return _day_page(params, root, catalog_obj, catalog)


def _day_page(params, root=None, catalog_obj=None, catalog=None):
    t0 = time.perf_counter()
    DY, TB, BN, CA = _lab3()
    root = root or LAB_DAYS
    cat = catalog_obj or catalog or globals()['catalog']()
    rd = '%s (lab_days FORMAT edition %s, read by lab3.days purpose %s)' % (root, DY.EDITION, PURPOSE)
    out = {'mode': 'L0B', 'source': 'lab_days', 'purpose': PURPOSE,
           'heading': wrap('THE DAY: lab_days through lab3.days (purpose %s), the new names of METRICS_V1 through lab3.catalog' % PURPOSE,
                           '%s; %s' % (rd, ADR)),
           'rider2': wrap('opening picks: the old RIDER 2 picks mapped to their new codes (LAB1 12:12:14Z Q3)', PICKS),
           'rider3': wrap('THE PRICE: C13.S01 close, S02 and S03 the band, S05 the mid', PRICE_FROM),
           'contract': wrap('%s: the payload of u2_lab3day.day_page; nothing computed' % ADR, rd),
           'sub_line': ('lab_days through the lab\'s own reader (lab3.days, purpose check): every produced day; the price is C13 '
                        '(or the PRICE bins); every value with its new name (METRICS_V1), its part and sha16, as stored')}
    try:
        dy = answer_days(root)
    except Exception as ex:
        out['card'] = card('ABSENT', 'lab_days cannot be opened: %s' % ex, root)
        return out
    days = offered(dy)
    out['days'] = wrap([{'day': d, 'state': 'BUILT', 'folder': 'day=%s' % d, 'versions': ['day=%s' % d], 'manifest': 'index.json',
                         'home': 'lab_days'} for d in days], rd + ': every day=D folder holding a part')
    out['days_building'] = wrap([], rd + ': a day without a part is never offered')
    if not days:
        out['card'] = card('NOT_YET', 'no day of %s holds a part yet' % root, root, show='NOT-YET<no day>')
        return out
    D = str(params.get('day') or params.get('arg') or days[-1])
    out['day'] = D
    if D not in days:
        out['card'] = card('NOT_YET', '%s is not one of the produced days (%d, %s to %s): no part holds it; pick one from the list'
                           % (D, len(days), days[0], days[-1]), root, show='NOT-ONE-OF-THE-DAYS<%s>' % D)
        return out
    day = Day(dy, D)
    coins = day.coins()
    out['coins'] = {'v': coins, 'read_from': '%s: the coins the value parts list (index.json coins)' % day.folder,
                    'classes': wrap({'market': [c for c in coins if c == 'MARKET'], 'roster': [c for c in coins if c != 'MARKET']},
                                    '%s: MARKET and the coins' % day.folder)}
    coin = params.get('coin') or ''
    if coin not in coins:
        coin = 'BTC' if 'BTC' in coins else next((c for c in coins if c != 'MARKET'), coins[0] if coins else '')
    out['coin'] = coin
    out['catalogue'] = {'state': 'LANDED', 'read_from': '%s@%s' % (cat.metrics_path, cat.sha16), 'rows': len(cat.lines),
                        'old_names': '%s@%s' % (cat.old_path, cat.old_sha16)}
    out['ledger'] = {'state': 'PARTS', 'from': day.folder, 'source': 'lab_days',
                     'n_in': wrap(len(day.parts), day.folder, 'count of parts (folders holding index.json)'),
                     'eras': wrap([{'era': 'lab_days ed. %s' % DY.EDITION, 'files': len(day.parts)}], day.folder),
                     'roster': wrap(coins, day.folder), 'producers_of_day': wrap(day.parts, day.folder),
                     'folder': wrap('day=%s' % D, day.folder),
                     'parts': [{'part': pt, 'kind': day.ix[pt].get('kind', 'CLOCK/ROWS'), 'built_utc': day.ix[pt].get('built_utc', ''),
                                'codes': len(day.ix[pt].get('readings') or day.ix[pt].get('tables') or day.ix[pt].get('bands') or {}),
                                'coins': len(day.ix[pt].get('coins') or []), 'coins_missing': day.ix[pt].get('coins_missing') or [],
                                'sha16': day.ix[pt].get('_sha16', '')} for pt in day.parts],
                     'seal': card('PARTS', 'lab_days has no SEAL text to read: each part\'s index.json is written last, and lab3.days checks '
                                  'every block\'s sha16 against it on read', day.folder),
                     'verdicts': wrap({}, day.folder, 'no verdict words in lab_days'),
                     'href': '/api/day/?day=%s&coin=%s&part=parts' % (D, coin)}
    if day.refused:                                                       # DAYSTALE V1: said only when a part is refused
        out['ledger']['refused_parts'] = wrap(day.refused, day.folder, 'parts whose index lab3 refused this answer: left out, each with '
                                              'its word and lab3\'s sentence')
    out['view'] = {'mode': 'LAB_DAYS', 'file': day.folder, 'sha16': '', 'banner': 'lab_days day=%s: %d parts' % (D, len(day.parts)),
                   'rows': None, 'header': ['code', 'v', 'a', 'e', 'o'], 'index_from': day.folder, 'sealed_from': day.folder}
    if params.get('part') == 'parts':
        return {'mode': 'L0B_PARTS', 'day': D, 'ledger': out['ledger'], 'source': 'lab_days'}
    if not coin:
        out['card'] = card('NOT_YET', 'no coin in this day yet', day.folder)
        return out
    dr = dropped_of(D)                                                    # DROP V1: absent by design, said so; never a failed build
    out['dropped'] = dr
    dprods = [r['producer'] for r in (dr.get('v') or [])] if 'v' in dr else []
    names = names_of(day, cat, coin)
    fam_groups = regroup(names)                      # the owner 22:17 Berlin: the top groups by meaning
    out['names'] = names
    out['not_metrics'] = wrap({}, day.folder, 'none: lab_days parts hold values; PCT and BAND print beside each value')
    out['role_words'] = wrap({'metric': ['metrics', 'a value at its own clock (lab_days), drawn as a line, steps or tags']}, ADR)
    out['groups'] = groups_of(names, cat)
    out['name_groups'] = fam_groups
    out['name_regs'] = {'groups': wrap('PRODUCER_WORDS_V1 family (by meaning)', PWORDS), 'names': wrap('METRICS short', cat.metrics_path),
                        'words': wrap('METRICS meaning, read_as, use_may, use_never', cat.metrics_path)}
    out['health_day'] = card(NOT_IN, 'no HEALTH code in METRICS_V1 (0 rows): lab_days holds no day health; each value shows its own '
                             'reason and age', 'METRICS_V1', show='NOT-IN-LAB-DAYS<HEALTH>')
    seen = []
    for it in names:
        if it['p'] not in seen:
            seen.append(it['p'])
    out['producers'] = seen
    out['pwords'] = pwords_of(day, cat, names)
    stats = {'blocks': 0}
    known = {it['id'] for it in names}
    if params.get('part') == 'series':
        asked = [x for x in (params.get('m') or '').split(',') if x and ':' in x]
        light = {'mode': 'L0B_SERIES', 'source': 'lab_days', 'day': D, 'coin': coin, 'view': out['view'], 'catalogue': out['catalogue'],
                 'contract': out['contract'], 'unknown': [x for x in asked if x not in known and not dropped_id(x, dprods)],
                 'dropped': dr, 'dropped_ids': [x for x in asked if x not in known and dropped_id(x, dprods)]}
        asked = [x for x in asked if x in known]
        light['selected'] = asked[:MAX_SERIES]; light['not_sent'] = asked[MAX_SERIES:]
        light['series'] = [series_of(day, cat, coin, x, TB, DY, stats) for x in light['selected']]
        return light
    fl, rows_by, notes = fires_of(day, cat, [c for c in coins])
    if params.get('part') == 'fire':
        fid = params.get('fid') or ''
        ent = next((x for x in fl if x['fid'] == fid), None)
        return {'mode': 'L0B_FIRE', 'source': 'lab_days', 'day': D, 'coin': coin, 'fid': fid, 'view': out['view'],
                'contract': out['contract'],
                'fire': ent if ent is not None else card('ABSENT', 'no fire %s in the day\'s list' % fid, day.folder, show='NOT-A-FIRE<%s>' % fid),
                'rows': {'v': rows_by.get(fid, []), 'read_from': '%s: the ROWS codes (Days.rows)' % day.folder,
                         'read': 'every ROWS code row of this coin at the fire\'s moment, as stored'}}
    out['strip'] = card(NOT_IN, 'STREAM_HEALTH has no code in METRICS_V1 (0 rows): the strip has no source in lab_days', 'METRICS_V1',
                        show='NOT-IN-LAB-DAYS<STREAM_HEALTH>')
    out['fires'] = {'v': fl, 'read_from': '%s: the ROWS codes of the day (scope fire), one fire a coin and moment' % day.folder,
                    'fold': 'count of fires over the ROWS rows', 'n_no_fid': 0, 'no_fid': [],
                    'notes': notes + ['the fire files Y1, Y2, BOOKLEAN, COIN_C5, COIN_C10, TRUTH_* have no METRICS code: %s' % NOT_IN]}
    fd = [r for r in (dr.get('v') or []) if r['fires']] if 'v' in dr else []
    if fd and not fl:                                                     # DROP V1: no fire on a day the fires were dropped
        out['fires'] = card('DROPPED', 'no engine fires on %s: the fires were dropped from %s by the owner\'s ruling (%s), with %s; '
                            'absent by design, not a failed build. Source: %s' % (D, fd[0]['from_text'], fd[0]['ruling'],
                            ', '.join(r['producer'] for r in fd), fd[0]['source']), dr['read_from'],
                            show='DROPPED from %s (the owner\'s ruling), not a failed build' % fd[0]['from_text'])
    listed = sorted({it['p'] for it in names if not it.get('market')})
    out['producers_where'] = wrap({'day': len(day.parts), 'listed': listed, 'beside': [],
                                   'market': sorted({it['p'] for it in names if it.get('market')}), 'fired_only': [],
                                   'other': sorted({split_code(c)[0] for c in day.where if (cat.lines.get(c) or {}).get('scope', 'coin')
                                                    in ('coin', 'coin+market', '')} - set(listed)),
                                   'coin_class': 'market' if coin == 'MARKET' else 'roster'}, day.folder)
    out['price'], out['price_spec'] = price_of(day, cat, coin, TB, DY, BN, stats)
    ids, spec = picks_of(names)
    out['default_spec'] = spec
    out['defaults'] = ids
    mraw = params.get('m')
    if mraw is None:
        pick = list(ids); out['pick_from'] = 'RIDER 2 opening picks (nothing on the address): ' + (spec.get('read_from') or '')
    else:
        pick = [x for x in mraw.split(',') if x and ':' in x]; out['pick_from'] = 'the address (m=)'
    out['unknown'] = [x for x in pick if x not in known and not dropped_id(x, dprods)]
    out['dropped_ids'] = [x for x in pick if x not in known and dropped_id(x, dprods)]
    pick = [x for x in pick if x in known]
    out['selected'] = pick[:MAX_SERIES]; out['not_sent'] = pick[MAX_SERIES:]
    out['series'] = [series_of(day, cat, coin, x, TB, DY, stats) for x in out['selected']]
    if params.get('candles', '0') == '1':
        cl = next((s for s in (out['price'].get('series') or []) if s['id'] == out['price'].get('roles', {}).get('close')), None)
        mids = None
        if cl and cl.get('v'):
            mids = [None] * 1440; d0 = day0(D)
            for a, v in zip(cl['as_of_us'], cl['v']):
                i = (int(a) - d0) // (60 * US)
                if 0 <= i < 1440 and v != '':
                    mids[i] = v                                           # presence only: the census counts minutes
        import u2_readers.venue as VENUE
        out['candles'] = VENUE.venue_candles(D, coin, mids)
    else:
        out['candles'] = card('NOT_YET', 'the venue candles are OFF. They are a SECOND tape from a different source and are never drawn '
                              'unless asked for: press candles on, or add candles=1 to the address. The line you are looking at is the '
                              'close from lab_days (C13.S01, or the PRICE bins).', 'live_klines_1m/')
    out['memory'] = wrap({'arrow_pool': (POOL or ['?'])[0], 'blocks_read': stats['blocks'], 'series_kept': stats.get('cached', 0),
                          'ms': int((time.perf_counter() - t0) * 1000),
                          'kept': {'series': len(_SER), 'names': len(_NAMES), 'fires': len(_FIRES), 'indexes': len(_IX)}},
                         'this answer: lab3.days reads only the codes asked; decoded series, names and fires kept by the day\'s part sha16s')
    return out


# ---------------------------------------------------------------- 6.2b: THE OTHER TABS' NAMES (Live, Live feed; LAB1 12:56:01Z: the live
# layer stays text, so these tabs change their NAMES only: every name from METRICS_V1 through lab3.catalog, the same rule as the Day tab)
def kind_word(unit, word=False):
    return 'word' if (word or unit == 'word') else ('count' if unit in STEPS_UNITS else 'flag' if unit == 'flag' else
                                                    'stamp' if unit == 'timestamp_us' else 'number')


def name_fields(code, cat=None):
    """the naming fields of a code from METRICS (the Day tab's item() words), or None when METRICS does not list it"""
    cat = cat or catalog()
    ln = cat.lines.get(code)
    if not ln:
        return None
    unit = ln.get('unit', ''); scope = ln.get('scope', 'coin')
    grp = unit or 'NOT-IN-CATALOGUE'
    if scope not in ('coin', 'coin+market', 'market', ''):
        grp = '%s:%s' % (scope, grp)
    return {'code': code, 'plain': spaced(ln.get('short') or code), 'nmean': ln.get('meaning', ''), 'nnamed': True, 'nwhy': '',
            'note': ln.get('read_as', ''), 'use_may': ln.get('use_may', ''), 'use_never': ln.get('use_never', ''),
            'label': ln.get('card_name', ''), 'unit': unit, 'unit_source': 'METRICS', 'scope': scope, 'group': grp,
            'group_label': ('%s · ' % scope if grp.startswith(scope + ':') else '') + (ln.get('unit_text') or grp),
            'ngroup': ln.get('layer', ''), 'layer': ln.get('layer', ''), 'kind': kind_word(unit), 'cat': 'ROW', 'cells': [],
            'nsyn': ' '.join(x for x in (ln.get('old_names', ''), code, ln.get('card_name', ''), ln.get('short', '')) if x)}


def rename(items, out, cat=None):
    """the names of a page built on the old catalogue, renamed from METRICS in place (ids kept: '<P>:<rest>[@MARKET]'); a name METRICS
    does not list keeps its stored code as its name and says so; the page's groups, layer groups and name sources from METRICS"""
    cat = cat or catalog()
    miss = []
    for it in items:
        code = '%s.%s' % (it['p'], it['name'])
        nf = name_fields(code, cat)
        if nf is None:
            miss.append(code)
            it.update({'code': code, 'plain': code, 'nnamed': False, 'nmean': '', 'cells': [], 'group': 'NOT-IN-CATALOGUE',
                       'group_label': 'NOT IN METRICS_V1 (shown by its code)', 'cat': 'NOT-IN-CATALOGUE',
                       'nwhy': 'not in METRICS_V1: shown by its code', 'ngroup': ''})
        else:
            it.update(nf)
    out['groups'] = groups_of(items, cat)
    out['name_groups'] = name_groups_of(items)
    out['name_regs'] = {'groups': wrap('METRICS layer', cat.metrics_path), 'names': wrap('METRICS short', cat.metrics_path),
                        'words': wrap('METRICS meaning, read_as, use_may, use_never', cat.metrics_path)}
    out['catalogue'] = {'state': 'LANDED', 'read_from': '%s@%s' % (cat.metrics_path, cat.sha16), 'rows': len(cat.lines),
                        'old_names': '%s@%s' % (cat.old_path, cat.old_sha16)}
    out['names_from'] = 'METRICS'
    out['names_missing'] = wrap(sorted(set(miss)), '%s@%s' % (cat.metrics_path, cat.sha16), 'codes of the page METRICS does not list')
    return items


def price_spec():
    """THE PRICE's codes, as the Day tab (C13: S01 the close, S02 and S03 the band, S05 the mid), in u2_read.l0b_price_spec's shape"""
    return wrap({'producer': 'C13', 'close': 'S01', 'high': 'S02', 'low': 'S03', 'mid': 'S05'}, PRICE_FROM)


