"""news_watch T3 extra tests (tester, 8 Dec 2026): ruling news_watch_4 (testlab/rulings/news_watch_4.md, TESTLAB 21:32Z).

The ruling's tester tests landed after T2 ticked (maestro 20261208T213440Z_maestro_7eac72: write them at T3).
(a) decision 1: a GKG line with a byte that is not UTF-8 (0xF1 in PAGE_TITLE, as GDELT 20260327050000 line 673) is kept,
    the bad byte becomes U+FFFD, every other row equals the same file without the bad byte, valid UTF-8 unchanged.
(b) decision 2: a batch whose zip is not a zip -> exit 3, the message names its URL, no day file and no .part file left.
Every test calls main(argv) of the imported module through the T2 helper, never runpy. The network is never reached.
"""
import io
import urllib.error
import urllib.request
import zipfile

import pyarrow.parquet as pq

from test_extra_lines import Resp, no_output
from test_news_watch import M, history, make_case

STAMP = "20260114050000"
URL = f"http://data.gdeltproject.org/gdeltv2/{STAMP}.gkg.csv.zip"   # GKG_URL for the planted batch (answers.toml input 3)


def line_bytes(rid, url, title):
    f = [b""] * 27
    f[0], f[1], f[3], f[4], f[7], f[15] = rid.encode(), b"20260114044500", b"x.com", url, b"ECON", b"-1.0,1,2"
    f[26] = b"<PAGE_TITLE>" + title + b"</PAGE_TITLE>"
    return b"\t".join(f)


def zip_of(lines):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.gkg.csv", b"\n".join(lines) + b"\n")
    return b.getvalue()


def planted(bad):
    """three crypto lines; g2's title holds 0xF1 when bad, else the same title without that byte"""
    mid = b"\xf1" if bad else b""
    return [line_bytes("g1", b"https://x.com/1", "Bitcoin café résumé".encode()),
            line_bytes("g2", b"https://x.com/2", b"crypto fraud suspect nabbed in las-pi" + mid + b"as"),
            line_bytes("g3", b"https://x.com/3", "Ethereum 中文 news".encode())]


def serve(monkeypatch, raw):
    def fake(url, timeout=None):
        if STAMP in url:
            return Resp(raw)
        raise urllib.error.HTTPError(url, 404, "nf", None, None)
    monkeypatch.setattr(urllib.request, "urlopen", fake)


def fetch(tmp, monkeypatch, raw, name):
    serve(monkeypatch, raw)
    tmp.mkdir(parents=True, exist_ok=True)
    g, _ = make_case(tmp, [])
    a = tmp / name
    a.mkdir()
    code, err = history(tmp, "BTC", M, g, str(a))
    return code, err, a


def test_extra_gkg_bad_byte_kept_as_replacement(tmp_path, monkeypatch):
    """ruling 4 decision 1: 0xF1 in a kept line's PAGE_TITLE -> the day file is written, that title holds U+FFFD where the
    byte was, every other row and column equals the same file without the bad byte (valid UTF-8 byte for byte)"""
    code, err, a = fetch(tmp_path / "bad", monkeypatch, zip_of(planted(True)), "arch")
    assert code == 0, err
    code2, err2, a2 = fetch(tmp_path / "clean", monkeypatch, zip_of(planted(False)), "arch")
    assert code2 == 0, err2
    bad = pq.ParquetFile(a / "day=20260114.parquet").read().to_pylist()
    clean = pq.ParquetFile(a2 / "day=20260114.parquet").read().to_pylist()
    assert len(bad) == 3 and len(clean) == 3, "the bad line is kept, not skipped"
    by_bad = {r["item_id"]: r for r in bad}
    by_clean = {r["item_id"]: r for r in clean}
    assert sorted(by_bad) == ["g1", "g2", "g3"]
    assert by_bad["g2"]["title"] == "crypto fraud suspect nabbed in las-pi�as"
    assert by_bad["g1"]["title"] == "Bitcoin café résumé", "valid UTF-8 unchanged, never read as Latin-1"
    assert by_bad["g3"]["title"] == "Ethereum 中文 news"
    for k, r in by_bad.items():
        want = dict(by_clean[k])
        if k == "g2":
            want["title"] = by_bad["g2"]["title"]
        assert r == want, k
    assert not list(a.glob("*.part"))


def test_extra_gkg_not_a_zip_exit_3(tmp_path, monkeypatch):
    """ruling 4 decision 2: a batch whose zip is not a zip -> exit 3, the message names its URL, never a traceback,
    no day file and no .part file left, nothing written"""
    code, err, a = fetch(tmp_path, monkeypatch, b"this is not a zip file", "arch")
    assert code == 3, err
    assert URL in err
    assert "Traceback" not in err
    assert not list(a.glob("*.parquet")) and not list(a.glob("*.part"))
    assert not any(a.iterdir())
    assert no_output(tmp_path / "out")
