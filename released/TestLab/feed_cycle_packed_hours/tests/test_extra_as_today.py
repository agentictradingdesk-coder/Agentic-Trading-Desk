"""Extra tests at T3: the lines of a pass that this change must leave as they are today.

Each test runs on the edition of today too (found by its sha256), so every expected line is a fact about today's program.
The copy program and the purges are replaced by recorders where the test asks what they are called with.
"""
import contextlib
import datetime
import io
import os
import types
from pathlib import Path

import pytest
from test_packed_hours import REC, cy, make_old, old_edition, plant_names, put, run, seal


@pytest.fixture(params=['old', 'new'])
def mod(request):
    return old_edition() if request.param == 'old' else cy


class Out(io.StringIO):
    """Counts the flushes: the job's log shows a line as soon as it is printed."""
    flushes = 0

    def flush(self):
        self.flushes += 1


def said(mod, *argv: str) -> list[str]:
    out = Out()
    with contextlib.redirect_stdout(out):
        assert mod.main(list(argv)) == 0
    lines = out.getvalue().splitlines()
    assert out.flushes == len(lines)
    return lines


def clock(monkeypatch, mod, now: str) -> None:
    """The pass believes that it is the hour `now` (UTC)."""
    class At(datetime.datetime):
        @classmethod
        def utcnow(cls):
            return datetime.datetime.strptime(now, '%Y%m%d%H')
    monkeypatch.setitem(vars(mod), 'datetime', types.SimpleNamespace(datetime=At, timedelta=datetime.timedelta))


def recorder(calls: list, name: str, answer):
    def f(*a):
        calls.append((name, *a))
        return answer(*a)
    return f


def spies(monkeypatch, copy_answer) -> list:
    calls: list = []
    monkeypatch.setattr(cy.cp, 'copy', recorder(calls, 'copy', copy_answer))
    monkeypatch.setattr(cy.pg, 'main', recorder(calls, 'hours', lambda argv: 3))
    monkeypatch.setattr(cy.psd, 'main', recorder(calls, 'days', lambda argv: 4))
    return calls


@pytest.mark.parametrize('now', ['2026102202', '2026102203'])
def test_extra_whole_pass_calls_and_lines(tmp_path, monkeypatch, mod, now):
    """Day 21 is due for its day copy from 03:00Z of day 22 on, not at 02."""
    src, dst = plant_names(tmp_path, [
        ('aay=20261018', 'x'), ('day=2026', 'x'), ('day=20261017', 'x'), ('day=20261018', 'x'), ('day=20261019', 'x'),
        ('day=20261020', 'x'), ('day=20261021', 'x'), ('day=20261022', 'SEALED_2026102200.ok'),
        ('day=20261022', 'SEALED_2026102201.ok'), ('day=20261022', 'SEALED_2026102202.tmp'),
        ('day=20261022', 'MANIFES_2026102202.ok')],
        ['feed_v2_sealed_day=20261018.tar', 'feed_v2_sealed_day=20261018.tar' + REC,
         'feed_v2_sealed_day=20261019.tar' + REC, 'feed_v2_hour=2026102110.tar'])
    for name in ('copy=2026102112', 'hour=20261022', 'hour=2026102110', 'hour=2026102111', 'hour=2026102112',
                 'hour=2026102113', 'hour=2026102203', 'hour=2026102204'):
        put(src / 'live' / name / 'a', b'x')
    make_old(src)
    put(src / 'live' / 'hour=2026102111' / 'b', b'just written')
    clock(monkeypatch, mod, now)
    answers = {'2026102200': 1, '2026102201': 5, '2026102112': 5, '2026102113': 1,
               '2026-10-17': 4, '2026-10-20': 5, '2026-10-21': 5}
    calls = spies(monkeypatch, lambda s, d, day, n, h, *more: answers[h or day])
    second, marks = tmp_path / 'new' / 'wd', tmp_path / 'built'
    lines = said(mod, '--src', str(src), '--dst', str(dst), '--second', str(second), '--marks', str(marks))

    due = ['20261017', '20261020'] + (['20261021'] if now == '2026102203' else [])
    assert lines == [
        'PURGE FIRST rc 3', 'SEALED COPY 2026102200', 'SEALED COPY 2026102201',
        'LIVE WAIT 2026102111 (a file changed in the last 10 min)', 'LIVE COPY 2026102112', 'LIVE COPY 2026102113',
        *('SEALED DAY COPY %s rc %d' % (d, 4 if d == '20261017' else 5) for d in due),
        'CYCLE END bad copies %d purge rc 3' % (4 + len(due) - 1)]  # 2 sealed, 2 live, and the day copies that gave 5
    s, t = str(src), str(dst)
    hours = ('hours', ['--src', s, '--dst', t, '--keep-hours', '12', '--apply', '--now-hour', now])
    assert calls == [
        hours,
        ('copy', s, t, '2026-10-22', now, '2026102200', True), ('copy', s, t, '2026-10-22', now, '2026102201', True),
        ('copy', s, t, '2026-10-21', now, '2026102112', False), ('copy', s, t, '2026-10-21', now, '2026102113', False),
        *(('copy', s, t, '%s-%s-%s' % (d[:4], d[4:6], d[6:]), now, None, False, True) for d in due),
        ('days', ['--src', s, '--dst', t, '--second', str(second), '--marks', str(marks), '--keep-days', '1', '--apply',
                  '--compare-days', '', '--now-hour', now]),
        hours]
    assert list(second.iterdir()) == []


@pytest.mark.parametrize('more, days', [
    (['--second', 'ONE_COPY_OWNER_OK', '--marks', 'built'], True),
    (['--second', 'ONE_COPY_OWNER_OK'], False), (['--marks', 'built'], False)])
def test_extra_one_copy_word_and_the_sealed_purge_needs_both(tmp_path, monkeypatch, mod, more, days):
    """No sealed folder on the Mac; a receipt and a tar in the archive that a second copy would take."""
    src, dst = plant_names(tmp_path, [], ['feed_v2_sealed_hour=2026102010.tar', 'feed_v2_sealed_hour=2026102010.tar' + REC])
    clock(monkeypatch, mod, '2026102203')
    calls = spies(monkeypatch, lambda *a: 0)
    monkeypatch.chdir(tmp_path)
    lines = said(mod, '--src', str(src), '--dst', str(dst), '--keep-hours', '07', *more)
    assert lines == ['PURGE FIRST rc 3', 'CYCLE END bad copies 0 purge rc 3']
    assert [c[0] for c in calls] == (['hours', 'days', 'hours'] if days else ['hours', 'hours'])
    for c in (calls[0], calls[-1]):
        assert c[1] == ['--src', str(src), '--dst', str(dst), '--keep-hours', '7', '--apply', '--now-hour', '2026102203']
    assert sorted(os.listdir(tmp_path)) == ['feed_v2', 'sea']


def test_extra_second_copy_good_bad_and_without_receipt(tmp_path, mod):
    src, dst, second = tmp_path / 'feed_v2', tmp_path / 'sea', tmp_path / 'wd'
    (src / 'live').mkdir(parents=True)
    hours = ['20261020%02d' % h for h in (8, 9, 10, 11, 12)]
    for h in hours:
        seal(src, h)
    make_old(src)
    run(mod, src, dst, '--no-purge')
    tars = ['feed_v2_sealed_hour=%s.tar' % h for h in hours]
    (dst / (tars[0] + REC)).unlink()
    for n in tars[1:3]:  # these two no longer have the sha256 that their receipt names
        with (dst / n).open('ab') as f:
            f.write(b'x')
    put(second / tars[4], b'already there')
    lines = said(mod, '--src', str(src), '--dst', str(dst), '--no-purge', '--second', str(second))
    assert lines == ['BAD SECOND COPY ' + tars[1], 'BAD SECOND COPY ' + tars[2], 'SECOND COPY ' + tars[3],
                     'CYCLE END bad copies 2 purge rc 0']
    aside = '.tmp_%d' % os.getpid()
    assert sorted(os.listdir(second)) == sorted([tars[1] + aside, tars[2] + aside, tars[3], tars[3] + REC, tars[4]])
    for n in (tars[3], tars[3] + REC):
        assert (second / n).read_bytes() == (dst / n).read_bytes()
    assert (second / tars[4]).read_bytes() == b'already there'


def test_extra_quiet_is_ten_minutes(tmp_path: Path, monkeypatch, mod):
    for name, t in (('a', 1000), ('b', 2000)):
        put(tmp_path / name, b'x')
        os.utime(tmp_path / name, (t, t))
    for now, want in ((2599, False), (2600, True), (2601, True)):
        monkeypatch.setitem(vars(mod), 'time', types.SimpleNamespace(time=lambda now=now: now))
        assert mod.quiet(str(tmp_path)) is want
    (tmp_path / 'empty').mkdir()
    monkeypatch.setitem(vars(mod), 'time', types.SimpleNamespace(time=lambda: 600))
    assert mod.quiet(str(tmp_path / 'empty')) is True
