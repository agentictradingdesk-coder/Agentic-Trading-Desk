#!/usr/bin/env python3
"""oracle_SIDE_v3.py (NAU, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 3 = oracle_SIDE_v2.py (54fb4b881d6cd6fd) for SIDE edition 2,
written from registers/CARD_SIDE_V5.md (rules 1 to 13) and SETTINGS_SIDE_V2.tsv only, never from a producer: S03 kind (rule 10), S04 twins
(rule 11), the read at e of the coin's fires (rule 12: S03 joined by _AND_ in fid order, S04 their count); S01 and S02 as edition 2, with
rule 6 read word for word (two or more fires on one side: the first by the file's order gives the row, its flag with it), every row of
rule 1 a fire in V-ALLMODES (a bad row too, when it has a coin and a time: its side empty when it has no dir), and a changed file of D of
either list refused (rule 8: the read builds both lists).
THE PLANT: code/oracle_Y3_v2.py's grammar (parse() imported for the grammar only). The planter (code/plant_Y_v4.py, its docstring and its
engine writer) writes a fire's fid <COIN>_<int t>[_w30|_w40]; a bad row's BAD_<id> (trigger_type CUSUM, mode IGNITION, or empty for nomode);
a V2 row of type T (dir LONG, mode V2): <COIN>_<int t>_<T>, <COIN>_<int t>_base when T starts with CUSUM_, <COIN>_<int t> when T is CUSUM;
the rows of one second in file order: the fires in plant order (a repeat next to its fire), then the V2 rows, then the bad rows.
answer(P, s, at, coin) gives dict(value, flags, known_at (seconds from m), stale, variants) of setting s for the coin's fires at 'fire+<s>';
edges_check_v14.py calls parse() and answer(). T3: real(D, FOR) reads the raw files of D apart (the engine's layer2_fires with json, the
replay's FIRES with plain text through the chain's index; no reader, no pack) and real_rows(R, L, k) gives each fire's answer."""
import csv, datetime, gzip, json, os, sys
from decimal import Decimal, InvalidOperation
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_Y3_v2 as GR

parse = GR.parse
TT_KIND = {'CUSUM': 'CUSUM', 'CUSUM_W30': 'W_THIRTY', 'CUSUM_W40': 'W_FORTY'}            # rule 10
NAMES = ['S01', 'S02', 'S03', 'S04']
DAY0 = Decimal(1787270400)                                                               # 2026-08-21 00:00 UTC, the plant's D
INDEX_REL = 'judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920/RECEIPTS.tsv'


def fid_kind(fid):
    """rule 10: the window a fid names: _w30 W_THIRTY, _w40 W_FORTY, any other CUSUM"""
    return 'W_THIRTY' if fid.endswith('_w30') else ('W_FORTY' if fid.endswith('_w40') else 'CUSUM')


def at_seconds(at):
    return Decimal(0) if at == 'm' else Decimal(at.split('+')[1])


def plant_rows(P, L):
    """the planted rows of list L ('E' the engine, 'R' the replay) in file order: t (seconds from m), coin, up, mode, tt, fid"""
    m_abs = DAY0 + GR.mclock(P); rows = []
    for f in P['fires']:
        if f['L'] == L:
            fid = '%s_%d%s' % (f['coin'], int(m_abs + f['t']), '' if f['stream'] == 'base' else '_' + f['stream'])
            r = dict(t=f['t'], coin=f['coin'], up=f['side'] == 'up', mode=f['mode'], tt=GR.CUSUM[f['stream']], fid=fid)
            rows += [r] + [dict(r) for d in P['dups'] if d == f['id']]
    if L == 'E':
        for v in P['v2']:
            sfx = '' if v['typ'] == 'CUSUM' else ('_base' if v['typ'].startswith('CUSUM_') else '_' + v['typ'])
            rows.append(dict(t=v['t'], coin=v['coin'], up=True, mode='V2', tt=v['typ'], fid='%s_%d%s' % (v['coin'], int(m_abs + v['t']), sfx)))
    for b in P['bads']:
        if b['L'] == L and b['why'] not in ('nocoin', 'notime'):                          # no coin or no time: no fire (rule 1)
            rows.append(dict(t=b['t'], coin=b['coin'], up=None if b['why'] == 'nodir' else True, mode='' if b['why'] == 'nomode' else 'IGN',
                             tt='CUSUM', fid='BAD_%s' % b['id']))
    return sorted(rows, key=lambda r: r['t'])


def plant_fires(P, L, all_modes):
    """rules 1 to 3, 10, 11 on the planted list: (the fires of D in file order, the repeated fids)"""
    if P['files'].get((L, 'D')) in ('none', 'empty'):
        return [], set()
    seen, out, dupf = set(), [], set()
    for r in plant_rows(P, L):
        rep = r['fid'] in seen; seen.add(r['fid'])
        if GR.day_of(P, r['t']) != 'D' or not r['coin'] or r['tt'] not in TT_KIND or not (all_modes or r['mode'] == 'EXH'):
            continue                                                                       # rule 1
        if rep:
            dupf.add(r['fid']); continue                                                   # rule 3
        out.append(dict(r, kind=TT_KIND[r['tt']] if fid_kind(r['fid']) == TT_KIND[r['tt']] else None))   # rule 10
    return out, dupf


def read(P, L, e, coin, all_modes):
    """the 4 answers and their flags for the coin's fires at e in list L (rules 4 to 6, 8, 12)"""
    if not GR.present(P, L, GR.day_of(P, e)):
        return ['EMPTY:NO_FILE'] * 4, [[]] * 4                                             # rule 8
    fs_all, dupf = plant_fires(P, L, all_modes)
    fs = [f for f in fs_all if f['coin'] == coin and f['t'] == e]                          # rules 6, 12: t equal to e
    if not fs:
        return ['EMPTY:NO_FIRE'] * 4, [[]] * 4
    good = [f for f in fs if f['up'] is not None]
    if not good:
        s1 = s2 = 'EMPTY:BAD_INPUT'; f12 = []                                              # rule 2
    elif len({f['up'] for f in good}) > 1:
        s1 = s2 = 'EMPTY:TWO_SIDES'; f12 = []                                              # rule 6, OPEN-1 A
    else:
        g = good[0]; s1 = 'SHORT' if g['up'] else 'LONG'; s2 = '1' if g['up'] else '0'    # rules 4 to 6: the first by the file's order
        f12 = ['DUPLICATE_ROW'] if g['fid'] in dupf else []                               # rule 3
    js = sorted(fs, key=lambda f: f['fid'])                                                # rule 12: the order of the fids
    f34 = ['DUPLICATE_ROW'] if any(f['fid'] in dupf for f in js) else []
    s3 = 'EMPTY:BAD_INPUT' if any(f['kind'] is None for f in js) else '_AND_'.join(f['kind'] for f in js)
    return [s1, s2, s3, str(len(js))], [f12, f12, [] if s3.startswith('EMPTY') else f34, f34]


def answer(P, s, at='m', coin=None):
    if P['bad']:
        return None
    if 'changed' in (P['files'].get(('E', 'D')), P['files'].get(('R', 'D'))):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})     # rule 8
    e = at_seconds(at); c = (coin or 'ETH').split(':')[0]; k = NAMES.index(s['setting'])
    v, fl = read(P, 'E', e, c, False)
    vr = read(P, 'R', e, c, False)[0]; va = read(P, 'E', e, c, True)[0]
    return dict(value=v[k], flags=fl[k], known_at=float(e), stale=False,
                variants={'V-REPLAY': vr[k], 'V-ALLMODES': va[k]})                         # rule 7: known_at = t = e; never stale


def _path(p):
    """a file as the Mac sees it, or, in the VM, its /Volumes link read under ~/mnt"""
    if os.path.exists(p):
        return p
    if os.path.islink(p) and os.readlink(p).startswith('/Volumes/'):
        q = os.path.expanduser('~/mnt/' + os.readlink(p)[len('/Volumes/'):])
        return q if os.path.exists(q) else None
    return None


def _us(s):
    """seconds as written -> exact integer microseconds; None when not a number or not exact at a microsecond"""
    if not isinstance(s, str) or not s.strip():
        return None
    try:
        d = Decimal(s.strip()) * 1000000
    except (InvalidOperation, ValueError):
        return None
    return int(d) if d.is_finite() and d == d.to_integral_value() else None


def _engine(D, VA):
    """the engine file of D (rule 8: .jsonl, else .jsonl.gz), every line as json (numbers kept as written): (name, rows) or (None, None)"""
    for n in ('layer2_fires_%s.jsonl' % D, 'layer2_fires_%s.jsonl.gz' % D):
        p = _path(os.path.join(VA, 'db', 'data_storage', n))
        if p:
            rows = []
            with (gzip.open if n.endswith('.gz') else open)(p, 'rb') as fh:
                for raw in fh:
                    try:
                        r = json.loads(raw.decode('utf-8'), parse_float=str, parse_int=str)
                    except Exception:
                        r = {}
                    rows.append(r if isinstance(r, dict) else {})
            return n, rows
    return None, None


def _replay(D, FOR):
    """the replay FIRES file of D named by the chain's index (its t the column t_full): (name, rows) or (None, None)"""
    ip = _path(os.path.join(FOR, INDEX_REL))
    if not ip:
        return None, None
    rr = [r for r in csv.DictReader(open(ip, encoding='utf-8'), delimiter='\t') if r.get('day') == D]
    p = _path(os.path.join(FOR, rr[0]['fires_file'])) if rr else None
    if not p:
        return None, None
    rows, hdr = [], None
    with open(p, 'r', encoding='utf-8', newline='') as fh:
        for ln, line in enumerate(fh, 1):
            f = line.rstrip('\r\n').split('\t')
            if ln == 1:
                hdr = f; continue
            r = dict(zip(hdr, f)); r['t'] = r.get('t_full'); rows.append(r)
    return os.path.basename(p), rows


def _fires(rows, D, all_modes):
    """rules 1 to 3, 10, 11 on the raw rows of a real day, in file order: (the fires, the repeated fids)"""
    d0 = int(datetime.datetime.strptime(D, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * 1000000
    seen, out, dupf = set(), [], set()
    for r in rows:
        s = lambda k: r.get(k) if isinstance(r.get(k), str) else ''
        fid = s('fid'); rep = bool(fid) and fid in seen
        if fid:
            seen.add(fid)
        t = _us(r.get('t')); c = s('coin'); tt = s('trigger_type')
        if t is None or not (d0 <= t < d0 + 86400 * 1000000) or not c or tt not in TT_KIND or not (all_modes or s('mode') == 'EXHAUSTION'):
            continue                                                                       # rule 1
        if rep:
            dupf.add(fid); continue                                                        # rule 3
        dr = s('dir'); up = True if dr == 'LONG' else (False if dr == 'SHORT' else None)  # rules 2, 4: the file's LONG is up
        out.append(dict(fid=fid, coin=c, t=t, up=up, kind=TT_KIND[tt] if fid_kind(fid) == TT_KIND[tt] else None))   # rule 10
    tw = {}
    for f in out:
        tw[(f['coin'], f['t'])] = tw.get((f['coin'], f['t']), 0) + 1
    for f in out:
        f['twins'] = tw[(f['coin'], f['t'])]                                               # rule 11
    return out, dupf


def real(D, FOR):
    """the three lists of a real day D read apart: ({'value' | 'replay_off' | 'all_modes_off': (has, fires, repeated fids)}, file names)"""
    ne, er = _engine(D, os.path.dirname(os.path.abspath(FOR))); nr, rr = _replay(D, FOR)
    R = {'value': (ne is not None,) + _fires(er or [], D, False), 'all_modes_off': (ne is not None,) + _fires(er or [], D, True),
         'replay_off': (nr is not None,) + _fires(rr or [], D, False)}
    return R, dict(engine=ne, replay=nr)


def real_rows(R, L, k):
    """{fid: (answer, flags, t_us)} of setting k (0 S01 to 3 S04) at every fire of list L, in file order (rules 2 to 5, 10, 11)"""
    has, fs, dupf = R[L]; out = {}
    for f in fs:
        if k == 2:
            v = f['kind']
        elif k == 3:
            v = str(f['twins'])
        elif f['up'] is None:
            v = None
        else:
            v = ('SHORT' if f['up'] else 'LONG') if k == 0 else ('1' if f['up'] else '0')
        out[f['fid']] = (v if v is not None else 'EMPTY:BAD_INPUT', ['DUPLICATE_ROW'] if v is not None and f['fid'] in dupf else [], f['t'])
    return out
