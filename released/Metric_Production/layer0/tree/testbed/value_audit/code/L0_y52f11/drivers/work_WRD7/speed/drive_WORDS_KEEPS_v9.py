#!/usr/bin/env python3
"""drive_WORDS_KEEPS_v9.py (WRD7 for the JUDGE, 7 Oct 2026, FOR WRD7 14:33:11Z: SPEED, PREP_WORDS_KEEPS). PAPER F258. EDITION 9 =
edition 8 (code/drive_WORDS_KEEPS_v8.py 92cef7abdd5153f8, ARC, imported whole and checked by its sha16: every mode, keep, place, byte
rule, and its keep_a1 and keep_c1f) with ONE change, in a CHECK only, no value: the c1f keep's check against at().
  Edition 8 (as 6) checks the batch's S25 and S25.engine_off of the first 3 fires of D against prod_C1.at(t, coin, fid=fid). at() runs
  C1's coin_job for EVERY roster coin and BTC, book and quotes, on the 2 points [the fire's minute start, t] (C1._run), to give the coin's
  S25 row (the rows of the coin named, rule 12: S25 is a fire-second setting, so the row at t) and the engine's value beside (rule 17);
  the other 37 coins' rows feed only the market and BTC names, which the check does not read. That is about 40 to 50 s a fire on 20 Jul
  (3 fires: most of the keep's 171 s).
  Edition 9 makes at()'s two names of each checked fire as at() makes them, on the fire's own coin alone: the roster of D (C1.roster);
  no roster: the NO_ROSTER row (rule 11); a coin off the roster: no row, as at(); else C1.coin_job((coin, symbol, [minute start, t],
  None, None, None, True, None)) (at()'s job tuple: store, packs, expected None, on the roster, d0 None), the rows C1.coin_row(coin, P, r)
  over C1.own(points, 'S25', None) zipped with the coin's ('S25', 'B') results (C1._rows), the row at t (window_ends_at 'fire second',
  else the minute start, as at()); S25.engine_off = (coin, t, v, t, False, reason, '') from C1.engine_value(t, coin, fid) (at()'s call).
  The checked fires are edition 8's (the first 3 of the FS fires; the roster fires left without a batch row are still checked by the
  real at() inside edition 8's keep_c1f, check=0). A difference stops (rc 5) before any keep of the day is written, as edition 8.
  Every keep's object, name, place and bytes are edition 8's (keep_c1f's object is edition 8's keep_c1f(D, fires, workers, 0)).
  python3 drive_WORDS_KEEPS_v9.py <edition 6's arguments>"""
import hashlib, os, sys
V8 = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code/drive_WORDS_KEEPS_v8.py'; V8_SHA16 = '817f30f730e31318'
if hashlib.sha256(open(V8, 'rb').read()).hexdigest()[:16] != V8_SHA16:
    raise SystemExit('STOP: %s is not the installed edition 8 %s' % (V8, V8_SHA16))
import importlib.util
_spec = importlib.util.spec_from_file_location('drive_WORDS_KEEPS_v8', V8); K8 = importlib.util.module_from_spec(_spec)
sys.modules['drive_WORDS_KEEPS_v8'] = K8; _spec.loader.exec_module(K8)
K6 = K8.K6; P = K6.P


def own_coin_at(C1, f):
    """at(f['t'], f['coin'], fid=f['fid'])'s names S25 and S25.engine_off, made as at() makes them, on the fire's own coin alone"""
    e, coin = f['t'], f['coin']
    D = C1.day_of(e); d0 = C1.day_start(D); m_r = e - (e - d0) % C1.MIN
    ro = C1.roster(D); points = [m_r, e]
    s = next(x for x in C1.SET if x['setting'] == 'S25')
    if ro is None:
        s25 = (coin, e, None, e, False, 'NO_ROSTER', '')
    else:
        sym = dict(ro[2]).get(coin)
        if sym is None:
            return {}
        c, o, fl = C1.coin_job((coin, sym, points, None, None, None, True, None))
        mine = [C1.coin_row(coin, Pt, r) for Pt, r in zip(C1.own(points, 'S25', None), o[('S25', 'B')])]
        s25 = mine[1] if s['window_ends_at'] == 'fire second' else mine[0]
    v, rs = C1.engine_value(e, coin, f['fid'])
    return {'S25': s25, 'S25.engine_off': (coin, e, v, e, False, rs, '')}


def keep_c1f(D, fires, workers, check=3):
    import edition_loader_v1 as EL; C1 = EL.load('C1')
    name, (obj, man), chk = K8.keep_c1f(D, fires, workers, 0)
    S25, ENG = obj['S25'], obj['S25.engine_off']; bad = 0
    for f in fires[:check]:
        o = own_coin_at(C1, f)
        same = o.get('S25') == S25.get(f['fid']) and o.get('S25.engine_off') == ENG.get(f['fid'])
        bad += 0 if same else 1
        P('CHECK9 %s %s %s: at() on its own coin %r %r, batch %r %r: %s' % (D, f['fid'], f['coin'], o.get('S25'), o.get('S25.engine_off'),
          S25.get(f['fid']), ENG.get(f['fid']), 'EQUAL' if same else 'DIFFER'))
    P('CHECK C1F %s (edition 9): at()\'s S25 and S25.engine_off on the fire\'s own coin, the first %d fires: %s' % (
      D, min(check, len(fires)), 'EQUAL' if not bad else 'DIFFER (%d)' % bad))
    if bad:
        P('STOP: the batch differs from at(); nothing written'); sys.exit(5)
    return name, (obj, man), chk


K6.keep_c1f = keep_c1f


def main():
    P('KEEPS EDITION 9 %s: edition 8 %s with the c1f check of at() made on the fire\'s own coin' % (
      hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16], V8_SHA16))
    K6.main()


if __name__ == '__main__':
    main()
