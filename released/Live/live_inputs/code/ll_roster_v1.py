"""ll_roster_v1.py (LIVE4, 6 Nov 2026; LIVE_CHANGE T4 step 7; updated by a LIVE4 release job when the weekly roster changes): the coins and Binance symbols of live_inputs
settings/data/ROSTER_LIVE.tsv (coin, binance_symbol; the rows of the week's knowledge/roster/ROSTER_<monday>.csv copied by the release
build, its sha16 in the file's first line), never the dev tree. The table holds for every day: a new week is a new release.
  load(tsv) -> (tsv, sha16, [(coin, symbol)]) in prod_E2_v1.roster's own shape
  patch(*mods, tsv) -> every producer module's roster(D, forensics) answers the table (prod_E2_v1, prod_E3_v1, prod_E1_*: they read
      ROSTER_<monday>.csv under the 'forensics' folder they are given)
  coins(tsv) -> [coin] in the table's order"""
import csv, hashlib


def load(tsv):
    rows = [r for r in csv.DictReader((l for l in open(tsv) if not l.startswith('#')), delimiter='\t')]
    if not rows:
        raise SystemExit('REFUSED ROSTER_EMPTY %s' % tsv)
    bad = [r.get('coin') for r in rows if not r.get('coin') or not r.get('binance_symbol')]
    if bad:
        raise SystemExit('REFUSED ROSTER_ROW %s (%s)' % (bad[:5], tsv))
    sha = hashlib.sha256(open(tsv, 'rb').read()).hexdigest()[:16]
    return tsv, sha, [(r['coin'], r['binance_symbol']) for r in rows]


def coins(tsv):
    return [c for c, s in load(tsv)[2]]


def patch(tsv, *mods):
    got = load(tsv)
    for m in mods:
        if hasattr(m, 'roster'):
            m.roster = lambda D, forensics=None, _g=got: _g
    return got
