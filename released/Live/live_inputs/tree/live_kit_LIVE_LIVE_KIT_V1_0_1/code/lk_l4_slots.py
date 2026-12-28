"""lk_l4_slots.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L4): how a live process keeps its state across a
restart and names every start. Imports lk_l0_time and lk_l0_proc only. The live layer's rules (code/livelayer_v1_shadow_v18.py v11 checkpoint,
v14 downtime marks; LIVE_LIVE_LAYER_V1_3_6 2ef9300e1e844e7e), also taken by fdaoi (ll_fd_state_v1) and live_inputs (ll_state_v1).
  Slots(state_dir, fmt, version='', accept=(), fork=True, nice=None, log=None, max_s=300, threads_ok=False)
    fmt: the slot file name with one %s for A or B: a REQUIRED setting of the tool (no default, REVIEW_R1 A6)
    two slots A and B written in turn, each whole: <slot>.tmp, flush, fsync, os.replace (never a torn slot, never a removed file)
    .write(now_ns, make_state, sync=True, snapshot=None) -> the slot path, or None (SKIPPED, or FORK REFUSED). sync=False forks: the CHILD
        calls make_state() on its frozen copy (copy on write), writes the slot and exits; the loop never waits; a minute whose previous child
        still runs is SKIPPED and counted. snapshot=(path, make_snap): the same child then writes make_snap() to path from the SAME frozen
        state (the day-end slot and the seal snapshot without a pause in the loop, REVIEW_R1 A11). A snapshot asked is kept PENDING until
        written: a write SKIPPED, a child that fails, hangs or is lost leaves it PENDING, named 'SEAL SNAPSHOT FAILED <path> try <n>', and
        the next write carries it again; after snap_tries (3) it is FAILED, named '... given up, the day is NOT sealed' (REVIEW_R2 N2).
        A snapshot held back by FORK REFUSED stays PENDING, named 'SEAL SNAPSHOT PENDING <path>: fork refused (<n> times)' (V1.0.1, R3 S3).
        snapshot_state(path) -> READY | PENDING | FAILED | NONE; snapshot_ready(path) == READY. The tool frees the day only when READY.
        sync=True waits for a running child at most until its max_s, then kills it (never two writers, never an unbounded wait).
        A fork while the process has other threads is refused unless threads_ok (lk_l0_proc.fork_refused, A13).
    .reap(block=False) -> True when no child runs. A child older than max_s is HUNG: its process group killed, named, counted failed; the
        next write goes on (never SKIPPED for ever, M3). A child reaped elsewhere is LOST, named, never raised (A2). Counts n: ok, skipped,
        failed, refused (forked children only, as the live layer counts)
    .newest(now_ns, max_gap_s, planned_gap_s=None) -> (state, path) of the newest slot that loads whole, is a slot (a dict with version,
        wall_ns, slot 0 or 1), whose version is accepted, not from the future and not older than limit_s(...); else None (COLD). ANY error
        while loading a slot (a class of another edition, a damaged file, not a dict) skips that slot and names it in .seen (M1, D18)
    .take(state) -> the next write goes to the other slot (a WARM start keeps the slot it came from as the way back)
    .last_alive() -> the newest slot file's time (ns), read from the file system without unpickling: the last sign of life
  limit_s(max_gap_s, planned_gap_s=None) -> the WARM age limit: max_gap_s, or max(max_gap_s, planned_gap_s) after a planned stop
  down_s(last_ns, now_ns) -> seconds between the last sign of life and now: the ONE computation (start_kind and downtime_end, A7)
  start_kind(last_ns, now_ns, max_gap_s=120, planned_gap_s=7200, note=None) -> dict(kind WARM|COLD, last_ns, down_s, why): the rule for a
        tool whose own export is its state (live_inputs ll_state_v1.start_kind)
  Downtime marks (shadow v14): open_note(state_dir), downtime_begin(state_dir, reason, now_ns, version) (the --downtime command: the
        note OPEN.json written whole, a 'begin planned' row), downtime_end(state_dir, now_ns, last_ns, note, max_gap_s, start_text) at
        every start: the row and the line 'DOWNTIME END planned|unplanned|short|unknown ...'; the note moved to downtime/closed/
  mark_warm_up(state_dir, info, now_ns, proc=None) -> <state>/warm_up/warm_up_[<proc>_]<ns>.json, opened 'x' (never overwritten)
DOWNTIME_V1.tsv columns: kind (begin | end), kind2 (planned | unplanned | short | unknown), begin_utc, end_utc, down_s, reason, start."""
import json, os, pickle, time
from lk_l0_time import NS, utc
from lk_l0_proc import fork_refused, kill_group, nice_self, own_group, reap as reap_pid

DT_COLS = ('kind', 'kind2', 'begin_utc', 'end_utc', 'down_s', 'reason', 'start')


def limit_s(max_gap_s, planned_gap_s=None):
    return max_gap_s if planned_gap_s is None else max(max_gap_s, planned_gap_s)


class Slots(object):
    def __init__(self, state_dir, fmt, version='', accept=(), fork=True, nice=None, log=None, max_s=300, threads_ok=False, snap_tries=3):
        os.makedirs(state_dir, exist_ok=True)
        self.paths = [os.path.join(state_dir, fmt % x) for x in 'AB']; self.i = 0
        self.version = version; self.accept = (version,) + tuple(accept); self.fork = fork; self.nice = nice; self.log = log
        self.max_s = float(max_s); self.threads_ok = threads_ok
        self.pid = None; self.slot_name = None; self.t0 = 0.0; self.killed = False; self.t_kill = 0.0; self.snaps = {}; self.carrying = []; self.snap_tries = int(snap_tries)
        self.n = dict(ok=0, skipped=0, failed=0, refused=0); self.seen = []

    def _say(self, m):
        if self.log:
            self.log(m)

    def last_alive(self):
        best = None
        for p in self.paths:
            try:
                w = os.stat(p).st_mtime_ns
            except OSError:
                continue
            if best is None or w > best:
                best = w
        return best

    def newest(self, now_ns, max_gap_s, planned_gap_s=None):
        best = None; self.seen = []
        lim = limit_s(max_gap_s, planned_gap_s)
        for p in self.paths:
            name = os.path.basename(p)
            if not os.path.exists(p):
                self.seen.append('%s none' % name); continue
            try:
                with open(p, 'rb') as f:
                    st = pickle.load(f)
            except Exception as ex:                                         # M1: any error of a slot skips that slot, named
                self.seen.append('%s unreadable %s' % (name, type(ex).__name__)); continue
            try:
                if not isinstance(st, dict):
                    raise TypeError(type(st).__name__)
                w = st['wall_ns']; v = st.get('version')
                if not isinstance(w, int) or st.get('slot') not in (0, 1):
                    raise TypeError('wall_ns or slot')
            except Exception as ex:
                self.seen.append('%s not a slot (%s)' % (name, ex if isinstance(ex, TypeError) else 'no %s' % ex)); continue
            if v not in self.accept:
                self.seen.append('%s version %s not accepted' % (name, v)); continue
            if now_ns < w:
                self.seen.append('%s from the future' % name); continue
            if now_ns - w > lim * NS:
                self.seen.append('%s %d s old, over %d s' % (name, (now_ns - w) // NS, lim)); continue
            if best is None or w > best[0]['wall_ns']:
                best = (st, p)
        return best

    def take(self, st):
        self.i = 1 - st['slot']

    def reap(self, block=False):
        if self.pid is None:
            return True
        while True:
            rc = reap_pid(self.pid)
            if rc is not None:
                break
            if not self.killed and time.monotonic() - self.t0 > self.max_s:
                kill_group(self.pid); self.killed = True; self.t_kill = time.monotonic(); self.n['failed'] += 1
                self._say('CHECKPOINT CHILD HUNG after %g s: killed (slot %s kept as it was)' % (self.max_s, self.slot_name))
            if not block or (self.killed and time.monotonic() - self.t_kill > 2.0):
                return False
            time.sleep(0.01)
        self.pid = None
        if self.killed:
            self._snap_failed('HUNG')                                       # counted and named when killed
        elif rc == 'LOST':
            self.n['failed'] += 1; self._say('CHECKPOINT CHILD LOST (reaped elsewhere): slot %s state unknown' % self.slot_name)
            self._snap_failed('LOST')
        elif rc == 0:
            self.n['ok'] += 1
            for sp in self.carrying:
                self.snaps[sp]['state'] = 'READY'
        else:
            self.n['failed'] += 1; self._say('CHECKPOINT CHILD FAILED rc %s (slot %s kept as it was)' % (rc, self.slot_name))
            self._snap_failed('rc %s' % rc)
        self.killed = False; self.carrying = []
        return True

    def _snap_failed(self, why, paths=None):
        """N2: a requested snapshot not written stays PENDING (carried by the next write) until snap_tries, then FAILED; each named"""
        for sp in (self.carrying if paths is None else paths):
            e = self.snaps[sp]; e['tries'] += 1
            if e['tries'] >= self.snap_tries:
                e['state'] = 'FAILED'
                self._say('SEAL SNAPSHOT FAILED %s after %d tries (%s): given up, the day is NOT sealed' % (sp, e['tries'], why))
            else:
                self._say('SEAL SNAPSHOT FAILED %s try %d (%s): redone at the next write' % (sp, e['tries'], why))

    def snapshot_state(self, path):
        """READY (written whole), PENDING (asked, not written yet: the next write carries it), FAILED (given up, named), NONE (never asked)"""
        return self.snaps[path]['state'] if path in self.snaps else 'NONE'

    def snapshot_ready(self, path):
        return self.snapshot_state(path) == 'READY'

    @staticmethod
    def _dump(st, p):
        os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
        with open(p + '.tmp', 'wb') as f:
            pickle.dump(st, f, protocol=4); f.flush(); os.fsync(f.fileno())
        os.replace(p + '.tmp', p)

    def _state(self, now_ns, make_state, i):
        st = dict(version=self.version, wall_ns=now_ns)
        st.update(make_state()); st['slot'] = i
        return st

    def write(self, now_ns, make_state, sync=True, snapshot=None):
        if snapshot:                                                        # N2: asked once, kept PENDING until written
            old = self.snaps.get(snapshot[0])
            self.snaps[snapshot[0]] = dict(make=snapshot[1], tries=old['tries'] if old and old['state'] == 'PENDING' else 0, state='PENDING')
        fork = self.fork and not sync and hasattr(os, 'fork')
        if fork:
            why = fork_refused(self.threads_ok)
            if why:
                self.n['refused'] += 1
                if self.n['refused'] == 1 or self.n['refused'] % 60 == 0:
                    self._say('%s; slot not written (the older slot stays), %d refused' % (why, self.n['refused']))
                    for sp, e in self.snaps.items():                        # S3: a snapshot held back by the refusal is named, still PENDING
                        if e['state'] == 'PENDING':
                            self._say('SEAL SNAPSHOT PENDING %s: fork refused (%d times); the day is not sealed until it is written' % (sp, self.n['refused']))
                return None
            if not self.reap():
                self.n['skipped'] += 1
                return None
        elif not self.reap(block=True):                                     # a child that will not die: never two writers
            self.n['skipped'] += 1
            return None
        i = self.i; p = self.paths[i]
        carry = [(sp, e['make']) for sp, e in self.snaps.items() if e['state'] == 'PENDING']
        if fork:
            pid = os.fork()
            if pid == 0:
                try:
                    own_group()
                    if self.nice:
                        nice_self(self.nice)                                # LESSONS 9: guarded, never kills the child
                    self._dump(self._state(now_ns, make_state, i), p)
                    for sp, mk in carry:
                        self._dump(mk(), sp)
                    os._exit(0)
                except BaseException:
                    os._exit(3)
            self.pid = pid; self.t0 = time.monotonic(); self.killed = False; self.slot_name = os.path.basename(p)
            self.carrying = [sp for sp, _ in carry]
            self.i = 1 - i
            return p
        self._dump(self._state(now_ns, make_state, i), p)
        for sp, mk in carry:
            try:
                self._dump(mk(), sp); self.snaps[sp]['state'] = 'READY'
            except Exception as ex:
                self._snap_failed(repr(ex)[:120], [sp])
        self.i = 1 - i
        return p


def down_s(last_ns, now_ns):
    return (now_ns - last_ns) / NS


def start_kind(last_ns, now_ns, max_gap_s=120, planned_gap_s=7200, note=None):
    if last_ns is None:
        return dict(kind='COLD', last_ns=None, down_s=None, why='no own minute tick today or yesterday')
    down = down_s(last_ns, now_ns); lim = limit_s(max_gap_s, planned_gap_s if note else None)
    if down <= lim:
        return dict(kind='WARM', last_ns=last_ns, down_s=round(down, 1), why='own export %s s old (limit %d s%s)' % (round(down, 1), lim, ', planned' if note else ''))
    return dict(kind='COLD', last_ns=last_ns, down_s=round(down, 1), why='own export %s s old, over %d s: minutes between are a gap (GAPS.tsv)' % (round(down, 1), lim))


# ------------------------------------------------------------------ downtime marks (shadow v14)
def dt_dir(state_dir):
    d = os.path.join(state_dir, 'downtime'); os.makedirs(d, exist_ok=True)
    return d


def dt_row(state_dir, **kw):
    """one row added to DOWNTIME_V1.tsv (header first when new), flushed and fsynced"""
    p = os.path.join(dt_dir(state_dir), 'DOWNTIME_V1.tsv'); new = not os.path.isfile(p)
    with open(p, 'a') as f:
        if new:
            f.write('\t'.join(DT_COLS) + '\n')
        f.write('\t'.join(str(kw.get(c, '')).replace('\t', ' ').replace('\n', ' ') for c in DT_COLS) + '\n')
        f.flush(); os.fsync(f.fileno())


def open_note(state_dir):
    """the planned-stop note, or None (a note that does not load whole is named and left where it is)"""
    p = os.path.join(dt_dir(state_dir), 'OPEN.json')
    if not os.path.isfile(p):
        return None
    try:
        x = json.load(open(p))
        return x if x.get('reason') is not None and x.get('begin_ns') else {'reason': '(note unreadable)', 'begin_ns': 0, 'bad': True}
    except (OSError, ValueError):
        return {'reason': '(note unreadable)', 'begin_ns': 0, 'bad': True}


def downtime_begin(state_dir, reason, now_ns, version=''):
    """the --downtime command: the note written whole, the begin row; the running process is not touched"""
    reason = ' '.join(str(reason).split())
    if not reason:
        raise ValueError('DOWNTIME REFUSED: a reason is required')
    d = dt_dir(state_dir); p = os.path.join(d, 'OPEN.json'); old = open_note(state_dir)
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(dict(reason=reason, begin_ns=int(now_ns), begin_utc=utc(now_ns), by='downtime command', version=version), f)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    dt_row(state_dir, kind='begin', kind2='planned', begin_utc=utc(now_ns), reason=reason)
    return 'DOWNTIME BEGIN planned: %s at %s%s' % (reason, utc(now_ns), ('; replaces the open note: %s' % old['reason']) if old else '')


def planned_gap(note, planned_max_gap_s):
    """the planned-stop limit a start may use: planned_max_gap_s when a whole note is open, else None"""
    return planned_max_gap_s if (note is not None and not note.get('bad')) else None


def downtime_end(state_dir, now_ns, last_ns, note, max_gap_s, start_text):
    """the start's downtime row and line (planned, unplanned, short or unknown); a note is moved to downtime/closed/, never removed"""
    sd = state_dir
    down = None if last_ns is None else max(0, int(down_s(last_ns, now_ns)))
    if note is not None:
        kind2 = 'planned'; reason = note['reason']
        src = os.path.join(dt_dir(sd), 'OPEN.json'); cd = os.path.join(dt_dir(sd), 'closed'); os.makedirs(cd, exist_ok=True)
        dst = os.path.join(cd, 'OPEN_%d_closed_%d.json' % (int(note.get('begin_ns') or 0), now_ns))
        if os.path.isfile(src) and not os.path.exists(dst):
            os.replace(src, dst)
    elif last_ns is None:
        kind2 = 'unknown'; reason = 'no checkpoint (a first start or a lost state)'
    elif down > max_gap_s:
        kind2 = 'unplanned'; reason = 'no planned-stop note'
    else:
        kind2 = 'short'; reason = 'no planned-stop note'
    dt_row(sd, kind='end', kind2=kind2, begin_utc=utc(last_ns), end_utc=utc(now_ns), down_s='' if down is None else down, reason=reason,
           start=start_text[:120])
    if kind2 == 'planned':
        return 'DOWNTIME END planned: %s; down %s s (last checkpoint %s, start %s, %s)' % (reason, down, utc(last_ns), utc(now_ns), start_text[:4])
    if kind2 == 'unknown':
        return 'DOWNTIME END unknown: no checkpoint (start %s, %s)' % (utc(now_ns), start_text[:4])
    return 'DOWNTIME END %s: down %s s (last checkpoint %s, start %s, %s)' % (kind2, down, utc(last_ns), utc(now_ns), start_text[:4])


def mark_warm_up(state_dir, info, now_ns, proc=None):
    d = os.path.join(state_dir, 'warm_up'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'warm_up_%s%d.json' % ('' if proc is None else '%s_' % proc, now_ns))
    with open(p, 'x') as f:
        json.dump(dict(info, start_ns=now_ns, start_utc=utc(now_ns), **({} if proc is None else {'proc': proc})), f)
        f.flush(); os.fsync(f.fileno())
    return p
