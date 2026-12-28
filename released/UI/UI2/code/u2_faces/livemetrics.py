#!/usr/bin/env python3
"""u2_faces/livemetrics.py -- THE LIVE METRICS TAB (UI2 V2.35, UI seat, 2 Nov 2026). /livemetrics/?code=X: every metric the live export holds, its cadence, the age of its newest value, late or on time; with code, its newest value per coin.
This face opens no data file itself. The cadence and the name come from METRICS_V1 through lab3.catalog (u2_lab3day.catalog). PAPER F258."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import u2_readers.live_cadence as CAD                            # noqa: E402
import u2_readers.live_now as NOW                                # noqa: E402

FACE_JS = '/static/livemetrics.js'
SUB = ('Every metric of the live layer, each against its own clock: 5 s, 30 s or 1 min. Late means the next value should have arrived by now (a cadence after the last arrival, + 1 s) and has not. Known after is the wait before a value is published, shown as a number. Asked again every 5 s.')

# V2.62: the live engine's own rows (alarms C0, A01, A02, its price
# bins and state) are in no name list; their words, from the meanings of team/LIVELAYER/CATALOG_V1.tsv and CATALOG_SEAL_V1.tsv
ENGINE_WORDS = {
    'PRICE.px': 'price close (3 s bin)', 'PRICE.hi': 'price high (3 s bin)', 'PRICE.lo': 'price low (3 s bin)', 'PRICE.n': 'price trades (3 s bin)',
    'PRICE.tl': 'price last trade time (3 s bin)', 'STATE.size': 'entries held for the coin',
    'C0': 'price swing alarm up sum', 'C0.S_up': 'price swing alarm up sum', 'C0.S_dn': 'price swing alarm down sum',
    'C0.R_up': 'price swing alarm up run', 'C0.R_dn': 'price swing alarm down run', 'C0.sigma': 'price swing alarm sigma',
    'C0.feeds': 'price swing alarm prices fed', 'C0.warm': 'price swing alarm warmed up',
    'A01.S': 'burst alarm forced sum 60 s', 'A01.bar': 'burst alarm line (6 h p99.9)', 'A01.cover': 'burst alarm share of valid sums',
    'A01.refr_left': 'burst alarm rest steps left',
    'A02.f15': 'peak alarm forced sum 15 s', 'A02.f15.eid': 'peak alarm forced sum 15 s, its episode',
    'A02.peak15': 'peak alarm largest 15 s sum so far', 'A02.peak15.eid': 'peak alarm largest 15 s sum so far, its episode',
    'A02.grown': 'peak alarm grown since the onset', 'A02.grown.eid': 'peak alarm grown since the onset, its episode',
    'A02.quiet': 'peak alarm quiet run so far', 'A02.quiet.eid': 'peak alarm quiet run so far, its episode',
}


def cadence_of(code):
    """(cadence in s or None, short name) from METRICS_V1; a code it does not list has neither"""
    import u2_lab3day as L
    r = L.catalog().lines.get(code)
    if not r:                                                     # V2.62: a context reading's name from its list
        return None, (NOW.names().get(code) or ('',))[0] or ENGINE_WORDS.get(code, '')
    try:
        return float(r.get('step_s')) or None, r.get('short', '')
    except (TypeError, ValueError):
        return None, r.get('short', '')


def livemetrics(params):
    out = CAD.answer(cadence_of, code=params.get('code') or None, store=params.get('store') or None)
    out.update({'title': 'Live metrics', '_face_js': FACE_JS, '_sub': SUB})
    if isinstance(out, dict) and out.get('code'):
        out['code_name'] = cadence_of(out['code'])[1]                 # V2.62: the per-coin table is titled by name
    return out


def livenow(params):
    """V2.38 : every new live metric of one coin and of the market, for the Live tab"""
    out = NOW.answer(cadence_of, params.get('coin') or 'BTC')
    if params.get('open') == '1' and isinstance(out, dict) and 'coin_rows' in out:   # V2.48: the rows of the open groups only; the counts stay
        cg, mg = params.get('cg') or '', params.get('mg') or ''
        out['coin_n'] = len(out.get('coin_rows') or []); out['market_n'] = len(out.get('market_rows') or [])
        out['coin_rows'] = [r for r in out.get('coin_rows') or [] if cg and r.get('group') == cg]
        out['market_rows'] = [r for r in out.get('market_rows') or [] if mg and r.get('group') == mg]
        out['rows_of'] = {'coin': cg, 'market': mg}
    return out


ROUTES = [('/livemetrics/', livemetrics), ('/livenow/', livenow)]
