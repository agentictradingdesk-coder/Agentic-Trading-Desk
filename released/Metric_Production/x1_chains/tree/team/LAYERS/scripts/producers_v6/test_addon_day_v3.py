"""test_addon_day_v3.py (LAYERS, 22 Oct 2026): the one change of addon_day_v3 (LAST_OK = the day before today, UTC), on the module itself
and on plants. python3 -B test_addon_day_v3.py -> 'N of N OK, P of P plants caught'"""
import datetime, importlib.util, os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__))


def load(src=None):
    if src is None:
        sp = importlib.util.spec_from_file_location('ad3', os.path.join(HERE, 'addon_day_v3.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
    m = types.ModuleType('p'); m.__file__ = os.path.join(HERE, 'addon_day_v3.py'); exec(compile(src, m.__file__, 'exec'), m.__dict__); return m


def refused(M, days):
    try:
        M.guard(days); return False
    except M.Refused:
        return True


def checks(M):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    y = (today - datetime.timedelta(days=1)).strftime('%Y%m%d'); t = today.strftime('%Y%m%d'); tm = (today + datetime.timedelta(days=1)).strftime('%Y%m%d')
    return [('G1 LAST_OK is yesterday (UTC)', M.LAST_OK == y),
            ('G2 yesterday passes the guard', not refused(M, [y])),
            ('G3 19 Oct (the old last day) passes', not refused(M, ['20261019'])),
            ('G4 20 Oct passes (the old guard refused it)', not refused(M, ['20261020'])),
            ('G5 today is refused', refused(M, [t])),
            ('G6 tomorrow is refused', refused(M, [tm])),
            ('G7 FIRST_OK unchanged', M.FIRST_OK == '20250909' and refused(M, ['20250908']))]


if __name__ == '__main__':
    res = checks(load()); bad = [k for k, ok in res if not ok]
    for k, ok in res:
        print(('OK   ' if ok else 'FAIL ') + k)
    src = open(os.path.join(HERE, 'addon_day_v3.py')).read()
    old = "timedelta(days=1)).strftime('%Y%m%d')   # v3"
    plants = [('today let through', old, "timedelta(days=0)).strftime('%Y%m%d')   # v3"),
              ('the old fixed day', old, "timedelta(days=1)).strftime('%Y%m%d') and '20261019'   # v3")]
    caught = 0
    for name, o, n in plants:
        assert src.count(o) == 1, name
        try:
            hit = any(not ok for _, ok in checks(load(src.replace(o, n))))
        except BaseException:
            hit = True
        caught += hit; print(('CAUGHT ' if hit else 'MISSED ') + name)
    print('%d of %d OK, %d of %d plants caught' % (len(res) - len(bad), len(res), caught, len(plants)))
    sys.exit(1 if bad or caught < len(plants) else 0)
