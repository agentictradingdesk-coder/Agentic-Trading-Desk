"""lab3/reader.py (LAB2, builder, 19 Oct 2026). The lab v3 reader (kanban 4.5; READER_INTERFACE_V1 0331e0f0; ARCH rev 11 332df5cc 6.1, 7).
find, card, rows, asof, at: a value by its code or short (catalog.py), for coins and days, from the HOT root's binary files only.
Standard Python. One file open at a time (rows.py), never writes. Tests first: tests/test_reader_v1.py. Shell: python3 -m lab3 (__main__.py).
Laws: a day the research law refuses is REFUSED: lab3/law.py's ONE table, the same lab3.days' research guard reads (LAB4 days_proof
v3, LAB1 review 08:46:18Z; no constants of its own here): PROOF_SEALED 1 Jan to 9 Mar 2026, NOT_YET_OPEN 10 Mar to 5 Apr, KEPT_ASIDE 6 Apr
to 5 Jul, from 6 Jul 2026 on (the reading law); NOT BUILT named; one call at most 366 days x 52 coins.
p (kanban 4.7, asked by p=True; tests/test_reader_p_v1.py): each cell of day D gets the band of its value from day D's percent rows
(tables/PCT24 or, for an add-on code X1.*, tables/PCTX of the root when built there, else pct24_y52v3 or pctx_v1), the none value of (code, coin) (NONE_VALUES_V1) and the reason grades
(REASON_GRADES_V3 beside the official code, keyed by the lab v3 codes, EDGE1 16:29:48Z), by bands.py = pct_read_v3.pct_grade_cell; -128 = no grade. The grade's reason is the row's
empty_reason (';STALE' is not part of it); a cell with no row known has reason ''. p_window beside p: 14, or 30 for a name with
no 14-day row that day (EDGE1 16:54:38Z), None when no row. numpy and pyarrow are imported only when p is asked."""
import os, datetime, statistics
from . import rows as R, asof as A, catalog as C
from .law import research_refusal                  # the ONE research table (lab3/law.py), shared with lab3.days

ANSWER_MAX = 600
ROOT = os.environ.get('LAB3_ROOT', '')  # pct tool copy: from the settings (LAB3_ROOT)
MAX_CELLS = 366 * 52
PCT_CODE = os.environ.get('LAB3_PCT_CODE') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab'))   # 4.25: team/LAB3/code/lab
REASON_GRADES = os.environ.get('LAB3_REASON_GRADES') or os.path.join(PCT_CODE, 'REASON_GRADES_V3.tsv')   # EDGE1 16:29:48Z: keyed by X1 codes
NULL = '\\N'                                       # --tsv: a null cell (LAB4 13:58:40Z: null apart from '')
US = 1_000_000

class Refused(Exception):
    def __str__(self):
        return 'REFUSED: ' + Exception.__str__(self)

def _day_of_us(t):
    return int(datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d'))

def _to_us(t):
    if isinstance(t, int):
        return t
    d = datetime.datetime.strptime(t, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    return int(d.timestamp()) * US

def _grade_reason(why):
    """the reason given to the grade: the row's empty_reason (asof's reason without ';STALE'); '' for no row known or not built"""
    if why in (A.NO_ROW, 'NOT_BUILT', 'STALE'):
        return ''
    return why[:-len(';STALE')] if why.endswith(';STALE') else why

def _num(x):
    return '-' if x is None else ('%.6g' % x)

def cut(text):
    if len(text) <= ANSWER_MAX:
        return text
    tail = ' ...(cut at %d; --tsv for all)' % ANSWER_MAX
    return text[:ANSWER_MAX - len(tail)] + tail

class Reader:
    def __init__(self, root=None, catalog=None, bands=None):
        self.root = root or ROOT
        self.cat = catalog or C.Catalog()
        self._bands = bands

    def bands(self):
        """the Bands of p, made on first use: tables/PCT24 of the root when it is there, the none table, the reason grades"""
        if self._bands is None:
            from . import bands as B
            def side(name, source):                    # the root's table when built there, else the source % files
                return B.PctTableV3(self.root, name) if os.path.isdir(os.path.join(self.root, 'tables', name)) else B.PctTable(source)
            table = B.PctByCode(side('PCT24', B.PCT_ROOT), side('PCTX', B.PCTX_ROOT))
            try:
                nv = B.load_none_values()
            except (OSError, ValueError) as e:
                raise Refused('p needs the none-value table: %s' % e)
            rg = B.PRD3.load_reason_grades(REASON_GRADES)
            self._bands = B.Bands(None, nv, rg, table=table)
        return self._bands

    def _p(self, code, coin, day, values, reasons):
        try:
            return self.bands().p_window(code, coin, day, values, reasons)
        except KeyError as e:
            raise Refused('p of %s %s on %s: %s' % (code, coin, day, e.args[0] if e.args else e))

    # --- laws and names
    def law(self, day):
        day = int(day)
        why = research_refusal(day)
        if why:
            raise Refused('day %s: %s (the research law, lab3/law.py)' % (day, why))

    def code(self, name):
        return self.cat.resolve(name)

    def coins(self, code):
        d = os.path.join(self.root, 'series', code)
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def _coins(self, code, coins):
        if isinstance(coins, str):
            coins = coins.split(',')
        if list(coins) == ['ALL']:
            coins = self.coins(code)
        return list(coins)

    def _ask(self, name, coins, day0, day1):
        code, how = self.code(name)
        day1 = day0 if day1 is None else day1
        days = R.days_between(day0, day1)
        for d in days:
            self.law(d)
        coins = self._coins(code, coins)
        if len(days) * max(1, len(coins)) > MAX_CELLS:
            raise Refused('%d days x %d coins is over one call (366 days x 52 coins); ask in parts' % (len(days), len(coins)))
        return code, how, coins, int(day0), int(day1)

    # --- answers as data
    def rows(self, name, coins, day0, day1=None):
        code, how, coins, d0, d1 = self._ask(name, coins, day0, day1)
        return {'code': code, 'how': how, 'days': (d0, d1), 'data': R.rows(self.root, code, coins, d0, d1)}

    def asof(self, name, coins, day0, day1=None, step='minute', p=False):
        code, how, coins, d0, d1 = self._ask(name, coins, day0, day1)
        data = A.asof(self.root, code, coins, d0, d1, step)
        if p:
            for coin, r in data.items():
                r['p'] = [None] * len(r['ts_end']); r['p_window'] = [None] * len(r['ts_end']); byday = {}
                for i, t in enumerate(r['ts_end']):
                    byday.setdefault(_day_of_us(t), []).append(i)
                for day, idx in byday.items():
                    got, w = self._p(code, coin, day, [r['value'][i] for i in idx], [_grade_reason(r['reason'][i]) for i in idx])
                    for i, g in zip(idx, got):
                        r['p'][i] = g; r['p_window'][i] = w
        return {'code': code, 'how': how, 'days': (d0, d1), 'step': step, 'data': data}

    def at(self, name, moments, p=False):
        """moments: [(coin, t)], t in microseconds UTC or 'YYYY-MM-DDTHH:MM:SSZ' -> [{coin, t, v, value, age, reason, stale, kind}]:
        the value as known at t (the rows of day(t - 1 h) and day(t), C1's rule, as asof)"""
        code, how = self.code(name)
        out = []
        for coin, t in moments:
            t = _to_us(t); d = _day_of_us(t); pd = _day_of_us(t - 3600 * US)
            self.law(d)
            res = {'coin': coin, 't': t, 'v': '', 'value': None, 'age': None, 'reason': A.NO_ROW, 'stale': None, 'kind': None}
            rr = R.rows(self.root, code, [coin], min(pd, d), d)[coin]
            read = {pd, d}
            if read & set(rr['not_built']):
                res['reason'] = 'NOT_BUILT'
                if p:
                    res['p'] = -128; res['p_window'] = None
                out.append(res); continue
            kept = A._series(rr, read)
            j = A.answer_grid(kept, [t])[0] if kept else None
            if j is not None:
                key, i, v, why = kept[j]
                res.update(v=v, age=A.rint_age(t - key[1]), reason=why, stale=rr['stale'][i], kind=rr['value_kind'][i])
                try:
                    res['value'] = float(v) if v != '' else None
                except ValueError:
                    res['value'] = None
            if p:
                got, w = self._p(code, coin, d, [res['value']], [_grade_reason(res['reason'])])
                res['p'] = got[0]; res['p_window'] = w
            out.append(res)
        return out

    # --- answers as text (at most 600 characters)
    def head(self, code, d0, d1, not_built=()):
        s = '%s (%s) catalog %s root %s days %s..%s' % (code, self.cat.new_name(code), self.cat.sha16, self.root, d0, d1)
        nb = sorted(set(not_built))
        return s + ('; NOT BUILT ' + ' '.join(str(d) for d in nb) if nb else '')

    def text_find(self, words, hidden=False):
        codes = self.cat.find(words, hidden=hidden)
        return cut('\n'.join(self.cat.line(c) for c in codes) if codes else 'no catalog line holds: %s' % words)

    CARD_PARTS = (('use_never', 'never'), ('empty_when', 'empty when'), ('use_may', 'may'), ('meaning', 'means'), ('read_as', 'read as'))

    def text_card(self, name, full=False):
        """the card in at most 600 characters: never first (LAB4 A1 13:57:46Z), every part gets its share; full=True: every word"""
        r, how = self.cat.card(name)
        head = '%s | %s | %s | %ss | %s | %s' % (r['code'], r.get('short', ''), r.get('unit', ''), r.get('step_s', ''), r.get('kind', ''),
                                              r.get('build', ''))
        if how not in ('code', 'short'):
            head += ' | read by its %s' % how
        parts = [(w, r[k]) for k, w in self.CARD_PARTS if r.get(k)]
        if full:
            return head + ''.join(' | %s: %s' % (w, v) for w, v in parts)
        more = ' | (card %s --full: every word)' % r.get('short', r['code'])
        budget = ANSWER_MAX - len(head) - len(more) - sum(len(' | %s: ' % w) for w, _ in parts)
        share = {w: len(v) for w, v in parts}
        while sum(share.values()) > budget:                      # take from the longest part until it fits
            w = max(share, key=share.get); share[w] -= max(1, (sum(share.values()) - budget) // max(1, len(share)))
        out = head; cut_any = False
        for w, v in parts:
            n = max(0, share[w])
            if len(v) > n:
                v = v[:max(0, n - 3)] + '...'; cut_any = True
            out += ' | %s: %s' % (w, v)
        return cut(out + (more if cut_any else ''))

    def text_rows(self, name, coins, day0, day1=None):
        a = self.rows(name, coins, day0, day1); lines = []; nb = []
        for coin, r in a['data'].items():
            nb += r['not_built']
            vals = [x for x in (R.as_float(b) for b, k in zip(r['value_bits'], r['value_kind']) if k in (1, 2)) if x is not None]
            if r['as_of_us']:
                lines.append('%s rows %d as_of %s..%s min %s median %s max %s' % (coin, len(r['as_of_us']), r['as_of_us'][0], r['as_of_us'][-1],
                             _num(min(vals) if vals else None), _num(statistics.median(vals) if vals else None), _num(max(vals) if vals else None)))
            else:
                lines.append('%s rows 0' % coin)
        return cut('\n'.join([self.head(a['code'], *a['days'], not_built=nb)] + lines))

    def text_asof(self, name, coins, day0, day1=None, step='minute', p=False):
        a = self.asof(name, coins, day0, day1, step, p=p); lines = []; nb = []
        for coin, r in a['data'].items():
            nb += r['not_built']
            vals = [x for x in r['value'] if x is not None]
            lines.append('%s n %d empty %d stale %d NO_ROW_KNOWN %d min %s median %s max %s' % (
                coin, len(r['ts_end']), sum(1 for v in r['v'] if v == ''), sum(1 for s in r['stale'] if s),
                sum(1 for w in r['reason'] if w == A.NO_ROW), _num(min(vals) if vals else None),
                _num(statistics.median(vals) if vals else None), _num(max(vals) if vals else None)))
            if p:
                sb = [x for x in r['p'] if x not in (0, -128)]
                ws = sorted({w for w in r['p_window'] if w is not None})
                lines[-1] += ' | p band0 %d noband %d min %s max %s window %s' % (r['p'].count(0), r['p'].count(-128), min(sb) if sb else '-',
                                                                                  max(sb) if sb else '-', ','.join(map(str, ws)) or '-')
        return cut('\n'.join([self.head(a['code'], *a['days'], not_built=nb) + ' step %s' % step] + lines))

    def text_at(self, name, moments, p=False):
        code, how = self.code(name)
        res = self.at(name, moments, p=p)
        days = [_day_of_us(r['t']) for r in res]
        lines = ['%s %s v %s age %s reason %s' % (r['coin'], datetime.datetime.fromtimestamp(r['t'] / US, datetime.timezone.utc)
                 .strftime('%Y-%m-%dT%H:%M:%SZ'), r['v'] or '-', '-' if r['age'] is None else r['age'], r['reason'] or '-') + (' p %d window %s' % (r['p'], r['p_window'] or '-') if p else '') for r in res]
        return cut('\n'.join([self.head(code, min(days), max(days), [d for d, r in zip(days, res) if r['reason'] == 'NOT_BUILT'])] + lines))

    # --- every row, only when asked (--tsv)
    def tsv_rows(self, name, coins, day0, day1=None):
        a = self.rows(name, coins, day0, day1)
        out = ['# ' + self.head(a['code'], *a['days'], not_built=[d for r in a['data'].values() for d in r['not_built']]) + '; null is ' + NULL,
               '\t'.join(('coin', 'day') + R.FIELDS)]
        for coin, r in a['data'].items():
            for i in range(len(r['day'])):
                out.append('\t'.join([coin, str(r['day'][i])] + [NULL if r[k][i] is None else str(r[k][i]) for k in R.FIELDS]))
        return '\n'.join(out)

    def tsv_asof(self, name, coins, day0, day1=None, step='minute', p=False):
        a = self.asof(name, coins, day0, day1, step, p=p)
        out = ['# ' + self.head(a['code'], *a['days'], not_built=[d for r in a['data'].values() for d in r['not_built']]) + ' step %s; null is %s' % (step, NULL),
               'coin\tts_end_us\tv\tage_s\treason' + ('\tp\tp_window' if p else '')]
        for coin, r in a['data'].items():
            for i in range(len(r['ts_end'])):
                out.append('%s\t%s\t%s\t%s\t%s' % (coin, r['ts_end'][i], r['v'][i], NULL if r['age'][i] is None else r['age'][i], r['reason'][i])
                           + ('\t%d\t%s' % (r['p'][i], NULL if r['p_window'][i] is None else r['p_window'][i]) if p else ''))
        return '\n'.join(out)
