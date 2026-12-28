"""fa_l5_recorder.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L5, FEED-A): THE BINANCE FUTURES RECORDER TWIN, moved verbatim
from tree/team/FEED/release_v17_2 (the copies V1.6 runs):
- RecorderV17 (feed_v17_main.py 44d945afaf7e1ef2, the V1_7 twin): the signed Recorder with the RECV hook router (router_v16, swapped in
  on the signed module only while the signed build runs) and the 5 s pulse thread (PULSE_FEED-A.json via fd_pulse, then hook.tick);
  a clean stop joins the pulse and writes the hook's open hours.
- RecorderV172 (feed_v17_2_main.py 15c92388d4371678, the V1_7_2 twin): the signed Lane and AggFill swapped for LaneV172 and AggFillV172
  while the build runs (put back after); a KlineFill on the same lane, every live closed kline1m row passing its observe() on the way to
  the writer; a fresh receive-lag anchor before every health line (reanchor); the pulse thread also ticks both fillers.
- twin_main (V1.6's feed_v17_2_main.main, renamed: code/ defines main only in entries, guard S02, and hl_l5_recorder holds
  recorder_main): --fill-ceil N (FILL_CEIL_LO..FILL_CEIL_HI) and --no-kline-fill, then M.Recorder = RecorderV172 and the signed M.main
  (record, seal, downtime; the hourly seal child stays the signed feed_v2_main.py seal, spawned from the signed folder).
V1.7 changes (tests/fa/verbatim_v1.py lists them): the names are imported from the layers (V1.6 reached them as T17., RF., AN., RH.);
4 lines carry a pyright ignore comment (the twin's run-time swaps and class attributes pyright cannot follow; no code changed);
the bounds 1300 and 1800 are fa_l1_settings' names; feed_v16_pulse is code/fd_pulse.py (byte-equal, S08). Behaviour EQUAL to V1.6
(tests/fa/equality_gate_v1.py on the replay)."""
import collections
import os
import sys
import threading
import time

import fd_pulse as PU
from fa_l0_base import PROCESS, SIGNED_FILL, SIGNED_LANE, SIGNED_RECORDER, M
from fa_l1_settings import FILL_CEIL_HI, FILL_CEIL_LO
from fa_l3_refill import AggFillV172, KlineFill, LaneV172
from fa_l3_router import reanchor, router_v16
from fa_l4_store import RecvHook


class RecorderV17(SIGNED_RECORDER):
    hook = None

    def build(self):
        os.makedirs(self.s['health_dir'], exist_ok=True)                 # the hook writes its start file at once
        self.hook = RecvHook(self.s['health_dir'], PROCESS)
        signed = M.V.Router
        M.V.Router = router_v16(M.V, self.hook)
        try:
            SIGNED_RECORDER.build(self)
        finally:
            M.V.Router = signed

    def pulse_streams(self):
        frames = collections.Counter(self.router.frames_by); frames.update(self.rpc.frames_by)
        return {st: {'frames': frames[st], 'rows': w.rows} for st, w in list(self.writers.w.items())}

    def pulse_loop(self, stop):
        while not stop.wait(PU.PULSE_S):
            if self.hook is None or getattr(self, 'rpc', None) is None: continue        # build not done yet
            try:
                PU.write_pulse(self.s['health_dir'], PROCESS, os.getpid(), self.hook.epoch, self.pulse_streams())
                self.hook.tick(time.time_ns())
            except Exception as e:                                                      # never kills the recorder; alarmed
                self.alarm('PULSE', 'PULSE FAILED %r' % e, every_s=600)

    def run(self):
        stop = threading.Event()
        t = threading.Thread(target=self.pulse_loop, args=(stop,), daemon=True, name='pulse'); t.start()
        try:
            return SIGNED_RECORDER.run(self)
        finally:
            stop.set(); t.join(timeout=10)
            if self.hook is not None:
                try: self.hook.close(time.time_ns())
                except Exception as e: print('RECV HOOK CLOSE FAILED %r' % e, flush=True)


class RecorderV172(RecorderV17):
    fill_ceil = None; kline_fill = True; kfill = None

    def build(self):
        LaneV172.fill_ceil = self.fill_ceil
        M.RS.Lane, M.RS.AggFill = LaneV172, AggFillV172
        try:
            RecorderV17.build(self)
        finally:
            M.RS.Lane, M.RS.AggFill = SIGNED_LANE, SIGNED_FILL
        if self.kline_fill and 'kline1m' in self.s['ws_streams']:
            self.kfill = KlineFill(self.lane, self.writers.put, mark=self.marks_safe)
            out = self.router.out
            def out_v172(blk, r, out=out, kf=self.kfill):
                if blk == 'kline1m' and r.get('src') == 'ws': kf.observe(r)
                out(blk, r)
            self.router.out = out_v172  # pyright: ignore[reportAttributeAccessIssue]  (the signed Router's out, wrapped)

    def health(self):
        """LIVE4 29 Oct (owner go via LAYERS 10:20Z): fresh wall-minus-monotonic anchor on router and rpc before every health line
        (60 s), so receive lag stops drifting ~20 ms/h (feed_v17_2_anchor). A failure is alarmed, never stops the health line."""
        try: reanchor(self)
        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)
        return RecorderV17.health(self)

    def pulse_loop(self, stop):
        while not stop.wait(PU.PULSE_S):
            if self.hook is None or getattr(self, 'rpc', None) is None: continue
            try:
                PU.write_pulse(self.s['health_dir'], PROCESS, os.getpid(), self.hook.epoch, self.pulse_streams())
                self.hook.tick(time.time_ns())
                self.fill.tick()  # pyright: ignore[reportAttributeAccessIssue]  (an AggFillV172: the build swaps it in)
                if self.kfill is not None: self.kfill.tick()
            except Exception as e:
                self.alarm('PULSE', 'PULSE FAILED %r' % e, every_s=600)


def twin_main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if '--fill-ceil' in argv:
        i = argv.index('--fill-ceil'); RecorderV172.fill_ceil = int(argv[i + 1]); del argv[i:i + 2]  # pyright: ignore[reportAttributeAccessIssue]
        if not FILL_CEIL_LO <= RecorderV172.fill_ceil <= FILL_CEIL_HI: print('REFUSED: --fill-ceil must be 1300..1800 (75 % of 2,400 at most)', flush=True); return 2  # pyright: ignore[reportOperatorIssue]
    if '--no-kline-fill' in argv: argv.remove('--no-kline-fill'); RecorderV172.kline_fill = False
    M.Recorder = RecorderV172
    return M.main(argv)
