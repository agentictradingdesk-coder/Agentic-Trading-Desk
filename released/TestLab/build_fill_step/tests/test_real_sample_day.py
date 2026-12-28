"""T2 real tests on the card's real_sample (tester, 10 Dec 2026): ruling 4 point 3 names the pinned copy
${HOME_DIR}/volat_store/recorder_reference/feed_v2/sealed/day=20261209/trade/hour=00.parquet; the day the tool's real run reads
(live sealed folder, else rebuilt from the archive tars) must be that day, read only, every write to a temp root (ruling 4
point 1f). The helpers are the locked T2 module's own."""
from pathlib import Path

from test_build_fill_step import REAL_DAY, REAL_FU, Lab, call, real_feed_root, sha256, tree_state

REAL_SAMPLE = Path("${HOME_DIR}/volat_store/recorder_reference/feed_v2/sealed/day=20261209/trade/hour=00.parquet")


def test_real_sample_is_the_day_covers_reads(tmp_path):
    """The feed root the real run uses holds the real_sample's hour byte for byte; covers on that day, with the real union
    folder read only and a temp fill root, is NOT COVERED exit 3, and the sealed day folder and FU are unchanged."""
    feed = real_feed_root(tmp_path)
    sealed = feed / "sealed" / f"day={REAL_DAY}"
    assert sha256(sealed / "trade" / "hour=00.parquet") == sha256(REAL_SAMPLE)
    before = tree_state(sealed)
    fu_before = sorted(p.name for p in REAL_FU.glob(f"UNION_{REAL_DAY}_*"))
    lab = Lab(tmp_path / "lab")
    rc, out, _ = call(["covers", REAL_DAY, "--fu", str(REAL_FU), "--out-root", str(lab.R)])
    assert rc == 3 and len(out) == 1 and out[0].startswith(f"NOT COVERED {REAL_DAY}: ")
    assert tree_state(sealed) == before
    assert sorted(p.name for p in REAL_FU.glob(f"UNION_{REAL_DAY}_*")) == fu_before
