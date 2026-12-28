"""T3 extra tests of metrics_complete_check (tester3, 2026-12-12): the worker priority of ruling 9.

batch_priority runs at the start of every worker, where coverage of a worker process never sees it. Here it runs in the
test's own process with the system library replaced, so the test run's own priority is never changed.
"""
from __future__ import annotations

import threading
from concurrent.futures.thread import BrokenThreadPool
from pathlib import Path
from types import SimpleNamespace

import pytest

import metrics_complete_check as mcc

SYSTEM_LIB = "/usr/lib/libSystem.B.dylib"


class FakeSystem:
    """Stands in for ctypes: keeps each library loaded and each priority call with its thread, returns `answer`."""

    def __init__(self, answer: int) -> None:
        self.answer = answer
        self.libs: list[str] = []
        self.calls: list[tuple[int, int]] = []
        self.threads: list[int] = []

    def CDLL(self, name: str) -> SimpleNamespace:  # noqa: N802 (the name ctypes uses)
        """Load a library by name, as ctypes.CDLL does."""
        self.libs.append(name)
        return SimpleNamespace(pthread_set_qos_class_self_np=self._set)

    def _set(self, qos: int, offset: int) -> int:
        self.calls.append((qos, offset))
        self.threads.append(threading.get_ident())
        return self.answer


class FakePool:
    """Stands in for ProcessPoolExecutor: keeps how it was made and whether it was shut down."""

    made: list[FakePool] = []

    def __init__(self, max_workers: int, initializer: object) -> None:
        self.max_workers = max_workers
        self.initializer = initializer
        self.shut = 0
        FakePool.made.append(self)

    def shutdown(self) -> None:
        """Count a shutdown."""
        self.shut += 1


def test_extra_batch_priority_makes_the_ruled_call(monkeypatch: pytest.MonkeyPatch) -> None:
    """One call, class 0x15 and offset -4, in the calling thread, on the system library (ruling 9 point 1)."""
    fake = FakeSystem(0)
    monkeypatch.setattr(mcc, "ctypes", fake)
    mcc.batch_priority()
    assert fake.libs == [SYSTEM_LIB]
    assert fake.calls == [(0x15, -4)]
    assert fake.threads == [threading.get_ident()]


@pytest.mark.parametrize("answer", [1, 22, -1])
def test_extra_batch_priority_stops_on_any_other_value(monkeypatch: pytest.MonkeyPatch, answer: int) -> None:
    """A return value other than 0 ends the run with that value named (ruling 9 point 1)."""
    monkeypatch.setattr(mcc, "ctypes", FakeSystem(answer))
    with pytest.raises(RuntimeError) as e:
        mcc.batch_priority()
    assert str(e.value) == f"pthread_set_qos_class_self_np returned {answer}, not 0"


def test_extra_every_thread_pool_sets_the_priority(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """One day, one layer, two workers: the lister's thread and the reader's thread each make the call (ruling 9 point 2)."""
    fake = FakeSystem(0)
    monkeypatch.setattr(mcc, "ctypes", fake)
    assert mcc.all_counts(tmp_path, ["LAY"], [(20251015, 1760486400)], 2) == {"LAY": {}}
    assert fake.calls == [(0x15, -4), (0x15, -4)]
    assert threading.get_ident() not in fake.threads


def test_extra_refused_priority_ends_a_threaded_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the call is refused in a worker thread no counts come back: the run ends."""
    monkeypatch.setattr(mcc, "ctypes", FakeSystem(22))
    with pytest.raises(BrokenThreadPool):
        mcc.threaded([([], [(20251015, 1760486400)])], 1)


def test_extra_process_pool_made_once_with_the_priority(monkeypatch: pytest.MonkeyPatch) -> None:
    """The process pool starts on first use, once, with the asked workers and batch_priority; close shuts it down."""
    monkeypatch.setattr(FakePool, "made", [])
    monkeypatch.setattr(mcc, "ProcessPoolExecutor", FakePool)
    pools = mcc.Pools(12)
    pools.close()
    assert FakePool.made == []
    first = pools.procs()
    assert pools.procs() is first
    assert len(FakePool.made) == 1
    made = FakePool.made[0]
    assert made.max_workers == 12
    assert made.initializer is mcc.batch_priority
    pools.close()
    pools.close()
    assert made.shut == 1
    assert pools.procs() is not first
    assert mcc.Pools(0).workers == 1
