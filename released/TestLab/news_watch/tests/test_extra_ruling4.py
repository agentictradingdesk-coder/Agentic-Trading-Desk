"""news_watch T3 extra tests (tester, 8 Dec 2026): ruling 4 (testlab/rulings/news_watch_4.md, TESTLAB 21:32Z).

Decision 1: a GKG line with a byte that is not UTF-8 is kept, each bad byte replaced by U+FFFD; valid UTF-8 unchanged.
Decision 2: a GKG file that cannot be opened or parsed (a bad zip) -> Unreadable, exit 3, its URL in the message, nothing
written. The network is never reached: urllib.request.urlopen is replaced by a stand-in serving planted zips.
Every test calls main(argv) of the imported module through the T2 helper history(), never runpy.
"""
import io
import urllib.error
import urllib.request
import zipfile

import pyarrow.parquet as pq

from test_news_watch import M, history, make_case

STAMP = "20260114050000"                                    # 2026-01-14 05:00 UTC, one batch of the day M is in
URL = f"http://data.gdeltproject.org/gdeltv2/{STAMP}.gkg.csv.zip"   # GDELT GKG 2.0 batch file name


class Resp:
    def __init__(self, raw):
        self.raw = raw

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.raw


def line(rid, title, url):
    """one GKG 2.1 line as bytes: f0 id, f1 date, f3 domain, f4 url, f7 themes, f15 tone, f26 extras with PAGE_TITLE"""
    f = [b""] * 27
    f[0], f[1], f[3], f[4], f[7], f[15] = rid, b"20260114044500", b"x.com", url, b"ECON", b"-1.0,1,2"
    f[26] = b"<PAGE_TITLE>" + title + b"</PAGE_TITLE>"
    return b"\t".join(f)


def zip_of(lines):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.gkg.csv", b"\n".join(lines) + b"\n")
    return b.getvalue()


def serve(monkeypatch, raw):
    def fake(url, timeout=None):
        if STAMP in url:
            return Resp(raw)
        raise urllib.error.HTTPError(url, 404, "nf", None, None)
    monkeypatch.setattr(urllib.request, "urlopen", fake)


def fetch(tmp, monkeypatch, raw):
    serve(monkeypatch, raw)
    tmp.mkdir()
    g, _ = make_case(tmp, [])
    a = tmp / "arch_empty"
    a.mkdir()
    code, err = history(tmp, "BTC", M, g, str(a))
    return code, err, a


OTHER = [line(b"g2", "Ethereum gains été".encode("utf-8"), b"https://x.com/2"),
         line(b"g3", b"Bitcoin ETF flows", b"https://x.com/3")]


def test_extra_ruling4_bad_byte_kept_as_replacement(tmp_path, monkeypatch):
    """ruling 4 decision 1 and (a): the crypto line with 0xF1 in its PAGE_TITLE is kept with U+FFFD where the byte was;
    every other row equals the same file without the bad byte (valid multi-byte UTF-8 unchanged)"""
    bad = [line(b"g1", b"bitcoin suspect nabbed in las pi\xf1as", b"https://x.com/1")] + OTHER
    good = [line(b"g1", b"bitcoin suspect nabbed in las pias", b"https://x.com/1")] + OTHER
    code, err, a = fetch(tmp_path / "bad", monkeypatch, zip_of(bad))
    assert code == 0, err
    code2, err2, a2 = fetch(tmp_path / "good", monkeypatch, zip_of(good))
    assert code2 == 0, err2
    tb = pq.ParquetFile(a / "day=20260114.parquet").read().to_pylist()
    tg = pq.ParquetFile(a2 / "day=20260114.parquet").read().to_pylist()
    assert len(tb) == 3 and len(tg) == 3
    rb = {r["item_id"]: r for r in tb}
    rg = {r["item_id"]: r for r in tg}
    assert rb["g1"]["title"] == "bitcoin suspect nabbed in las pi�as"
    assert {k: v for k, v in rb["g1"].items() if k != "title"} == {k: v for k, v in rg["g1"].items() if k != "title"}
    assert rb["g2"] == rg["g2"] and rb["g3"] == rg["g3"]
    assert rb["g2"]["title"] == "Ethereum gains été"
    assert not list(a.glob("*.part"))


def test_extra_ruling4_bad_zip_exit3(tmp_path, monkeypatch):
    """ruling 4 decision 2 and (b): a batch whose zip is not a zip -> exit 3, the message names its URL, no day file and
    no .part file left, no output"""
    code, err, a = fetch(tmp_path / "z", monkeypatch, b"this is not a zip file")
    assert code == 3
    assert URL in err
    assert not any(a.iterdir())
    out = tmp_path / "z" / "out"
    assert not out.exists() or not any(out.iterdir())
