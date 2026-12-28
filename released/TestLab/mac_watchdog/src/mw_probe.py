"""L2 of mac_watchdog: the one TCP connect to host:ssh_port (ARCHITECTURE F1, D1). Reads only; judges nothing."""
from __future__ import annotations

import socket
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Connect:
    """The connect result: ok, the time it took in ms, and why it failed (empty when ok)."""

    ok: bool
    ms: int
    reason: str


def connect(host: str, port: int, timeout_s: float) -> Connect:
    """One TCP connect to (host, port) within timeout_s; the socket is closed at once. Never raises for a refusal."""
    t0 = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            ms = round((time.monotonic() - t0) * 1000)
    except OSError as e:
        return Connect(ok=False, ms=0, reason=str(e) or type(e).__name__)
    return Connect(ok=True, ms=max(ms, 0), reason='')
