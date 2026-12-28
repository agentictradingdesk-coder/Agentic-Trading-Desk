"""ll_warm_v1.py (live_inputs V0_14, LIVE4 lane KIT2, 6 Nov 2026; layer L4; design B of the LIVE4 judge 22:4xZ): how each live_inputs
process (main, coin, ctxm, flush) starts WARM in seconds and names every start, on the shared kit (tree/live_kit_LIVE_LIVE_KIT_V1_0_1):
  - the small live state in the kit's two slots (lk_l4_slots.Slots, <proc>_slot_A|B.pkl), written every SLOT_S by a FORKED child (copy on
    write: the loop never waits; a minute whose child still runs is SKIPPED and counted by the kit);
  - the parts of SEALED hours and SEALED days in ll_parts_v1.Parts (<proc>_parts/run=<lineage>/), written ONCE by the same child from the
    same frozen state (the process's make_state calls its own part writer first), read at a start instead of rebuilt. A LINEAGE is the
    run of starts that began with one COLD start (its start ns; every WARM start carries it in the slot): a part holds the values AS USED
    by that lineage, so a WARM start holds exactly what the process held before it stopped, and a part of another lineage (an earlier
    COLD start, values from other rows) is never mixed in;
  - the start kind by the kit's rule (Slots.newest: a whole slot of an accepted version not older than max_gap_s 120 s, or planned_gap_s
    7,200 s after a planned stop note, lk_l4_slots.planned_gap), the downtime row (downtime_end) and the warm-up mark (mark_warm_up);
  - the input guard by the kit (lk_l1_settings.outside_paths + refuse_start; the OUTSIDE roots from settings/data/ROOTS.tsv, read by
    lk_l5_guard.read_roots: no machine path in code);
  - the clock words and the day clock from the kit (lk_l0_time, lk_l4_dayclock.DayClock).
Every process keeps its own folder <STATE_DIR>/<proc>/ (slots, parts, downtime, warm_up), so four processes never share a note or a mark.
  Warm(state_dir, proc, version, slot_s=60, max_gap_s=120, planned_gap_s=7200, max_s=300, log=print)
    .start(now_ns) -> (state or None, info): info = dict(kind WARM|COLD, why, slot, slot_age_s, seen, parts_seen); the slot taken (the next
        write goes to the other slot, the slot it came from stays as the way back)
    .step(now_ns, make_state) -> the slot path when a write was started this call, else None; never blocks (kit reap); its first 3 writes
        refuse a state holding a class of the running script (main_classes: such a slot cannot be loaded by the next start, J20270411)
    .stop() waits for a running child at most its max_s (a smoke's end, tests)
    .parts: the process's ll_parts_v1.Parts
  guard(paths, roots_tsv) -> exits 2 'REFUSED OUTSIDE_PATH ...' when any path lies under an OUTSIDE root of the roots table (V0_13
      ll_state_v1.guard's rule, now the kit's one computation)
  hour_of(u_us) -> the hour start of u (us); hours(a_us, b_us) -> the hour starts H with a <= H < b; hkey(H) -> 'YYYYMMDDHH'"""
import os, sys, time
_KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tree', 'live_kit_LIVE_LIVE_KIT_V1_0_1', 'code')
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import lk_l4_slots as SL
from lk_l1_settings import outside_paths, refuse_start, norm
from lk_l5_guard import read_roots
from ll_parts_v1 import Parts

HOUR_US = 3_600_000_000


def main_classes(obj):
    """the names of objects in obj whose class is defined in the running script (__main__): a slot holding one cannot be loaded by the
    next start, which reads its slot before the script defines its classes (J20270411). Walks obj by a pickler to a null sink"""
    import io, pickle
    found = []

    class P(pickle.Pickler):
        def reducer_override(self, o):
            t = o if isinstance(o, type) else type(o)
            if getattr(t, '__module__', None) == '__main__' and t.__name__ not in found:
                found.append(t.__name__)
            return NotImplemented
    P(io.BytesIO(), protocol=4).dump(obj)
    return found


def checked(make_state, lin, check):
    """the slot maker the child runs: make_state() plus the lineage; on the checked writes a slot holding a class of __main__ is refused
    (the child fails, the kit names CHECKPOINT CHILD FAILED and keeps the older slot) and named by MAIN CLASS IN SLOT"""
    def mk():
        st = dict(make_state(), lineage=lin)
        if check:
            bad = main_classes(st)
            if bad:
                print('MAIN CLASS IN SLOT: %s (a start could not load it): slot refused' % bad, flush=True)
                raise TypeError('main class in slot: %s' % bad)
        return st
    return mk


def hour_of(u_us):
    return int(u_us) // HOUR_US * HOUR_US


def hours(a_us, b_us):
    h = -(-int(a_us) // HOUR_US) * HOUR_US
    out = []
    while h < b_us:
        out.append(h); h += HOUR_US
    return out


def hkey(H):
    return time.strftime('%Y%m%d%H', time.gmtime(int(H) // 1_000_000))


def guard(paths, roots_tsv):
    roots = [norm(r) if r.endswith('/') else r for r in read_roots(roots_tsv).get('OUTSIDE', [])]
    ps = [norm(p) for p in paths if isinstance(p, str) and p.startswith('/')]
    refuse_start(['OUTSIDE_PATH %s' % x for x in outside_paths(ps, roots)], 'settings')


class Warm(object):
    def __init__(self, state_dir, proc, version, slot_s=60, max_gap_s=120, planned_gap_s=7200, max_s=300, log=print):
        self.dir = os.path.join(state_dir, proc); os.makedirs(self.dir, exist_ok=True)
        self.proc, self.version, self.slot_s, self.max_gap_s, self.planned_gap_s, self.say = proc, version, float(slot_s), int(max_gap_s), int(planned_gap_s), log
        self.slots = SL.Slots(self.dir, proc + '_slot_%s.pkl', version=version, fork=True, nice=10, log=log, max_s=max_s)
        self.parts = None; self.lineage = None; self.next_ns = 0; self.info = None; self.nw = 0; self.planned = None; self.prune_h = None
        self.cap_gb = float(os.environ.get('LL_RSS_CAP_GB') or 0); self.cap_next = 0; self.cap_exit = False; self.relief_next = 0   # V0_14_9: the memory cap (0 = off)

    def start(self, now_ns):
        note = SL.open_note(self.dir); pg = SL.planned_gap(note, self.planned_gap_s); self.planned = pg   # kept: start() closes the note, later checks of this start use it (J20270522)
        last = self.slots.last_alive(); got = self.slots.newest(now_ns, self.max_gap_s, pg); st = None
        if got is not None:
            st, p = got; self.slots.take(st); age = round((now_ns - st['wall_ns']) / 1e9, 1)
            info = dict(kind='WARM', why='slot %s %s s old (limit %d s%s)' % (os.path.basename(p), age, SL.limit_s(self.max_gap_s, pg), ', planned' if pg else ''), slot=p, slot_age_s=age)
        else:
            info = dict(kind='COLD', why='no slot to load: %s' % ('; '.join(self.slots.seen) or 'none'), slot=None, slot_age_s=None)
        self.lineage = st['lineage'] if st is not None and st.get('lineage') else str(now_ns)          # a COLD start begins a lineage
        self.parts = Parts(os.path.join(self.dir, self.proc + '_parts', 'run=%s' % self.lineage)); info['lineage'] = self.lineage
        info['seen'] = list(self.slots.seen); info['version'] = self.version
        line = SL.downtime_end(self.dir, now_ns, last, note, self.max_gap_s, info['kind'])
        info['downtime'] = line; SL.mark_warm_up(self.dir, info, now_ns, self.proc)
        self.say('START %s %s: %s | %s' % (self.proc, info['kind'], info['why'], line)); self.info = info
        self.next_ns = now_ns + int(self.slot_s * 1e9)
        return st, info

    def rss_gb(self):
        """V0_14_10: the process's physical footprint (macOS `footprint`, what Activity Monitor shows), not ps RSS: RSS counts the mapped
        part files and shared pages (main read 9.4-11.9 GB by RSS while its footprint was 4.6 GB, 4 Dec)"""
        return footprint_gb(os.getpid())

    def cap_check(self, now_ns, every_s=600, min_gap_s=21600):
        """V0_14_9 (RAM of live processes must be stable): every 10 min the process's RSS against LL_RSS_CAP_GB; over it
        and no capped restart in the last 6 h (cap_restart.txt), it writes a planned-downtime note and asks for a WARM restart after its next
        slot (step raises SystemExit 75 once the slot is written; launchd starts it again and the start loads the slot at its normal size)"""
        if self.cap_gb <= 0 or now_ns < self.cap_next or self.cap_exit:
            return False
        self.cap_next = now_ns + int(every_s * 1e9); g = self.rss_gb()
        if g <= self.cap_gb:
            return False
        mark = os.path.join(self.dir, 'cap_restart.txt')
        try: last = float(open(mark).read().split()[0])
        except Exception: last = 0.0
        if now_ns / 1e9 - last < min_gap_s:
            self.say('RSS CAP %s %.2f GB > %.2f GB: a capped restart ran %.0f min ago, not again within 6 h' % (self.proc, g, self.cap_gb, (now_ns / 1e9 - last) / 60)); return False
        open(mark, 'w').write('%.0f %s %.2f GB\n' % (now_ns / 1e9, self.proc, g))
        SL.downtime_begin(self.dir, 'RSS cap %.2f GB > %.2f GB: planned WARM restart' % (g, self.cap_gb), now_ns, self.version)
        self.say('RSS CAP %s %.2f GB > %.2f GB: planned WARM restart after the next slot' % (self.proc, g, self.cap_gb)); self.cap_exit = True; self.next_ns = 0
        return True

    def step(self, now_ns, make_state):
        if now_ns >= self.relief_next:                                            # V0_14_11: freed memory handed back once a minute
            self.relief_next = now_ns + 60 * 10**9; relieve()
        self.cap_check(now_ns)                                                    # V0_14_9: the memory cap
        gone = self.prune(now_ns)                                                  # V0_14_7: retention, once an hour
        if gone:
            self.say('PRUNE %s %d parts: %s' % (self.proc, len(gone), ', '.join(os.path.relpath(g, self.dir) for g in gone)[:600]))
        if now_ns < self.next_ns:
            self.slots.reap()
            return None
        self.next_ns = now_ns + int(self.slot_s * 1e9)
        lin = self.lineage; t = time.perf_counter(); n0 = dict(self.slots.n)
        p = self.slots.write(now_ns, checked(make_state, lin, self.nw < 3), sync=self.cap_exit); ms = (time.perf_counter() - t) * 1e3   # the first 3 writes checked for classes of __main__
        if self.cap_exit and p is not None:                                       # V0_14_9: the slot is on disk: exit for the WARM restart
            self.slots.reap(block=True); self.say('RSS CAP %s: slot written, exit 75 for the WARM restart' % self.proc); raise SystemExit(75)
        self.nw += 1
        if p is None or self.nw <= 3 or self.nw % 10 == 0 or ms > 200:              # the loop's cost of a write (the fork), and the newest slot's bytes
            try:
                b = max((os.path.getsize(q), q) for q in self.slots.paths if os.path.exists(q))
            except ValueError:
                b = (0, '')
            self.say('SLOT %s write %s in %.0f ms (newest %s %d bytes), counts %s' % (self.proc, 'started' if p else 'not started', ms, os.path.basename(b[1]), b[0], self.slots.n))
        return p

    def prune(self, now_ns):
        """V0_14_7 retention ( approves LIVE4's rule), once an hour: what no start can read is removed.
        dead lineages: another run=<lineage> folder (a start loads only its own lineage) once the current lineage is 24 h old;
        current lineage: day=<D> parts older than yesterday (coin, ctxm read today's day part), hour=<H> parts older than 60 h (main's WARM
        start restores C4 from the last 52 h). Returns the removed paths."""
        h = now_ns // 3_600_000_000_000
        if self.parts is None or h == self.prune_h:
            return []
        self.prune_h = h; return prune_parts(os.path.dirname(self.parts.root), self.lineage, now_ns)

    def stop(self):
        return self.slots.reap(block=True)


_LIBC = []


def relieve():
    """V0_14_11 (Memory Used must not sit at 50 GB): macOS's malloc keeps memory a program has freed mapped to it
    ('reclaimable', still shown as used: 9.4 GB in the live Python services on 4 Dec) until the system is under pressure;
    malloc_zone_pressure_relief(NULL, 0) hands it back now. Cheap (a few ms); never raises."""
    try:
        if not _LIBC:
            import ctypes
            c = ctypes.CDLL('/usr/lib/libSystem.B.dylib'); c.malloc_zone_pressure_relief.restype = ctypes.c_size_t; _LIBC.append(c)
        return int(_LIBC[0].malloc_zone_pressure_relief(None, 0))
    except Exception:
        return -1


def footprint_gb(pid):
    import re, subprocess
    try:
        o = subprocess.run(['footprint', '-p', str(pid)], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r'phys_footprint:\s*([0-9.]+)\s*(KB|MB|GB)', o) or re.search(r'Footprint:\s*([0-9.]+)\s*(KB|MB|GB)', o)
        return float(m.group(1)) * {'KB': 1 / 2**20, 'MB': 1 / 1024, 'GB': 1.0}[m.group(2)] if m else 0.0
    except Exception:
        return 0.0


def prune_parts(parts_dir, lineage, now_ns, keep_hours=60, dead_after_s=86400):
    import shutil
    out = []; cur = os.path.join(parts_dir, 'run=%s' % lineage)
    if not os.path.isdir(parts_dir):
        return out
    cur_age_s = (now_ns - int(lineage)) / 1e9 if str(lineage).isdigit() else 0
    yday = time.strftime('%Y%m%d', time.gmtime(now_ns / 1e9 - 86400)); hcut = time.strftime('%Y%m%d%H', time.gmtime(now_ns / 1e9 - keep_hours * 3600))
    for n in sorted(os.listdir(parts_dir)):
        p = os.path.join(parts_dir, n)
        if n.startswith('run=') and p != cur and cur_age_s >= dead_after_s and os.path.isdir(cur):
            shutil.rmtree(p, ignore_errors=True); out.append(p)
    if os.path.isdir(cur):
        for n in sorted(os.listdir(cur)):
            k, _, v = n.partition('=')
            if (k == 'day' and v < yday) or (k == 'hour' and v < hcut):
                shutil.rmtree(os.path.join(cur, n), ignore_errors=True); out.append(os.path.join(cur, n))
    return out
