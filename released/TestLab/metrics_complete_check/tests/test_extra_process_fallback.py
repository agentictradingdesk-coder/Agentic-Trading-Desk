"""T3 extra: all_counts falls back to threads when worker processes cannot start (a sandbox without semaphores)."""
from __future__ import annotations

from pathlib import Path

import pytest

import metrics_complete_check as mcc


def test_extra_all_counts_threads_when_processes_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A big run whose ProcessPoolExecutor raises OSError still counts every layer, through threads."""
    calls: list[int] = []

    def refuse(*a: object, **k: object) -> object:
        raise OSError("no semaphores")

    real_threaded = mcc.threaded

    def spy(jobs: list[mcc.Job], workers: int) -> list[dict]:
        calls.append(workers)
        return real_threaded(jobs, workers)

    monkeypatch.setattr(mcc, "PROCESS_FROM_FILES", 0)
    monkeypatch.setattr(mcc, "ProcessPoolExecutor", refuse)
    monkeypatch.setattr(mcc, "threaded", spy)
    coin_dir = tmp_path / "coin=BTC"
    coin_dir.mkdir()
    out = mcc.all_counts(coin_dir, ["layer_a", "layer_b"], [(20000, 0), (20001, 0)], 2)
    assert out == {"layer_a": {}, "layer_b": {}}
    assert calls == [2]


def test_extra_all_counts_threads_when_processes_not_implemented(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """NotImplementedError from ProcessPoolExecutor takes the same thread path."""
    calls: list[int] = []

    def refuse(*a: object, **k: object) -> object:
        raise NotImplementedError

    real_threaded = mcc.threaded

    def spy(jobs: list[mcc.Job], workers: int) -> list[dict]:
        calls.append(workers)
        return real_threaded(jobs, workers)

    monkeypatch.setattr(mcc, "PROCESS_FROM_FILES", 0)
    monkeypatch.setattr(mcc, "ProcessPoolExecutor", refuse)
    monkeypatch.setattr(mcc, "threaded", spy)
    coin_dir = tmp_path / "coin=ETH"
    coin_dir.mkdir()
    out = mcc.all_counts(coin_dir, ["layer_a"], [(20000, 0)], 3)
    assert out == {"layer_a": {}}
    assert calls == [3]
