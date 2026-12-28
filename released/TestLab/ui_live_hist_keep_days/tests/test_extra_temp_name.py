"""Extra test of ui_live_hist_keep_days (T3, TESTER8, 2026-12-12): the exact name of the file hist.json is written to before it is put
in place. The lab disk finds a name in any case, so the names given to os.replace are kept and compared."""
import os

import test_ui_live_hist_keep_days as T


def test_x_hist_json_is_written_beside_itself_and_then_put_in_place(tmp_path, monkeypatch):
    moves = []
    real = os.replace

    def replace(src, dst, **k):
        moves.append((str(src), str(dst), sorted(os.listdir(os.path.dirname(src)))))
        real(src, dst, **k)

    monkeypatch.setattr(os, "replace", replace)
    w = T.World(tmp_path)
    assert w.run() == 0
    assert moves == [(str(w.dir / "hist.json.tmp"), str(w.dir / "hist.json"), ["hist.json.tmp", "hist_moves.log"])]
    assert sorted(os.listdir(w.dir)) == ["hist.json", "hist_moves.log"]
