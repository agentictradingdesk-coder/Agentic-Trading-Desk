"""T3 extra tests for echo_share (tester4, 8 Dec 2026): the planted faults that survived the first T3 check.

Each test names the survivor it catches. The tool runs in-process (as in test_echo_share.py), so the output on
stdout and stderr is read with pytest's capsys.
"""

import json
import subprocess
import time
from pathlib import Path

import numpy as np

from test_echo_share import base_args, make_cut, run

CUTOFF = 1780272000  # 1 Jun 2026 00:00Z
D0 = 1760572800  # 16 Oct 2025 00:00Z


def one_cut(tmp_path, coin="SOL", seed=5):
    """One made-up day: 1440 minute ends after D0, move 1.0 on about 5% of the minutes, else 0.0."""
    rng = np.random.default_rng(seed)
    times = D0 + 60 * np.arange(1, 1441, dtype=np.int64)
    move = np.where(rng.random(1440) < 0.05, 1.0, 0.0)
    return make_cut(tmp_path / f"CUT_{coin}.parquet", coin, times, move)


def test_xsurv_utc_text_known(tmp_path):
    """utc_text__mutmut_4 and _5: the refusal names the late minute in UTC text, from the minute itself."""
    import echo_share
    assert echo_share.utc_text(0) == "1970-01-01T00:00:00Z"
    assert echo_share.utc_text(CUTOFF) == "2026-06-01T00:00:00Z"


def test_xsurv_success_prints_one_json_line(tmp_path, capsys):
    """main__mutmut_112 and fit__mutmut_37: a run that passes prints only one JSON line, whose receipt is the
    receipt file written (tick's solver prints nothing on stdout)."""
    cut = one_cut(tmp_path)
    out = tmp_path / "out"
    rc = run(base_args([cut], ["up=move_1m_pct>0.5"], out))
    assert rc == 0
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert len(lines) == 1, lines
    paths = json.loads(lines[0])
    assert isinstance(paths["receipt"], str)
    assert Path(paths["receipt"]).is_file()
    assert Path(paths["receipt"]).parent.resolve() == out.resolve()


def test_xsurv_taken_output_message(tmp_path, capsys):
    """main__mutmut_30: an output already there is refused with a message naming it."""
    cut = one_cut(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    (out / "streams.parquet").write_bytes(b"x")
    rc = run(base_args([cut], ["up=move_1m_pct>0.5"], out))
    assert rc != 0
    err = capsys.readouterr().err
    assert "already there" in err
    assert "streams.parquet" in err


def test_xsurv_duplicate_names_message(tmp_path, capsys):
    """run_check__mutmut_22 and _30: two rules with one name are a bad rule (exit 2, module docstring), and the
    message names only the shared name."""
    cut = one_cut(tmp_path)
    out = tmp_path / "out"
    rc = run(base_args([cut], ["aa=move_1m_pct>0.5", "aa=move_1m_pct<0.5", "bb=move_1m_pct>0.5"], out))
    assert rc == 2
    err = capsys.readouterr().err
    tail = err.split("share a name:", 1)[1]
    assert "aa" in tail
    assert "bb" not in tail


def test_xsurv_empty_stream_message(tmp_path, capsys):
    """run_check__mutmut_50: a stream with no event is refused with its stream name coin:NAME."""
    cut = one_cut(tmp_path)
    out = tmp_path / "out"
    rc = run(base_args([cut], ["up=move_1m_pct>0.5", "never=move_1m_pct>50"], out))
    assert rc != 0
    err = capsys.readouterr().err
    assert "SOL:never" in err


def test_xsurv_receipt_tool_time_limit(tmp_path, monkeypatch):
    """write_receipt__mutmut_61: a receipt tool that hangs is stopped at RECEIPT_LIMIT_S, and the draft removed."""
    import echo_share
    slow = tmp_path / "slow_receipt.py"
    slow.write_text("import time\ntime.sleep(20)\n")
    monkeypatch.setattr(echo_share, "RECEIPT_TOOL", str(slow))
    monkeypatch.setattr(echo_share, "RECEIPT_LIMIT_S", 0.5)
    out = tmp_path / "out"
    out.mkdir()
    cut = one_cut(tmp_path)
    clock = time.monotonic()
    try:
        echo_share.write_receipt(str(out), [str(cut)], int(time.time()), 0.1, (1, 1), True)
        stopped = False
    except subprocess.TimeoutExpired:
        stopped = True
    assert stopped
    assert time.monotonic() - clock < 10
    assert not list(out.glob("draft_*.parquet"))
