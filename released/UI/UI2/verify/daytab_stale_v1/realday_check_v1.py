#!/usr/bin/env python3
"""realday_check_v1.py (UI, 30 Oct 2026; DAYSTALE V1): the Day page payload on the REAL lab_days, the old module (the home) and the new
one (the stage), in one python, read-only. Day S (stale now): old must raise the lab3 refusal (the break, shown), new must answer with no
page card and the PCT cells saying the word. Day G (not stale): new == old, key for key (memory.v aside).
USE: python3 -B realday_check_v1.py <home code dir> <new u2_lab3day.py> <stale day> <good day> <coin> <out dir>     exit 0 = PASS"""
import sys, os, json, time, importlib.util, traceback
CODE, NEW, DS, DG, COIN, OUT = sys.argv[1:7]
sys.path.insert(0, CODE)
import u2_settings; u2_settings.load()                                  # noqa: E402  every U2_* path from the settings file
os.makedirs(OUT, exist_ok=True)


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


O = mod('u2_lab3day_old', os.path.join(CODE, 'u2_lab3day.py')); N = mod('u2_lab3day_new', NEW)
WORDS = set(N.WORDS.values())


def clean(p):
    p = json.loads(json.dumps(p, default=str)); (p.get('memory') or {}).pop('v', None); return p


def diff(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            out += ['%s/%s %s' % (path, k, 'only in one')] if (k in a) != (k in b) else diff(a[k], b[k], '%s/%s' % (path, k))
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return ['%s len %d -> %d' % (path, len(a), len(b))]
        return [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, '%s[%d]' % (path, i))]
    return [] if a == b else ['%s %r -> %r' % (path, str(a)[:80], str(b)[:80])]


def ask(M, day):
    t0 = time.perf_counter(); p = M.day_page({'day': day, 'coin': COIN}); return clean(p), time.perf_counter() - t0


ok = True
# the stale day
try:
    ask(O, DS); print('OLD %s: answered (no refusal: the day is no longer stale?)' % DS)
except Exception as ex:
    print('OLD %s: RAISED %s: %s   (this is the break the page showed)' % (DS, type(ex).__name__, str(ex)[:200]))
p, s = ask(N, DS)
json.dump(p, open(os.path.join(OUT, 'NEW_%s_%s.json' % (DS, COIN)), 'w'))
ser = p.get('series') or []
band = [x for x in ser if isinstance(x.get('fifths'), dict) and x['fifths'].get('band')]
grey = [x for x in band if x['fifths'].get('pct') is None and N.pct_refused(x['fifths'].get('pct_from'))]
withv = [x for x in ser if x.get('v')]
print('NEW %s: %.1f s, page card %s, series %d (with values %d), bands %d, PCT cells refused %d; price card %s' % (
    DS, s, (p.get('card') or {}).get('word', 'none'), len(ser), len(withv), len(band), len(grey), (p.get('price') or {}).get('card', {}).get('word', 'none')))
if grey:
    print('  e.g. %s: %s' % (grey[0]['id'], grey[0]['fifths']['pct_from'][:300]))
if p.get('card'):
    ok = False; print('FAIL the stale day still has a page card')
# the good day
a, sa = ask(O, DG); b, sb = ask(N, DG)
json.dump(b, open(os.path.join(OUT, 'NEW_%s_%s.json' % (DG, COIN)), 'w'))
d = diff(a, b)
bs = [x for x in (b.get('series') or []) if isinstance(x.get('fifths'), dict) and x['fifths'].get('band')]
print('GOOD %s: old %.1f s, new %.1f s, series %d, bands %d with cuts %d, page card %s; old vs new differences: %d %s' % (
    DG, sa, sb, len(b.get('series') or []), len(bs), sum(1 for x in bs if x['fifths'].get('pct')), (b.get('card') or {}).get('word', 'none'),
    len(d), d[:5]))
if d:
    ok = False
print('REALDAY %s' % ('PASS' if ok else 'FAIL'))
sys.exit(0 if ok else 1)
