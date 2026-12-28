"""test_calendar_refresh_v1.py (Scribe, live owner, 8 Dec 2026; V1.5):
news_class_run_v1.calendar_items(now) gives the crypto expiries of now's window. Planted: the macro calendar empty (calendar_rows
replaced), the expiry rules real. A: built at a start 15 days back (23 Nov 2026 18:00Z), the calendar of 8 Dec 2026 18:00Z holds no crypto
event (the fault). B: built again at 8 Dec, it holds the 25 Dec expiries. Teeth: A must be empty, B must not.
  python3 -B test_calendar_refresh_v1.py <code>"""
import calendar as _c, os, sys
code = sys.argv[1]; sys.path.insert(0, code); os.chdir(code)
import news_class_run_v1 as RUN
from nc_l1_settings import load_settings
from nc_l3_calendar import calendar_json
US = 1_000_000
RUN.calendar_rows = lambda reader: ([], None)
S = load_settings()
start = _c.timegm((2026, 11, 23, 18, 0, 0)) * US; now = _c.timegm((2026, 12, 8, 18, 0, 0)) * US
a = calendar_json([], RUN.calendar_items(None, start, S), now)['crypto']
b = calendar_json([], RUN.calendar_items(None, now, S), now)['crypto']
names = sorted({r['name'] for r in b}); days = sorted({r['time_utc'] // (86400 * US) for r in b})
ok = len(a) == 0 and len(b) >= 2 and any('expiry' in n for n in names)
print('%s test_calendar_refresh_v1: built at the start %d crypto events in the 8 Dec window (want 0); built on 8 Dec %d (%s)'
      % ('PASS' if ok else 'FAIL', len(a), len(b), '; '.join(names)))
sys.exit(0 if ok else 1)
