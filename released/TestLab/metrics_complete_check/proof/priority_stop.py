"""Ruling 9 point 1: a priority call that does not return 0 ends the run and its value is named (thread path).

Run with testlab/.venv/bin/python -B. The process path is not shown here: a process pool cannot start in the sandbox.
"""
from __future__ import annotations

import sys
from concurrent.futures.thread import BrokenThreadPool
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import metrics_complete_check as mcc  # noqa: E402

CALLS: list[tuple[int, int]] = []


def refused(cls: int, offset: int) -> int:
    """A stand-in for the system call that answers 22 (not taken)."""
    CALLS.append((cls, offset))
    return 22


if __name__ == "__main__":
    print("real call, taken:", mcc.batch_priority() is None)
    vars(mcc)["ctypes"] = SimpleNamespace(CDLL=lambda _: SimpleNamespace(pthread_set_qos_class_self_np=refused))
    try:
        mcc.threaded([([], [])], 1)
    except BrokenThreadPool as e:
        print("run ended:", e, "| call made with", CALLS)
    else:
        raise SystemExit("the run went on after a refused priority call")
