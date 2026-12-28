"""lk_l4_dayclock.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L4): THE DAY CLOCK of a live process that
never stops at 00:00Z (live_layer's pattern, code/livelayer_v1_shadow_v18.py: the day in RAM, the older day freed, the day sealed by a
child, the loop never waits; UNDERSTAND_LIVE_LAYER_V1 s2). Imports lk_l0_time only.
  DayClock(D, seal_after_s=120): D = the day the process holds now (its start day, or the day kept in its checkpoint: the clock is plain
      data and rides in the checkpoint, so a WARM start keeps a roll or a seal that was due)
    .due(u_us) -> one event per call (call it before every step of u until None, or use events):
        'roll' once when u is in a later day than D: D moves to u's day; the day held until then joins the days to seal (pending)
        'gap'  once after a roll that skipped whole days (a process suspended over more than one midnight): .gap_days names the days never
               held (no data in RAM: the tool records them as gaps, it never seals them) (REVIEW_R1 A1, D21)
        'seal' once per pending day, OLDEST FIRST, when settled(day, u): .prev is that day
        None   nothing due
      (live_inputs ll_dayroll_v2.DayClock.due within one midnight, verbatim behaviour; over more midnights the copies sealed the day before
      u's day, never held; the kit seals the held day: a FIXED difference, D21)
    .events(u_us) -> every event due at u, in order (the live layer seals in the same step as the roll after a jump: shadow_v18._step)
    .prev -> the day of the LAST 'seal' event (before any seal: the day before D): read it only right after a 'seal' event (REVIEW_R2
        Q1); between a roll and its seal it is still the older sealed day. .pending -> the held days waiting for their seal, oldest first
  settled(D, u_us, seal_after_s=120) -> True once day D is settled: u >= (D+1) 00:00 + seal_after_s (fdaoi fd_live_source G5 'yesterday is
      settled 120 s after 00:00'; the live layer's seal_at_s). The ONE computation of the seal time: due() calls it (A7)
  live_days(sealed_h, Dp, D) -> the days a start holds whole: D always, Dp only when all 24 of its hours are sealed (fdaoi
      ll_dayroll_v1.live_days = live_inputs ll_dayroll_v2.live_days, verbatim)
A start never seals a day it did not see: a new clock has nothing pending (the live layer: e.start < today's 00:00)."""
from lk_l0_time import d0_of, day_of, shift, US


class DayClock:
    def __init__(self, D, seal_after_s=120):
        self.D = str(D); self.seal_after_s = int(seal_after_s); self.pending = []; self.gap_days = []; self.gap_due = False; self.last_sealed = None

    @property
    def prev(self):
        return self.last_sealed if self.last_sealed is not None else shift(self.D, -1)

    def due(self, u_us):
        d = day_of(u_us)
        if d > self.D:
            self.pending.append(self.D)
            gap = []; x = shift(self.D, 1)
            while x < d:
                gap.append(x); x = shift(x, 1)
            self.gap_days = gap; self.gap_due = bool(gap); self.D = d
            return 'roll'
        if self.gap_due:
            self.gap_due = False
            return 'gap'
        if self.pending and settled(self.pending[0], u_us, self.seal_after_s):
            self.last_sealed = self.pending.pop(0)
            return 'seal'
        return None

    def events(self, u_us):
        out = []
        while True:
            e = self.due(u_us)
            if e is None:
                return out
            out.append(e)


def settled(D, u_us, seal_after_s=120):
    return u_us >= d0_of(shift(D, 1)) + int(seal_after_s) * US


def live_days(sealed_h, Dp, D):
    return {D} | ({Dp} if all('%s%02d' % (Dp, h) in sealed_h for h in range(24)) else set())
