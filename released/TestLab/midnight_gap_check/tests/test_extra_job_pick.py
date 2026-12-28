"""T3 extra test: with no feedday OK line, the newest job folder (longest number, then highest) is picked."""
from pathlib import Path

import midnight_gap_check as m

DAY = "20261126"


def test_find_feedday_job_picks_longer_number_over_higher_text(tmp_path: Path) -> None:
    """Jobs 999 and 1000 both hold the gap file: 1000 is the newer job, though "999" sorts last as text."""
    notes = tmp_path / "notes"
    feed = tmp_path / "feed"
    for job in ("999", "1000", "998"):
        book0 = feed / job / "book0"
        book0.mkdir(parents=True)
        (book0 / f"feedbook_{DAY}_gaps.tsv").write_text("symbol\tkind\n")
    (feed / "99999").mkdir()  # longest name, but no gap file: never picked
    assert m.find_feedday_job(notes, feed, DAY) == feed / "1000"
