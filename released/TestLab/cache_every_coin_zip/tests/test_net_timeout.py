"""16 Dec 2026 (Baker): every Binance request has a socket timeout and a few tries (a read with none hung 6 h, pid 60913).
T1 a server that accepts and never answers ends in a timeout, not a hang; T2 a timeout then an answer is retried and
returns the answer; T3 an HTTP answer (404, not published) is never retried; T4 the real fetch sees a coin that times out
as that coin's error, and the other coins go on."""
import io
import os
import socket
import sys
import threading
import time
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))
import cache_every_coin_zip as tool  # noqa: E402


def silent_server():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(5)
    held = []
    def loop():
        while True:
            try:
                c, _ = s.accept(); held.append(c)
            except OSError:
                return
    threading.Thread(target=loop, daemon=True).start()
    return s, 'http://127.0.0.1:%d/x.zip' % s.getsockname()[1]


def test_t1_silent_server_times_out():
    s, url = silent_server()
    op = tool.Opener(timeout=0.5, tries=2)
    t0 = time.time()
    try:
        op(url)
        raise AssertionError('no timeout')
    except OSError:
        pass
    finally:
        s.close()
    assert time.time() - t0 < 5


def test_t2_retry_then_answer(monkeypatch):
    calls = []
    def urlopen(url, timeout=None):
        calls.append(timeout)
        if len(calls) == 1:
            raise TimeoutError('timed out')
        return io.BytesIO(b'ok')
    monkeypatch.setattr(tool.urllib.request, 'urlopen', urlopen)
    assert tool.Opener(timeout=7, tries=3)('u').read() == b'ok'
    assert calls == [7, 7]


def test_t3_http_answer_not_retried(monkeypatch):
    calls = []
    def urlopen(url, timeout=None):
        calls.append(url)
        raise urllib.error.HTTPError(url, 404, 'nf', {}, None)
    monkeypatch.setattr(tool.urllib.request, 'urlopen', urlopen)
    try:
        tool.Opener(tries=3)('u.CHECKSUM')
        raise AssertionError('no raise')
    except urllib.error.HTTPError as e:
        assert e.code == 404
    assert len(calls) == 1


def test_t4_one_coin_times_out_rest_go_on(monkeypatch, tmp_path):
    def fetch(sym, day, cache, opener):
        if sym == 'BADUSDT':
            raise TimeoutError('timed out')
        p = os.path.join(cache, tool.zip_name(sym, day.replace('-', '')))
        open(p, 'wb').write(b'z')
        return p
    rows = tool.fetch_every(fetch, ['BADUSDT', 'BTCUSDT'], '20261214', str(tmp_path), set())
    st = {r[0]: r[1] for r in rows}
    assert st == {'BADUSDT': 'error', 'BTCUSDT': 'fetched'}
