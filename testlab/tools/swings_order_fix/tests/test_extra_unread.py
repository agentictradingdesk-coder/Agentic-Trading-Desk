"""T3 extra (tester3, 2026-12-09; rewritten at T2 by ruling 21 point 3): Bars.unread, in-process.

Claim (rulings 16, 18, 21 point 3): a minute is unread (not known) only when its day is refused by the guard (not in
guard_v9g.ALLOWED_CD); an allowed day that was simply not read, even between read days, is never unread; with no read days
nothing is unread. Types copy SWINGS_V0_1: t int64 unix s minute END, prices float64. Day d0 owns (d0, d0+86400].
"""
import importlib.util
import sys
from datetime import datetime, timezone

import numpy as np

import swings_order_fix as S

GUARD = '${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py'
D0 = 1767312000  # 2026-01-02 00:00Z
DAY = 86400


def guard():
    """guard_v9g loaded by path, once per process"""
    if 'guard_v9g' in sys.modules:
        return sys.modules['guard_v9g']
    spec = importlib.util.spec_from_file_location('guard_v9g', GUARD)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['guard_v9g'] = mod
    spec.loader.exec_module(mod)
    return mod


def allowed(d0):
    """is the BTC day starting at d0 (unix s) in ALLOWED_CD"""
    return ('BTC', datetime.fromtimestamp(d0, timezone.utc).strftime('%Y-%m-%d')) in guard().ALLOWED_CD


def middle_day(want_allowed):
    """d0 of a BTC day whose two neighbours are allowed and which is itself allowed (True) or refused (False)"""
    for i in range(400):
        d = D0 - i * DAY
        if allowed(d - DAY) and allowed(d + DAY) and allowed(d) == want_allowed:
            return d
    raise AssertionError(f'no BTC day with allowed neighbours and allowed={want_allowed} in the 400 days before 2 Jan 2026')


def bars_on(days):
    """Bars with one minute read on each day d0 of days"""
    t = np.array([d + 60 for d in days], np.int64)
    return S.Bars(np.ones(len(t)), np.ones(len(t)), t)


def test_extra_unread_without_times_is_never_unread():
    b = S.Bars(np.ones(3), np.ones(3))
    assert b.unread(D0 + 60) is False


def test_extra_unread_with_no_rows_is_never_unread():
    b = S.Bars(np.zeros(0), np.zeros(0), np.zeros(0, np.int64))
    assert b.unread(D0 + 60) is False


def test_extra_unread_day_between_read_days():
    """a minute on a day the guard refuses, lying between two read (allowed) days, is unread"""
    d = middle_day(False)
    b = bars_on([d - DAY, d + DAY])
    assert b.unread(d + 60) is True
    assert b.unread(d - DAY + 60) is False
    assert b.unread(d) is False  # 00:00 of the refused day ends a minute of the day before, a read day


def test_extra_unread_allowed_day_not_read_is_never_unread():
    """ruling 16 / 21 point 3: an allowed day between read days, not itself read, is not unread"""
    d = middle_day(True)
    b = bars_on([d - DAY, d + DAY])
    assert b.unread(d + 60) is False
    assert b.unread(d + DAY // 2) is False
