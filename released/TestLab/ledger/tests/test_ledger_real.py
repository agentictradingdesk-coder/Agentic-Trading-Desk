"""ledger: real words of the lab kept as lines. The real file is only read; the ledger is in pytest's own folder."""

from pathlib import Path

from test_ledger import World, add, new_world, rows, run

LESSONS = Path("${HOME_DIR}/dev/AI_Trading_Team/lessons/LESSONS.tsv")


def test_real_lessons_kept_as_lines_word_for_word(tmp_path: Path) -> None:
    w: World = new_world(tmp_path)
    with LESSONS.open(errors="replace") as f:
        lines = [x for x in f.read().split("\n")[1:] if len(x) >= 20][:10]
    assert len(lines) == 10
    for n, x in enumerate(lines, 1):
        assert add(w, "idea", f"{n}: {x}") == f"N{n}"
    assert [x[0] for x in rows(w.db, "select name from idea order by rowid")] == [f"{n}: {x}" for n, x in enumerate(lines, 1)]
    assert len(run(w.folder).lines) == 20
    assert run(w.folder, "check").code == 0
