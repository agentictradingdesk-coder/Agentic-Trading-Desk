"""T3 extra tests of cache_every_coin_zip (tester2, 9 Dec 2026): the refusal lines no T2 test reached
(src lines 44-45, 59, 62-63, 80, 106, 118-119, 121, 130, 214), each called in-process with its exact message."""
import json
import os

import pytest

import cache_every_coin_zip as tool


def write_text(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def test_extra_settings_file_missing_refused(tmp_path):
    p = str(tmp_path / 'none.env')
    with pytest.raises(tool.Refused, match='^settings file not readable: '):
        tool.read_settings(p)


def test_extra_settings_lack_keys_named(tmp_path):
    p = str(tmp_path / 's.env')
    write_text(p, '# OUT=x\nFEED_ROOT=/a\nCACHE_TRADES=\n')
    with pytest.raises(tool.Refused) as e:
        tool.read_settings(p)
    assert str(e.value) == 'settings %s lack CACHE_TRADES, OUT' % p


def test_extra_settings_read_exact(tmp_path):
    p = str(tmp_path / 's.env')
    write_text(p, 'FEED_ROOT = /a=b\nCACHE_TRADES=/c\nOUT=/d\nOTHER=1\n')
    assert tool.read_settings(p) == {'FEED_ROOT': '/a=b', 'CACHE_TRADES': '/c', 'OUT': '/d'}


@pytest.mark.parametrize('day', ['2026120', '202612081', '2026120a', ''])
def test_extra_day_not_yyyymmdd_refused(day):
    with pytest.raises(tool.Refused) as e:
        tool.check_day(day)
    assert str(e.value) == 'day must be YYYYMMDD, got %r' % day


@pytest.mark.parametrize('day', ['20261332', '20260230', '20261200'])
def test_extra_day_not_real_refused(day):
    with pytest.raises(tool.Refused, match='^day %s is not a real day: ' % day):
        tool.check_day(day)


def test_extra_day_real_passes():
    assert tool.check_day('20261208') is None


def test_extra_day_without_trade_folder_has_no_coins(tmp_path):
    assert tool.day_coins(str(tmp_path)) == []


def test_extra_trade_folder_without_hours_has_no_coins(tmp_path):
    os.makedirs(tmp_path / 'trade')
    write_text(str(tmp_path / 'trade' / 'hour=1.parquet'), 'x')
    write_text(str(tmp_path / 'trade' / 'hour=01.parquet.tmp'), 'x')
    assert tool.day_coins(str(tmp_path)) == []


def test_extra_load_path_missing_file_refused(tmp_path):
    p = str(tmp_path / 'none.py')
    with pytest.raises(tool.Refused) as e:
        tool.load_path('x', p)
    assert str(e.value) == 'the released fetch file %s cannot be loaded' % p


def test_extra_load_path_loads(tmp_path):
    p = str(tmp_path / 'm.py')
    write_text(p, 'VALUE = 7\n')
    assert tool.load_path('m_extra', p).VALUE == 7


def base_with(monkeypatch, tmp_path, text):
    if text is not None:
        write_text(str(tmp_path / 'settings.json'), text)
    monkeypatch.setattr(tool, '__file__', str(tmp_path / 'cache_every_coin_zip.py'))
    return tool.base_path


def test_extra_base_settings_missing_refused(monkeypatch, tmp_path):
    f = base_with(monkeypatch, tmp_path, None)
    with pytest.raises(tool.Refused, match='^src settings.json with key refill_base not readable: '):
        f()


@pytest.mark.parametrize('text', ['{not json', '[1, 2]'])
def test_extra_base_settings_bad_refused(monkeypatch, tmp_path, text):
    f = base_with(monkeypatch, tmp_path, text)
    with pytest.raises(tool.Refused, match='^src settings.json with key refill_base not readable: '):
        f()


@pytest.mark.parametrize('val', ['/no/such/fr_l0_base.py', 5, None])
def test_extra_base_names_no_file_refused(monkeypatch, tmp_path, val):
    f = base_with(monkeypatch, tmp_path, json.dumps({'refill_base': val}))
    with pytest.raises(tool.Refused) as e:
        f()
    assert str(e.value) == 'src settings.json key refill_base missing or names no file: %r' % (val,)


def test_extra_base_names_file(monkeypatch, tmp_path):
    target = str(tmp_path / 'base.py')
    write_text(target, '')
    f = base_with(monkeypatch, tmp_path, json.dumps({'refill_base': target}))
    assert f() == target


def fake_base(monkeypatch, tmp_path, pin, lib_exists, sha):
    lib = str(tmp_path / 'lib.py')
    if lib_exists:
        write_text(lib, 'def fetch():\n    return "lib"\n')
    base = str(tmp_path / 'fr_base.py')
    write_text(base, 'REFILL_LIB = %r\nREFILL_PIN = %r\n\ndef sha16(p):\n    return %r\n' % (lib, pin, sha))
    monkeypatch.setattr(tool, 'base_path', lambda: base)
    return lib


@pytest.mark.parametrize('pin, lib_exists, sha', [
    ('0000000000000000', True, tool.PIN),
    (tool.PIN, False, tool.PIN),
    (tool.PIN, True, '0000000000000000'),
])
def test_extra_fetch_without_pin_refused(monkeypatch, tmp_path, pin, lib_exists, sha):
    lib = fake_base(monkeypatch, tmp_path, pin, lib_exists, sha)
    with pytest.raises(tool.Refused) as e:
        tool.load_fetch()
    assert str(e.value) == 'the released fetch %s does not hold pin %s' % (lib, tool.PIN)


def test_extra_fetch_with_pin_loads(monkeypatch, tmp_path):
    fake_base(monkeypatch, tmp_path, tool.PIN, True, tool.PIN)
    assert tool.load_fetch()() == 'lib'


@pytest.mark.parametrize('bad', ['CACHE_TRADES', 'OUT'])
def test_extra_cache_or_out_not_folder_refused(tmp_path, capsys, bad):
    dirs = {}
    for k in ('FEED_ROOT', 'CACHE_TRADES', 'OUT'):
        d = tmp_path / k
        os.makedirs(d)
        dirs[k] = str(d)
    dirs[bad] = str(tmp_path / 'missing')
    s = str(tmp_path / 's.env')
    write_text(s, ''.join('%s=%s\n' % kv for kv in dirs.items()))
    assert tool.main(['check', '20261208', '--settings', s]) == tool.EXIT_REFUSED
    out = capsys.readouterr().out
    assert out == 'REFUSED %s %s is not a folder\n' % (bad, dirs[bad])
    assert os.listdir(tmp_path / 'OUT' if bad != 'OUT' else tmp_path / 'CACHE_TRADES') == []
