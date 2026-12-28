"""ll_dayroll_v2.py (LIVE4, 6 Nov 2026; LIVE_CHANGE T4 step 7; the owner D202611060548_live and D202611061410_b4e8): the day clock and the
off-loop child every live process needs to stay up across 00:00Z (live_layer's pattern: code/livelayer_v1_shadow_v18.py, the day in RAM,
the day seal by a CHILD at nice 10, the loop never waits). = fdaoi's ll_dayroll_v1 (targets, trade_times, live_days: unchanged copies)
plus, for live_inputs and the next live tool (a MOVE_TO_SHARED candidate, T4 STEP2_CLOSEST.md):
  day_of(u_us) -> 'YYYYMMDD' of a moment;  d0_of(D) -> its 00:00:00Z in us;  shift(D, k) -> D + k days
  DayClock(D, seal_after_s=120).due(u_us) -> 'roll' once when u is in a later day than D (call it before every tick of u),
      'seal' once when u >= the new day's d0 + seal_after_s (yesterday settled, as fdaoi's carry at 00:02Z), else None
  Child(): .start(fn) forks fn() at nice 10 (os.nice refused at nice 20 is caught: LESSONS_LIVE4 9); .poll() -> None while it runs,
      ('ok', value) or ('err', text) once it ended; .busy; the answer comes back pickled through a pipe, the loop never waits
  nice_child() the guarded os.nice(10) a child calls first"""
import calendar, os, pickle, select, time
import numpy as np

US = 1_000_000; DAY_US = 86_400 * US


def day_of(u_us):
    return time.strftime('%Y%m%d', time.gmtime(u_us / US))


def d0_of(D):
    return calendar.timegm(time.strptime(str(D), '%Y%m%d')) * US


def shift(D, k):
    return day_of(d0_of(D) + k * DAY_US)


def nice_child():
    try:
        os.nice(10)
    except OSError:
        pass                                     # macOS at nice 20 (runner jobs) raises: go on, never kill the child for it


class DayClock:
    def __init__(self, D, seal_after_s=120):
        self.D = str(D); self.seal_after = int(seal_after_s) * US; self.sealed = True

    def due(self, u_us):
        d = day_of(u_us)
        if d > self.D:
            self.D = d; self.sealed = False
            return 'roll'
        if not self.sealed and u_us >= d0_of(self.D) + self.seal_after:
            self.sealed = True
            return 'seal'
        return None


class Child:
    def __init__(self):
        self.pid = None; self.r = None; self.buf = b''; self.what = None

    @property
    def busy(self):
        return self.pid is not None

    def start(self, fn, what=''):
        if self.pid is not None:
            return False
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            os.close(r)
            try:
                nice_child()
                try:
                    b = pickle.dumps(('ok', fn()), protocol=pickle.HIGHEST_PROTOCOL)
                except BaseException as e:
                    b = pickle.dumps(('err', repr(e)))
                with os.fdopen(w, 'wb') as f:
                    f.write(b)
            finally:
                os._exit(0)
        os.close(w); self.pid, self.r, self.buf, self.what = pid, r, b'', what
        return True

    def poll(self, block=False):
        if self.pid is None:
            return None
        while True:
            rd, _, _ = select.select([self.r], [], [], None if block else 0)
            if not rd:
                return None
            b = os.read(self.r, 1 << 20)
            if b:
                self.buf += b
                continue
            break
        os.close(self.r); os.waitpid(self.pid, 0); self.pid = None
        try:
            return pickle.loads(self.buf)
        except Exception as e:
            return ('err', 'no answer from the child: %r' % e)


# ---- fdaoi ll_dayroll_v1 (3b54278bfbadc089), unchanged
def targets(dd, D, h, stream):
    if dd == D:
        return {'forceOrder': {'full', 'liq'}, 'trade': {'full', 'bins'}, 'openInterest': {'full'}, 'markPrice': {'full'}}.get(stream, set())
    t = {'forceOrder': {'full', 'liq'}, 'trade': {'spans'}, 'openInterest': {'full'}, 'markPrice': {'full'}}.get(stream, set())
    if stream == 'trade' and h >= 22: t = t | {'bins'}
    return t


def trade_times(cols, bysym):
    sym = np.asarray(cols['symbol'], dtype=object)
    pm = np.asarray(cols['p_m'], dtype=np.int64); qm = np.asarray(cols['q_m'], dtype=np.int64)
    T = np.asarray(cols['T'], dtype=np.int64); R = np.asarray(cols['recv_wall_ns'], dtype=np.int64)
    ok = ~((pm == 0) & (qm == 0))
    out = {}
    for s in np.unique(sym[ok]):
        c = bysym.get(s)
        if c is None: continue
        k = ok & (sym == s)
        out[c] = (T[k] * 1000, R[k] // 1000)
    return out


def live_days(sealed_h, Dp, D):
    return {D} | ({Dp} if all('%s%02d' % (Dp, h) in sealed_h for h in range(24)) else set())
