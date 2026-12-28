"""ll_l4_seal_flow.py (Live/live_layer V1.4, LIVE4_LL 6 Nov 2026; ARCHITECTURE.md V1.4 3.1 V4-R5, 5.2; layer L4): the two parts of a live
day V1_3_6 left unsealed (engine_v16 docstring: "The flow rows and bands are NOT sealed yet"), written through lab3.write like every other
part of lab_days_live, from the engine state the seal child rebuilds (nothing is computed here: the rows are the values AS USED):
  FLOW_LIVE  CLOCK 60 s  every B1-B3 code of the flow block (engine.flow_store[D]: '<group>.<code>', e.g. B1.S03, B1.S10,
                         B2.S03.coverage): value v, reason (flow_names[why]), stale st, known_at kn; coins of the engine, + MARKET
                         when the code has market rows (scope market or coin+market, from the rows)
  BAND_LIVE  CLOCK       BAND.A1.S01, BAND.A1.S02 (5 s; engine.a1_band[D]: p1, p2) and BAND.<flow code> (60 s; flow_store p): the band
                         p as used (-128 NO_BAND: an empty with reason NO_BAND); BANDDAY.A1 (5 s) and BANDDAY.<flow code> (60 s): the
                         band table's day used (0: none, an empty with reason NO_TABLE); known_at = the value's own (A1: its step's kn)
Both are written BEFORE the V1_3_6 parts (engine.seal: this, then seal_v9.seal_day), so a day whose part A1 exists has its flow rows and
bands whole: the band table child (ll_l4_bandtable) takes a day as sealed by its A1 part. A part whose index already holds the same seal
and sources is skipped (seal_v9._up_to_date: 'UP TO DATE'), never rewritten. Returns {part: sha16 of its value files}."""
import os

import livelayer_v1_seal_v9 as SEAL
from livelayer_v1_band_v1 import NO_BAND

FLOW_PART, BAND_PART = 'FLOW_LIVE', 'BAND_LIVE'
A1_STEP_S, FLOW_STEP_S = 5, 60


def _scope(keys):
    m = 'MARKET' in keys; c = bool(set(keys) - {'MARKET'})
    return 'coin+market' if (m and c) else ('market' if m else 'coin')


def flow_codes(seg):
    """{code: scope} of one day's flow store segment ({code: {coin: columns}})"""
    return {code: _scope(by) for code, by in sorted(seg.items()) if by}


_KNOWN = {}


def _cat(codes, W=None):
    """the lab3.write catalog rows of these codes: {code: (clock s, scope)} -> {code: {kind, clock, exact_k, scope}}; V1.4.1 (REVIEW_V1_4_R1
    A3): exact_k as the research catalog has it (lab3.write.load_catalog, METRICS_V1 of the release tree: B1.S01, B1.S02, B1.S10, B1.S11
    True), so FLOW_LIVE stores known_at (k) exactly where research's BASE.B1 does; a code the catalog does not hold: False"""
    if W is not None and not _KNOWN:
        _KNOWN.update(W.load_catalog())
    return {code: {'kind': 'CLOCK', 'clock': int(clock), 'exact_k': bool((_KNOWN.get(code) or {}).get('exact_k')), 'scope': sc}
            for code, (clock, sc) in codes.items()}


def seal_flow(engine, day, root):
    """FLOW_LIVE and BAND_LIVE of day D into root (the seal child: engine rebuilt from the snapshot); {part: sha16} of those written or up to date"""
    W, BN, DY = SEAL.lab3(engine.cfg)
    D = int(day); d0 = SEAL.day_start_us(D); d1 = d0 + SEAL.DAY_US
    seal = SEAL.settings(engine); src = SEAL.sources(engine)
    dd = os.path.join(root, 'day=%d' % D)
    out = {}
    names = getattr(engine, 'flow_names', None) or ['']
    fseg = (getattr(engine, 'flow_store', None) or {}).get(d0) or {}
    fc = flow_codes(fseg)
    coins = list(engine.coins)
    mcoins = coins + (['MARKET'] if any(sc != 'coin' for sc in fc.values()) and 'MARKET' not in coins else [])

    def keys(sc):
        return ['MARKET'] if sc == 'market' else (coins + ['MARKET'] if sc == 'coin+market' else coins)

    def flow_rows(code, field):
        def make(c):
            r = SEAL._rows(); x = fseg.get(code, {}).get(c)
            if x is None:
                return r
            for i in range(len(x['t'])):
                t = x['t'][i]
                if not (d0 <= t < d1):
                    continue
                if field == 'v':
                    v = x['v'][i]; SEAL._add(r, D, t, x['kn'][i], None if v != v else v, bool(x['st'][i]), names[x['why'][i]] if v != v else '')
                elif field == 'p':
                    p = x['p'][i]; SEAL._add(r, D, t, x['kn'][i], None if p == NO_BAND else float(p), bool(x['st'][i]), 'NO_BAND' if p == NO_BAND else '')
                else:
                    b = x['bd'][i]; SEAL._add(r, D, t, x['kn'][i], float(b) if b else None, False, '' if b else 'NO_TABLE')
            return r
        return SEAL.LazyRows(keys(fc[code]), make)

    if fc and not SEAL._up_to_date(dd, FLOW_PART, seal, src):
        codes = {code: {'step': FLOW_STEP_S, 'kind': 'NUMBER', 'rows': flow_rows(code, 'v')} for code in fc}
        W.write_part(root, D, FLOW_PART, codes, mcoins, catalog=_cat({c: (FLOW_STEP_S, sc) for c, sc in fc.items()}, W), sources=src, seal=seal)
    if fc:
        out[FLOW_PART] = SEAL.part_sha16(os.path.join(dd, FLOW_PART))

    aseg = (getattr(engine, 'a1_band', None) or {}).get(d0) or {}
    banded = {c: sc for c, sc in fc.items() if not c.endswith('.coverage')}     # the engine bands no coverage code (_flow_close)
    if (aseg or banded) and not SEAL._up_to_date(dd, BAND_PART, seal, src):
        a1o = engine.out.a1.get(d0, {})

        def a1_rows(field):
            def make(c):
                r = SEAL._rows(); x = aseg.get(c)
                if x is None:
                    return r
                y = a1o.get(c); kn = {} if y is None else {y['k'][i]: y['kn'][i] for i in range(len(y['k']))}
                for i in range(len(x['k'])):
                    k = x['k'][i]; tk = k * A1_STEP_S * SEAL.US
                    if not (d0 <= tk < d1):
                        continue
                    known = kn.get(k, tk)
                    if field == 'bd':
                        b = x['bd'][i]; SEAL._add(r, D, tk, known, float(b) if b else None, False, '' if b else 'NO_TABLE')
                    else:
                        p = x[field][i]; SEAL._add(r, D, tk, known, None if p == NO_BAND else float(p), False, 'NO_BAND' if p == NO_BAND else '')
                return r
            return SEAL.LazyRows(coins, make)
        codes, cat = {}, {}
        if aseg:
            for code, field in (('BAND.A1.S01', 'p1'), ('BAND.A1.S02', 'p2'), ('BANDDAY.A1', 'bd')):
                codes[code] = {'step': A1_STEP_S, 'kind': 'NUMBER', 'rows': a1_rows(field)}; cat[code] = (A1_STEP_S, 'coin')
        for code, sc in banded.items():
            codes['BAND.' + code] = {'step': FLOW_STEP_S, 'kind': 'NUMBER', 'rows': flow_rows(code, 'p')}; cat['BAND.' + code] = (FLOW_STEP_S, sc)
            codes['BANDDAY.' + code] = {'step': FLOW_STEP_S, 'kind': 'NUMBER', 'rows': flow_rows(code, 'bd')}; cat['BANDDAY.' + code] = (FLOW_STEP_S, sc)
        W.write_part(root, D, BAND_PART, codes, mcoins if banded else coins, catalog=_cat(cat), sources=src, seal=seal)
    if aseg or banded:
        out[BAND_PART] = SEAL.part_sha16(os.path.join(dd, BAND_PART))
    return out
