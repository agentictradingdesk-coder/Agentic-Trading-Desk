"""oracle_check.py (input_health V0.3 tests, GPT REVIEW M5): a second, independent and deliberately simple computation of input states
and verdicts from the raw arrivals (no state kept, every answer recomputed from the arrival list), and a checker of an action
record against it. Used only by tests (and the strategy layer's P5); never by a service.
arrivals: [(code, scope, event_ts, avail_ts)]; record: [dict(t, phase, coin, word, acted)]; opportunities: [(t, phase, coin)]."""
WORST = ['FRESH', 'CARRIED', 'RECOVERING', 'UNKNOWN', 'STALE']


def oracle_state(con, arrivals, code, scope, now):
    row = con[code]
    known = sorted((av, i, ev) for i, (c, s, ev, av) in enumerate(arrivals) if c == code and s == scope and av <= now and ev <= av + 1.0)
    last_ev = last_av = None; run = 0
    for av, _, ev in known:
        if last_ev is not None and ev <= last_ev:
            continue
        run = 1 if (last_av is None or av - last_av > row.max_stale_s) else run + 1
        last_ev, last_av = ev, av
    if last_av is None:
        w = 'UNKNOWN'
    elif now - last_av <= row.max_stale_s:
        w = 'FRESH' if run >= row.recover_n else 'RECOVERING'
    elif row.carry_max_s and now - last_av <= row.carry_max_s and run >= row.recover_n:
        w = 'CARRIED'
    else:
        w = 'STALE'
    cause = ''
    for u in row.upstream:
        uw = oracle_state(con, arrivals, u, 'MARKET' if con[u].scope_kind == 'market' else scope, now)[0]
        if WORST.index(uw) > WORST.index(w):
            w, cause = uw, u
    return w, cause


def oracle_verdict(con, card, arrivals, phase, now, coin):
    req, carry_ok = card.phases[phase]
    bad, deg = [], []
    for code in req:
        w, cause = oracle_state(con, arrivals, code, 'MARKET' if con[code].scope_kind == 'market' else coin, now)
        if w in ('UNKNOWN', 'RECOVERING', 'STALE') or (w == 'CARRIED' and code not in carry_ok):
            bad.append('%s:%s%s' % (code, w, '(%s)' % cause if cause else ''))
        elif w == 'CARRIED':
            deg.append('%s:CARRIED' % code)
    if bad:
        return 'INVALID', tuple(bad)
    if deg:
        return 'DEGRADED', tuple(deg)
    return 'VALID', ()


def check(con, card, arrivals, record, opportunities):
    """problems (empty = the record is right): NO_OPPORTUNITY (a vacuous proof), NO_ROW (a dropped row), MISSING_VERDICT,
    WORD_DIFFERS (a verdict not equal to the oracle), ACTED_ON_INVALID, NOT_TAKEN (allowed by the oracle but not acted: an inert system)"""
    if not opportunities:
        return ['NO_OPPORTUNITY']
    by = {(r['t'], r['phase'], r['coin']): r for r in record}
    out = []
    for t, ph, c in opportunities:
        r = by.get((t, ph, c))
        if r is None:
            out.append('NO_ROW %s %s %s' % (t, ph, c)); continue
        w = oracle_verdict(con, card, arrivals, ph, t, c)[0]
        if r.get('word') is None:
            out.append('MISSING_VERDICT %s %s %s' % (t, ph, c)); continue
        if r['word'] != w:
            out.append('WORD_DIFFERS %s %s %s %s!=%s' % (t, ph, c, r['word'], w))
        if r.get('acted') and 'INVALID' in (r['word'], w):
            out.append('ACTED_ON_INVALID %s %s %s' % (t, ph, c))
        if w != 'INVALID' and not r.get('acted'):
            out.append('NOT_TAKEN %s %s %s' % (t, ph, c))
    return out
