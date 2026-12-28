"""ll_warm_v2 (the live_inputs edition after V0_14_15): ll_warm_v1.Warm with two limits instead of one.

slot_max_age_s is the oldest slot a start may LOAD; short_stop_s only NAMES a stop short or unplanned in the downtime row.
With one limit of 7,200 s a real fault of 20 minutes was named short; with one of 120 s it started COLD.
Both come from the settings file. The released ll_warm_v1.py and the kit's lk_l4_slots.py are used as they are.
"""
import os
from collections.abc import Callable
from typing import Any

import ll_warm_v1 as warm1  # pyright: ignore[reportMissingImports]  (the edition's own file, beside this one once installed)


def depth_limit_s(depth_s: int, short_stop_s: int, slot_max_age_s: int) -> int:
    """The oldest depth slot a WARM start may load: its slot is written only every depth_s, so never under that."""
    return max(depth_s + short_stop_s, slot_max_age_s)


class WarmTwoLimits(warm1.Warm):
    """start() is ll_warm_v1's, with the stop named by short_stop_s; every other method is inherited."""

    def __init__(self, state_dir: str, proc: str, version: str, slot_max_age_s: int, short_stop_s: int,
                 slot_s: float = 60, planned_gap_s: int = 7200, max_s: float = 300,
                 log: Callable[[str], Any] = print) -> None:
        super().__init__(state_dir, proc, version, slot_s=slot_s, max_gap_s=slot_max_age_s,
                         planned_gap_s=planned_gap_s, max_s=max_s, log=log)
        self.short_stop_s = int(short_stop_s)

    def start(self, now_ns: int) -> tuple[dict[str, Any] | None, dict[str, Any]]:
        slots = warm1.SL
        note = slots.open_note(self.dir)
        self.planned = slots.planned_gap(note, self.planned_gap_s)
        last = self.slots.last_alive()
        got = self.slots.newest(now_ns, self.max_gap_s, self.planned)
        state: dict[str, Any] | None = None
        info: dict[str, Any] = {"kind": "COLD", "slot": None, "slot_age_s": None,
                                "why": "no slot to load: " + ("; ".join(self.slots.seen) or "none")}
        if got is not None:
            loaded, path = got
            state = loaded
            self.slots.take(loaded)
            age = round((now_ns - loaded["wall_ns"]) / 1e9, 1)
            limit = slots.limit_s(self.max_gap_s, self.planned)
            why = f"slot {os.path.basename(path)} {age} s old (limit {limit} s{', planned' if self.planned else ''})"
            info = {"kind": "WARM", "why": why, "slot": path, "slot_age_s": age}
        self.lineage = (state or {}).get("lineage") or str(now_ns)  # a COLD start begins a lineage
        self.parts = warm1.Parts(os.path.join(self.dir, self.proc + "_parts", f"run={self.lineage}"))
        info |= {"lineage": self.lineage, "seen": list(self.slots.seen), "version": self.version}
        info["downtime"] = slots.downtime_end(self.dir, now_ns, last, note, self.short_stop_s, info["kind"])
        slots.mark_warm_up(self.dir, info, now_ns, self.proc)
        self.say(f"START {self.proc} {info['kind']}: {info['why']} | {info['downtime']}")
        self.info = info
        self.next_ns = now_ns + int(self.slot_s * 1e9)
        return state, info
