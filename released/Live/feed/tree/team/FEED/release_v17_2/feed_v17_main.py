#!/usr/bin/env python3
"""feed_v17_main (team/FEED release_v17_1, go-live list V1_7_1 step 2; FEED_SCOPE_ARCH_V1_7 s5.4 PULSE, RECV_P99; 26 Oct 2026).

THE RECORDER TWIN'S ENTRY POINT. It runs the signed code/feed_v2_main (imported from FEED_SIGNED_CODE, default ../code; never copied,
never edited) with two additions and nothing else:
- the Router is feed_v16_recvhook.RouterV16, built from the signed feed_v2_recv module: the signed _route plus the one hook line that
  counts recv_delay_wall per stream per receipt hour (RECV_EPOCH_/RECV_HIST_ files in <health_dir>). The class is swapped in on the
  signed module only while the signed Recorder.build runs, so every connection gets the hooked router; it is put back right after.
- one 'pulse' thread: every feed_v16_pulse.PULSE_S seconds it writes <health_dir>/PULSE_<PROCESS>.json (cumulative frames received
  and rows written per stream) and then calls hook.tick(now). On a clean stop the thread is joined and hook.close(now) writes this
  epoch's open hours.
Usage is the signed one: python3 -B feed_v17_main.py record|seal|downtime --settings <settings.json> [...]. seal and downtime go to
the signed main unchanged; the hourly sealer child stays the signed feed_v2_main.py seal (signed HERE)."""
import os, sys, time, threading, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNED = os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'code'))
for p in (HERE, SIGNED):
    if p not in sys.path: sys.path.insert(0, p)
import feed_v2_main as M                                                  # noqa: E402  (signed)
import feed_v16_recvhook as RH, feed_v16_pulse as PU                      # noqa: E402  (released)

PROCESS = 'FEED-A'                                                        # the HEALTH process's name for this recorder
SIGNED_RECORDER = M.Recorder                                              # kept: main() points M.Recorder at the twin


class RecorderV17(SIGNED_RECORDER):
    hook = None

    def build(self):
        os.makedirs(self.s['health_dir'], exist_ok=True)                 # the hook writes its start file at once
        self.hook = RH.RecvHook(self.s['health_dir'], PROCESS)
        signed = M.V.Router
        M.V.Router = RH.router_v16(M.V, self.hook)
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


def main(argv=None):
    M.Recorder = RecorderV17                                              # M.main builds Recorder(...) for 'record'
    return M.main(argv)


if __name__ == '__main__':
    sys.exit(main())
