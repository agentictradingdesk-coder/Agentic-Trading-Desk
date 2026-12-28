#!/usr/bin/env python3
"""feed_v17_2_main (team/FEED, TEST build V1_7_2; 26 Oct 2026).

THE RECORDER TWIN V1_7_2: release_v17_1/feed_v17_main (the V1_7 twin: signed recorder + RECV hook + 5 s pulse, imported unchanged from
FEED_RELEASE_V17, default ../release_v17_1) with the live gap fill of feed_v17_2_refill:
- while the signed Recorder.build runs, the signed module's Lane and AggFill are swapped for LaneV172 and AggFillV172 (put back after),
  so the lane, the aggTrade filler and every caller are the twins: one paged window per coin, the refill weight ceiling, the 429/418
  back-off, retries at 30 / 120 / 600 s;
- a KlineFill on the same lane; every live closed kline1m row passes its observe() on the way to the writer (the router's out is wrapped);
- the pulse thread also calls both fillers' tick() (retries).
  python3 -B feed_v17_2_main.py record --settings <settings.json> [--fill-ceil N] [--no-kline-fill]
--fill-ceil absent = the signed ceiling (weight_ceil, today 1,300); the prepared variant is --fill-ceil 1800. The settings file is the
signed one, unchanged (the signed loader refuses unknown keys, so the twin's options are arguments).
RE-ANCHOR (LIVE4 29 Oct): health() sets router/rpc anchor_ns fresh every tick (feed_v17_2_anchor.py).
RULE CHANGE flagged: live kline_rest_fill rows (FEED_SCOPE_ARCH_V1_7 s6 says kline fills are FINAL-only .refill parts)."""
import os, sys, time, threading

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.environ.get('FEED_RELEASE_V17', HERE if os.path.isfile(os.path.join(HERE, 'feed_v17_main.py')) else os.path.join(HERE, '..', 'release_v17_1'))
for p in (RELEASE, HERE):                                                 # HERE ends first on the path: its own files win
    if p not in sys.path: sys.path.insert(0, p)
import feed_v17_main as T17                                               # noqa: E402  (released twin; it imports the signed main)
import feed_v17_2_refill as RF                                            # noqa: E402
import feed_v17_2_anchor as AN                                            # noqa: E402  (LIVE4 29 Oct: re-anchor every health tick)

M = T17.M
SIGNED_LANE, SIGNED_FILL = M.RS.Lane, M.RS.AggFill


class RecorderV172(T17.RecorderV17):
    fill_ceil = None; kline_fill = True; kfill = None

    def build(self):
        RF.LaneV172.fill_ceil = self.fill_ceil
        M.RS.Lane, M.RS.AggFill = RF.LaneV172, RF.AggFillV172
        try:
            T17.RecorderV17.build(self)
        finally:
            M.RS.Lane, M.RS.AggFill = SIGNED_LANE, SIGNED_FILL
        if self.kline_fill and 'kline1m' in self.s['ws_streams']:
            self.kfill = RF.KlineFill(self.lane, self.writers.put, mark=self.marks_safe)
            out = self.router.out
            def out_v172(blk, r, out=out, kf=self.kfill):
                if blk == 'kline1m' and r.get('src') == 'ws': kf.observe(r)
                out(blk, r)
            self.router.out = out_v172

    def health(self):
        """LIVE4 29 Oct (owner go via LAYERS 10:20Z): fresh wall-minus-monotonic anchor on router and rpc before every health line
        (60 s), so receive lag stops drifting ~20 ms/h (feed_v17_2_anchor). A failure is alarmed, never stops the health line."""
        try: AN.reanchor(self)
        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)
        return T17.RecorderV17.health(self)

    def pulse_loop(self, stop):
        while not stop.wait(T17.PU.PULSE_S):
            if self.hook is None or getattr(self, 'rpc', None) is None: continue
            try:
                T17.PU.write_pulse(self.s['health_dir'], T17.PROCESS, os.getpid(), self.hook.epoch, self.pulse_streams())
                self.hook.tick(time.time_ns())
                self.fill.tick()
                if self.kfill is not None: self.kfill.tick()
            except Exception as e:
                self.alarm('PULSE', 'PULSE FAILED %r' % e, every_s=600)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if '--fill-ceil' in argv:
        i = argv.index('--fill-ceil'); RecorderV172.fill_ceil = int(argv[i + 1]); del argv[i:i + 2]
        if not 1300 <= RecorderV172.fill_ceil <= 1800: print('REFUSED: --fill-ceil must be 1300..1800 (75 % of 2,400 at most)', flush=True); return 2
    if '--no-kline-fill' in argv: argv.remove('--no-kline-fill'); RecorderV172.kline_fill = False
    M.Recorder = RecorderV172
    return M.main(argv)


if __name__ == '__main__':
    sys.exit(main())
