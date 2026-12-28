#!/usr/bin/env python3
"""l0b_fire_form_v1.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. THE FIRE ID FORM of the built days (layer 0B), one rule for every
producer whose rows belong to a fire (the JUDGE's form for every package, board item 1g; the rider draft
judge1_20260906/work/_judge_scratch/DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md):
  A row that belongs to a fire carries the fire's id in its flags column as 'fid=<fid>', the fid exactly as prod_reader_fire_list_v1.py
  writes it (the engine log's own fid field: '<COIN>_<whole second>' for a CUSUM trigger, '<COIN>_<whole second>_w30' or '_w40' for
  CUSUM_W30 and CUSUM_W40), after any flag already there, joined by the separator of the l0b form (',', UI_NUMBERS_INTERFACE_V1 section
  V1.50: 'flags: the producer's flags, comma joined'). Every row of the fire carries it, an empty one too: it is the row's key, not a
  word about the value. A reader keys a fire row by (name, coin, as_of_us, fid).
  join(flags, fid)          the flags as the writer prints them (a string as given; a list or tuple sorted and comma joined, as
                            l0b_write_v1._flags) with ',fid=<fid>' after them ('fid=<fid>' when there are none). REFUSED (ValueError): a fid
                            that is empty or not a string, or holds ',', '=', ';', a space, a tab or a line end; flags that already carry
                            a 'fid=' (a row belongs to one fire)
  fid_of(flags)             the fid a flags string carries, or None; REFUSED when it carries two
  by_fire(out, fires)       rows keyed by fid (fid, as_of_us, value, known_at_us, stale, empty_reason, flags), one per fire in the list's order
                            ({'fid', 'coin', ...} dicts), to the writer's form (the fire's coin, as_of_us, value, known_at_us, stale,
                            empty_reason, join(flags, fid)); REFUSED (ValueError): a name whose row count is not the fires' count, a row of
                            another fire, a row not of 7 fields
  by_who(out, m)            rows keyed by a who (a fid, 'E:<fid>', a position's 'P:<pid>', or MARKET) to the writer's form: m maps each who
                            to (coin, fid or None); a fid joins the flags, None leaves them as they are (a position is no fire: ruling 1);
                            MARKET rows unchanged; REFUSED: a who neither MARKET nor in m, a row not of 7 fields
  key(name, row)            (name, coin, as_of_us, fid) of a written row
No clock, no randomness, no file written: the same rows give the same rows."""
import os

THIS = os.path.abspath(__file__)
SEP = ','
TAG = 'fid='
BAD_CHARS = (',', '=', ';', ' ', '\t', '\n', '\r')


def _flags_text(flags):
    if flags is None:
        return ''
    if isinstance(flags, str):
        return flags
    return SEP.join(sorted(str(x) for x in flags))


def fid_of(flags):
    """the fid a flags string carries, or None; two fids: refused"""
    got = [x[len(TAG):] for x in _flags_text(flags).split(SEP) if x.startswith(TAG)]
    if len(got) > 1:
        raise ValueError('flags carry %d fids: %r' % (len(got), flags))
    return got[0] if got else None


def join(flags, fid):
    """the flags with ',fid=<fid>' after them (the fire id form)"""
    if not isinstance(fid, str) or not fid or any(c in fid for c in BAD_CHARS):
        raise ValueError('not a fid: %r' % (fid,))
    s = _flags_text(flags)
    if fid_of(s) is not None:
        raise ValueError('the flags already carry a fid: %r' % (s,))
    return (s + SEP if s else '') + TAG + fid                                  # M:fid_form_after_the_flags_comma_joined


def by_fire(out, fires):
    """{name: [row keyed by fid]} in the fires' order -> {name: [(coin, as_of_us, value, known_at_us, stale, empty_reason, flags+fid)]}"""
    res = {}
    for n, rows in out.items():
        if len(rows) != len(fires):
            raise ValueError('%s: %d rows for %d fires' % (n, len(rows), len(fires)))
        o = res[n] = []
        for F, r in zip(fires, rows):
            if len(r) != 7 or str(r[0]) != str(F['fid']):
                raise ValueError('%s: the row %r is not of the fire %s' % (n, tuple(r[:2]), F['fid']))
            o.append((F['coin'], r[1], r[2], r[3], r[4], r[5], join(r[6], str(F['fid']))))   # M:fid_form_every_row_of_the_fire
    return res


def by_who(out, m):
    """{name: [row keyed by who]} -> the writer's form; m: who -> (coin, fid or None); MARKET rows unchanged"""
    res = {}
    for n, rows in out.items():
        o = res[n] = []
        for r in rows:
            if len(r) != 7:
                raise ValueError('%s: a row of %d fields' % (n, len(r)))
            w = str(r[0])
            if w == 'MARKET':
                o.append(tuple(r)); continue
            if w not in m:
                raise ValueError('%s: %r is neither MARKET nor a who of the list' % (n, r[0]))
            coin, fid = m[w]
            o.append((coin, r[1], r[2], r[3], r[4], r[5], join(r[6], fid) if fid is not None else r[6]))   # M:fid_form_every_row_of_the_fire
    return res


def key(name, row):
    """(name, coin, as_of_us, fid) of a written row"""
    return (name, row[0], row[1], fid_of(row[6]))


def selftest():
    """the form's own cases (each must hold): the join, the refusals, the two fires of one coin and second"""
    ok = []
    ok.append(join('', 'LINK_1784509766_w30') == 'fid=LINK_1784509766_w30')
    ok.append(join(None, 'WLD_1784558101') == 'fid=WLD_1784558101')
    ok.append(join('FIRE:X_1,STEP:ENTRY', 'X_1') == 'FIRE:X_1,STEP:ENTRY,fid=X_1')
    ok.append(join(('OFF_ROSTER:B', 'BAD_INPUT:A'), 'A_5_w40') == 'BAD_INPUT:A,OFF_ROSTER:B,fid=A_5_w40')
    for bad in ('', None, 'A,B', 'A=B', 'A B', 'A\tB', 5):
        try:
            join('', bad); ok.append(False)
        except ValueError:
            ok.append(True)
    try:
        join('fid=A_1', 'A_1'); ok.append(False)
    except ValueError:
        ok.append(True)
    ok.append(fid_of('BAD_INPUT:A,fid=A_5_w40') == 'A_5_w40' and fid_of('FIRE:A_5') is None and fid_of('') is None)
    fires = [dict(fid='BBB_100_w30', coin='BBB'), dict(fid='BBB_100_w40', coin='BBB')]
    out = {'S01': [('BBB_100_w30', 100, 7, 100, False, None, ''), ('BBB_100_w40', 100, 7, 100, False, None, '')]}
    w = by_fire(out, fires)['S01']
    ok.append(w[0][:6] == w[1][:6] and w[0][6] == 'fid=BBB_100_w30' and w[1][6] == 'fid=BBB_100_w40' and key('S01', w[0]) != key('S01', w[1]))
    try:
        by_fire({'S01': out['S01'][::-1]}, fires); ok.append(False)
    except ValueError:
        ok.append(True)
    m = {'E:BBB_100_w30': ('BBB', 'BBB_100_w30'), 'P:BBB|100|LONG': ('BBB', None)}
    v = by_who({'S01': [('E:BBB_100_w30', 100, 1, 100, False, None, 'X_Y'), ('P:BBB|100|LONG', 100, 1, 100, False, None, ''),
                        ('MARKET', 100, 2, 100, False, None, '')]}, m)['S01']
    ok.append(v[0][6] == 'X_Y,fid=BBB_100_w30' and v[1] == ('BBB', 100, 1, 100, False, None, '') and v[2][0] == 'MARKET')
    return all(ok), len(ok), sum(ok)


if __name__ == '__main__':
    a, n, k = selftest()
    print('l0b_fire_form_v1 selftest: %s (%d of %d hold)' % ('PASS' if a else 'FAIL', k, n))
