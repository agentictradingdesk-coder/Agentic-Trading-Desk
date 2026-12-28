"""livelayer_v1_shadow_v16.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v15.py 0561c52c with ONE addition, PAPER TRADING (team/LIVELAYER/paper:
README design note; livelayer_v1_paper_v2 ad48a36f and the view livelayer_v1_paper_view_v1 ab3dae8f, both LAB1 PASS as modules). Settings
key 'paper' (absent or null: off): dict(cards=[{path, sha16}], ledger_dir, costs, costs_sha16, planted). Each card file is imported only
when its sha16 is the one named and the paper law passes on its text (no network import, key or order word: LAB1 MUST
08:11:30Z) (it exposes CARD); the costs table too; a mismatch or the paper law's refusal turns paper OFF, named on the
start line ('PAPER on (n cards)', 'PAPER off', 'PAPER REFUSED: <why>'), never a crash loop. Each step: every trade row the follower hands
the engine also goes to paper.on_trade (coin, exchange time, price); after engine.advance the fires drained since the last step go to
paper.step(now, fires, EngineView(engine)). The paper state rides the checkpoint slot (a WARM start keeps open trades and waits). Values
of the engine are unchanged. v15 text follows.
livelayer_v1_shadow_v15.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v14.py 6c3a8acd with ONE change: the engine is livelayer_v1_engine_v14
(the indicators block NAUTILUS.S01, S02, S09, team/LIVELAYER/indicators; on when the settings' engine cfg has ind: true), sealed by seal
v9 (part IND_LIVE). The start line names the block: 'IND on (producer pinned 2ad9df92f9f4f82f)', 'IND off' or 'IND REFUSED: <why>' (a
changed producer never stops the shadow). A WARM start takes v14's (and older) slots: their engine v13 state is restored whole and the
block starts fresh at the restore (LIVE_WARMUP until a chain that saw every minute end). A COLD start: the same (fresh chains; the backfill
of the chains from the feed record at a COLD start is OPEN, LAB1 MUST (1), named). v14 text follows.
livelayer_v1_shadow_v14.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v13.py 2001e5d0 with ONE addition, DOWNTIME MARKS (the recorder's rule, LIVE4
06:48:57Z (3)). Engine, values and every other line unchanged.
  python3 -B livelayer_v1_shadow_v14.py --downtime --settings <settings.json> --reason "<text>"
     BEFORE a planned stop (a reboot, an update, an install): writes <state>/downtime/OPEN.json whole (tmp + replace: reason, begin
     wall ns) and a 'begin planned' row in <state>/downtime/DOWNTIME_V1.tsv. It does not stop the process (the owner or the reboot does).
  At every START the shadow writes one row and one line 'DOWNTIME END ...':
     planned:   an OPEN note exists: 'end planned: <reason>; down N s' (N = start minus the newest checkpoint slot's file time, the last
                sign of life); the note moved (mv) to downtime/closed/; and the newest slot is taken WARM when N <= planned_max_gap_s
                (setting, default 7200 s; max_gap_s 120 s stays the rule for an unplanned stop), named on the start line;
     unplanned: no note and N > max_gap_s: 'end unplanned: down N s' (COLD, as before);
     a restart within max_gap_s with no note: 'end short: down N s' (WARM, as before);
     no slot at all: 'end unknown: no checkpoint' (a first start or a lost state).
  DOWNTIME_V1.tsv columns: kind (begin | end), kind2 (planned | unplanned | short | unknown), begin_utc, end_utc, down_s, reason, start.
v13 text follows.
livelayer_v1_shadow_v13.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v12.py ca22bad5 with LAB1's MUST 06:08:56Z: on engine v13 (spills
written to .tmp then os.replace'd), and an existing spill file is adopted only if it loads whole (out_v3.spill_loads); a cut file is
moved aside to <spill>/_aside/<name>.cut_<UTC> (never removed) and the RAM hour kept, to be spilled again. v12 text follows.
livelayer_v1_shadow_v12.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v11.py e2cda17c with ONE change, A RESTART AFTER AN HOUR'S SPILL (live
23 Oct 06:00Z: a WARM start restored hour 05's alarm metrics unspilled from the 05:59 checkpoint, while the process before it had already
written METRICS_ALARMS_<hour 05>.npz at the 06:00 roll; out_v2's 'x' open refused it and the shadow crash-looped): after a WARM restore,
every held hour whose spill file already exists is marked spilled (the file on disk is the later, complete one) and dropped from RAM,
never rewritten; counted on the start line. v11 text follows.
livelayer_v1_shadow_v11.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v10.py 8938c162 with ONE change, THE MINUTE CHECKPOINT OFF THE STEP PATH
(LAB1 05:28:56Z; the first live step over 1 s, 2.20 s at 05:21Z, was the minute checkpoint pickling about 55 MB under load 19.7): the
loop writes the transport frame (the minute's new rows, small) and then FORKS: the child pickles the frozen copy of the engine and the
follower (copy-on-write, nothing shared after the fork) and writes the slot by tmp + os.replace, then exits; the loop never waits. A
minute whose previous child still runs is SKIPPED and counted (the slot stays the older one, a WARM restart loses at most two minutes);
a child that fails is counted and named. The day-end checkpoint before the seal snapshot and the run_s stop stay synchronous (they
wait for a running child first). Setting ckpt_fork (default true). STATUS adds 'ckpt children ok/skipped/failed'. v10 text follows.
livelayer_v1_shadow_v10.py (BUILD1, 23 Oct 2026) = livelayer_v1_shadow_v9.py 269f6941 with TWO changes, LAB1 RULING 22:24:52Z: w per stream =
min(w_cap_us, max(w_floor_us, the last whole hour's p99)): hour 21 of 22 Oct held two receive stalls (26 s, 16 s) and gave a p99 of
11.05 s, so every step of hour 22 closed 11 s late; with the cap a stall gives LATE rows (kept, sealed) instead. Setting w_cap_us
(default 0 = no cap, v9; the live settings 5,000,000). After a WARM restore the settings' spill_dir wins over the one inside the
checkpoint (a copied or moved state never writes the old folder). A WARM start also takes v7, v8 and v9 slots. v9 text follows.
livelayer_v1_shadow_v9.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v8.py 0997ff62 with TWO changes, LAB1 RULING 19:25:14Z: w per stream =
max(w_floor_us, w_for(stream, now)) (the last whole record hour's p99, else the default): at 19:00Z the hour's p99 (1.49 s) let the Mac's
load spikes (write lag 3.2 s) make 12,254 LATE rows. Setting w_floor_us (default 0 = v8; the live settings 2,000,000). A WARM start also
takes v7 and v8 slots. v8 text follows.
livelayer_v1_shadow_v8.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v7.py 15bcd817 with ONE change (LAYERS 19:10:02Z, the A1 roster move to
root_year52b at a day boundary): settings 'a1_roster_switch' {from_day: YYYYMMDD, dir: new roster folder} (default none) makes A1's
roster(D) the old folder before from_day and the new one from it (livelayer_v1_roster_switch_v1.SwitchRoster), set after a COLD start
and after a WARM restore (a restored engine carries its old roster inside it: a settings change alone would not reach it), named on the
start line. A WARM start also takes shadow v7's checkpoint slots (engine v11 both, the same slot format), so the restart that installs
v8 keeps the day. Values unchanged before from_day. v7 text follows.
livelayer_v1_shadow_v7.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v6.py 7b5b183f on engine v11 (seal v8: the seal child's METRICS_LIVE in
typed arrays). Nothing else. v6 text follows.
livelayer_v1_shadow_v6.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v5.py 752558a0 on engine v10 (the day's fires ride in the engine's
checkpoint: the seal child and a WARM restart keep them; v5 on engine v9 sealed an EMPTY ALARM_LIVE from its child). Nothing else. v5 text follows.
livelayer_v1_shadow_v5.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v4.py 73095ac3 on engine v9 (kept trades as 5-tuples: RAM under a burst)
and, on the STATUS line, the RAM NOW (resident and macOS footprint, proc_pid_rusage) beside the peak: v4 printed only ru_maxrss, a peak that
never comes down; when the footprint passes ram_alarm_mb (default 2048, LAB1 MUST 17:11:25Z) the status is followed by a line
'ALARM RAM <footprint> MB > <limit> MB' (every status while above). Values unchanged. v4 text follows.
livelayer_v1_shadow_v4.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v3.py 13a995b9 with ONE change (LAB1 M3 16:45:35Z, the owner's 'every value
within 1 second'): every step is timed on the wall clock (poll + feed + advance + any checkpoint, snapshot or child start in it) and the
STATUS line carries, over its window: steps, compute p99 and max, steps over 1 s, the delay of the slowest step's end past its step time
(compute done minus now), and the slowest checkpoint. Values unchanged. v3 text follows.
livelayer_v1_shadow_v3.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v2.py db7b45e2 with THREE changes. (1) Engine v8 (A1 live spans drained
for every coin: v7 grew without bound on the coins outside roster(D)) and its seal v6. (2) feed_v5: wm = min(last fsync - batch_s,
oldest held - 1) on LIVE4's 4th fsync column (F4; a 3-column log counted wm_uncapped). (3) LAB1 MUST 16:13:03Z: the settings carry 'env'
with the four folders LIVELAYER_C22, LIVELAYER_SCOUT_ALARMS, LIVELAYER_LAB3, LIVELAYER_FEED_CODE (LIVELAYER_E_PX2 too when given); each
must be an existing folder or the start is REFUSED; they are set in this process before anything reads them and pass to the seal child.
feed_code defaults to env LIVELAYER_FEED_CODE. v2 text follows.
livelayer_v1_shadow_v2.py (BUILD1, 22 Oct 2026) = livelayer_v1_shadow_v1.py on engine v7 + feed_v4 with LAB1's rulings 14:25:07Z and 15:30:27Z:
  (1) COINS: PRICE and C0 on every coin of roster_csv (the feed's list, 84); A1, A01, A02 only on the A1 producer's roster(D)
      (a1_roster_dir: ROSTER_<monday>.csv, 52); the follower reads the feed's coins.
  (2) the 250 ms loop and the 2 checkpoint slots stand; wm = the fsync line - batch_s (feed_v4), rows behind it counted (late_behind_wm).
  (3) NO IN-PROCESS SEAL: at D+1 00:00 + seal_at_s the loop writes a checkpoint and a SEAL SNAPSHOT <state>/seal/seal_<D>.pkl (the engine's
      checkpoint, the transport files with offsets, the engine settings), frees day D-1 in RAM, and starts a CHILD process at nice 10:
      python3 -B livelayer_v1_shadow_v2.py --seal <snapshot> --day D --out <out_root>; the child rebuilds the engine from the snapshot and
      the transport and seals D by lab3.write (through engine v7's seal); its log is <state>/seal/seal_<D>.log; the loop never waits. The
      loop checks the child each step: rc 0 -> SEALED (its part sha16s read from the log), else one retry from the same snapshot, then
      SEAL FAILED named on the status line (never silent).
  (4) a COLD start is named: <state>/warm_up/warm_up_<start ns>.json (kind, start, coins) and the status lines; its first day is excluded
      from the ties by LAB4 (never a pass).
  Engine v7 checkpoints its LATE rows itself, so the transport carries PRICE, A1 and LIVE metrics rows only.
v1 text follows.
livelayer_v1_shadow_v1.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7f s3, s6, s8 L-P1; LAB1 13:46:26Z: 'then the live engine runs in
shadow beside the feed, sealing into lab_days_live'). THE SHADOW RUNNER: one process, the live engine (v6) fed by adapter (b) (feed_v2) from
the feed's live record, on the wall clock. Paper: nothing trades; it reads the record and writes only lab_days_live (by lab3.write, through
the engine's seal) and its own state folder.

EVERY poll_s (0.25 s): poll the follower; holes of the raw trade stream -> engine.gap (LAB1 14:08:49Z (1)); w per stream = the follower's
  w_for(stream, now) (p99 of the last whole record hour, else the default: LAB1 14:08:49Z (2)); feed both streams with their watermarks;
  advance to now. Every ckpt_s: CHECKPOINT = the engine's checkpoint + the follower's position (parts, byte offsets, ids, w histograms),
  written to one of two slots in turn (<state>/shadow_ckpt_A.pkl, _B.pkl; a slot is written whole to <slot>.tmp, then os.replace: never a
  torn checkpoint, never a deleted file of anyone). At D+1 00:00 + seal_at_s: the engine SEALS day D into out_root (lab_days_live) and
  frees it (once; a day already sealed in this run's state is not sealed twice; the seal itself skips an equal part, UP TO DATE).
TRANSPORT of the values AS USED (V3 s1: a transport, never a store): the engine's checkpoint holds its state, not the day's values; so at
  every checkpoint the rows added since (PRICE bins, A1 steps, LIVE metrics, LATE rows) are appended as one frame (8-byte length + pickle)
  to <state>/tx/tx_<start ns>.bin, fsync'ed, and the checkpoint records (file, offset, last write) of every file still needed. A warm start
  re-adds those frames, so the day's seal holds the values used before the restart. After the seal of day X a new file starts, and only
  files written since X+1 00:00 - 1 h stay listed (they hold X's last hour, which A1's seal of X+1 reads); files are never deleted.
START: WARM from the newer valid slot when its wall time is within max_gap_s of now (rows after it are read by the restored follower from
  its offsets: none twice, none lost); else COLD at now (named in the status: no D-1 minute counts, so no THIN_FEED on the first day; A01 has
  no bar for 6 h; the first day's parts hold only the observed span).
STATUS: one line every status_s on stdout: rows, wm lag per stream, w, stale and gap counts, late rows, RSS.
SETTINGS (JSON; an unknown key is refused): feed_root, roster_csv, out_root, state_dir, spill_dir, poll_s, ckpt_s, max_gap_s, seal_at_s,
  status_s, run_s (tests: stop after n s), w_default_us, feed_code, engine (extra engine cfg: alarms, c22, a1_roster, live, clock, lab3).
USE: python3 -B livelayer_v1_shadow_v2.py --settings <settings.json>
NOT IN IT: no launchd, no restart loop (the owner installs it), no download, no outcome."""
import csv, datetime, json, os, pickle, resource, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import subprocess
import livelayer_v1_engine_v14 as EN
import livelayer_v1_feed_v5 as FD
import livelayer_v1_roster_switch_v1 as RS
import importlib.util, hashlib
PAPER_DIR = os.path.join(os.path.dirname(HERE), 'paper')

US = 1_000_000; NS = 1_000_000_000; DAY_NS = 86_400 * NS
VERSION = 'livelayer_v1_shadow_v16'
SLOTS_OK = (VERSION, 'livelayer_v1_shadow_v15', 'livelayer_v1_shadow_v14', 'livelayer_v1_shadow_v13', 'livelayer_v1_shadow_v12', 'livelayer_v1_shadow_v11', 'livelayer_v1_shadow_v10', 'livelayer_v1_shadow_v9', 'livelayer_v1_shadow_v8', 'livelayer_v1_shadow_v7')    # v7's slots: the same engine (v11) and slot format, so the switch-in restart is WARM
DEFAULTS = dict(feed_root=None, roster_csv=None, out_root='${HOME_DIR}/volat_store/lab_days_live', state_dir=None, spill_dir=None,
                poll_s=0.25, ckpt_s=60, max_gap_s=120, seal_at_s=300, status_s=60, run_s=None, w_default_us=250_000, feed_code=None,
                a1_roster_dir=None, batch_s=0.1, match_wait_s=10.0, python=None, seal_nice=10, engine={}, env={}, ram_alarm_mb=2048, a1_roster_switch=None, w_floor_us=0, w_cap_us=0, ckpt_fork=True, planned_max_gap_s=7200, paper=None)
ENV_REQUIRED = ('LIVELAYER_C22', 'LIVELAYER_SCOUT_ALARMS', 'LIVELAYER_LAB3', 'LIVELAYER_FEED_CODE')   # LAB1 MUST 16:13:03Z
ENV_ALLOWED = ENV_REQUIRED + ('LIVELAYER_E_PX2',)


DT_COLS = ('kind', 'kind2', 'begin_utc', 'end_utc', 'down_s', 'reason', 'start')


def utc(ns):
    return datetime.datetime.fromtimestamp(ns / NS, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ns else ''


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


def dt_open(state_dir):
    """the planned-stop note, or None (a note that does not load whole is named and left where it is)"""
    p = os.path.join(dt_dir(state_dir), 'OPEN.json')
    if not os.path.isfile(p):
        return None
    try:
        x = json.load(open(p))
        return x if x.get('reason') is not None and x.get('begin_ns') else {'reason': '(note unreadable)', 'begin_ns': 0, 'bad': True}
    except (OSError, ValueError):
        return {'reason': '(note unreadable)', 'begin_ns': 0, 'bad': True}


def downtime_begin(settings, reason, now_ns):
    """the --downtime command: the note written whole, the begin row; the running process is not touched"""
    s = load_settings(settings)
    reason = ' '.join(str(reason).split())
    if not reason:
        raise ValueError('DOWNTIME REFUSED: a reason is required')
    d = dt_dir(s['state_dir']); p = os.path.join(d, 'OPEN.json'); old = dt_open(s['state_dir'])
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(dict(reason=reason, begin_ns=int(now_ns), begin_utc=utc(now_ns), by='downtime command', version=VERSION), f)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    dt_row(s['state_dir'], kind='begin', kind2='planned', begin_utc=utc(now_ns), reason=reason)
    return 'DOWNTIME BEGIN planned: %s at %s%s' % (reason, utc(now_ns), ('; replaces the open note: %s' % old['reason']) if old else '')


def load_settings(cfg):
    bad = sorted(set(cfg) - set(DEFAULTS))
    if bad:
        raise ValueError('SETTINGS ERROR unknown keys %s' % bad)
    s = dict(DEFAULTS); s.update(cfg)
    for k in ('feed_root', 'roster_csv', 'state_dir'):
        if not s[k]:
            raise ValueError('SETTINGS ERROR %s missing' % k)
    env = dict(s['env'] or {})
    bad = sorted(set(env) - set(ENV_ALLOWED))
    miss = [k for k in ENV_REQUIRED if not env.get(k)]
    if bad or miss:
        raise ValueError('SETTINGS ERROR env: unknown %s, missing %s (LAB1 MUST 16:13:03Z: %s)' % (bad, miss, ', '.join(ENV_REQUIRED)))
    nodir = [k for k, v in sorted(env.items()) if not os.path.isdir(v)]
    if nodir:
        raise ValueError('SETTINGS ERROR env: not a folder %s' % ['%s=%s' % (k, env[k]) for k in nodir])
    os.environ.update(env)                                        # read later by the alarms, the PRICE rule, lab3, the feed; the child inherits
    if not s['feed_code']:
        s['feed_code'] = env['LIVELAYER_FEED_CODE']
    return s


def roster(path):
    """{coin: (usdt symbol, usdc symbol or None)} from a ROSTER csv (lines starting # skipped; columns coin, binance_symbol)"""
    out = {}
    for r in csv.DictReader(l for l in open(path) if not l.startswith('#')):
        sym = r.get('binance_symbol') or r['coin'] + 'USDT'
        out[r['coin']] = (sym, sym[:-4] + 'USDC' if sym.endswith('USDT') else None)
    return out


def day_str(ns):
    return datetime.datetime.fromtimestamp(ns // NS, datetime.timezone.utc).strftime('%Y%m%d')


def ram_now_mb():
    """(resident, footprint) of this process now, in MB (macOS proc_pid_rusage RUSAGE_INFO_V2: bytes 64 and 72); (-1, -1) elsewhere"""
    try:
        import ctypes
        lib = ctypes.CDLL('/usr/lib/libSystem.B.dylib'); buf = ctypes.create_string_buffer(256)
        if lib.proc_pid_rusage(os.getpid(), 2, buf) != 0:
            return -1.0, -1.0
        return int.from_bytes(buf.raw[64:72], 'little') / 2 ** 20, int.from_bytes(buf.raw[72:80], 'little') / 2 ** 20
    except Exception:
        return -1.0, -1.0


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2 ** 20 if sys.platform == 'darwin' else 2 ** 10)


class Transport(object):
    """appends the engine's new output rows as frames; lens = rows already written per (store, day, coin)"""

    def __init__(self, state_dir, now_ns, engine):
        d = os.path.join(state_dir, 'tx'); os.makedirs(d, exist_ok=True)
        self.path = os.path.join(d, 'tx_%d.bin' % now_ns); self.f = open(self.path, 'xb'); self.lens = {}; self.last_wall = now_ns
        self.mark(engine)

    def mark(self, engine):
        """every row the engine holds now counts as written (restored rows are in older files)"""
        o = engine.out
        for d, seg in o.px.items():
            for c, x in seg.items():
                self.lens[('px', d, c)] = len(x['j'])
        for d, seg in o.a1.items():
            for c, x in seg.items():
                self.lens[('a1', d, c)] = len(x['k'])
        for d, x in o.ml.items():
            self.lens[('ml', d)] = len(x['k'])

    def delta(self, engine):
        o = engine.out; px = []; a1 = []; ml = []
        for d, seg in o.px.items():
            for c, x in seg.items():
                n0 = self.lens.get(('px', d, c), 0); n = len(x['j'])
                for i in range(n0, n):
                    j = x['j'][i]; k = x['n'][i]
                    full = (j * 3, x['tl'][i], x['px'][i], k, x['buy'][i], x['sell'][i], x['hi'][i], x['lo'][i]) if k else None
                    px.append((c, j, j * EN.BIN_US, full, x['kn'][i], bool(x['st'][i])))
                self.lens[('px', d, c)] = n
        for d, seg in o.a1.items():
            for c, x in seg.items():
                n0 = self.lens.get(('a1', d, c), 0); n = len(x['k'])
                for i in range(n0, n):
                    s01 = x['s01'][i]; s02 = x['s02'][i]
                    a1.append((c, x['k'][i], x['k'][i] * 5 * US, None if s01 != s01 else s01, None if s02 != s02 else s02, x['kn'][i],
                               bool(x['st'][i]), EN.OUT.REASONS[x['why'][i]], bool(x['cst'][i])))
                self.lens[('a1', d, c)] = n
        for d, x in o.ml.items():
            n0 = self.lens.get(('ml', d), 0); n = len(x['k'])
            for i in range(n0, n):
                ml.append(('trade' if x['s'][i] == 0 else 'liq', x['k'][i], x['a'][i], x['cl'][i], x['kn'][i], bool(x['st'][i]), x['n'][i]))
            self.lens[('ml', d)] = n
        return dict(px=px, a1=a1, ml=ml)                      # engine v7 checkpoints its LATE rows itself

    def write(self, engine, now_ns):
        b = pickle.dumps(self.delta(engine), protocol=4)
        self.f.write(len(b).to_bytes(8, 'little')); self.f.write(b); self.f.flush(); os.fsync(self.f.fileno())
        self.last_wall = now_ns
        return (self.path, self.f.tell(), now_ns)

    def close(self):
        self.f.close()


def replay_tx(files, engine):
    """re-add every frame of the listed files, each up to its recorded offset, in order; returns rows re-added"""
    n = 0
    for path, off, _ in files:
        with open(path, 'rb') as f:
            while f.tell() < off:
                k = int.from_bytes(f.read(8), 'little'); fr = pickle.loads(f.read(k))
                for r in fr['px']:
                    engine.out.add_px(*r)
                for r in fr['a1']:
                    engine.out.add_a1(*r)
                for r in fr['ml']:
                    engine.out.add_ml(*r)
                n += len(fr['px']) + len(fr['a1']) + len(fr['ml'])
    return n


class Shadow(object):
    def __init__(self, settings, now_ns, log=print):
        self.s = load_settings(settings); self.log = log
        self.roster = roster(self.s['roster_csv']); self.coins = sorted(self.roster)
        os.makedirs(self.s['state_dir'], exist_ok=True)
        self.slots = [os.path.join(self.s['state_dir'], 'shadow_ckpt_%s.pkl' % x) for x in 'AB']; self.slot_i = 0
        self.tw = []; self.tdelay = 0; self.tck = 0.0                 # v4: step timing for the status line
        self.sealed = set(); self.last_ckpt = now_ns; self.last_status = now_ns; self.start_kind = 'COLD'; self.child = None; self.seal_state = {}
        ecfg = dict(coins=list(self.coins), start_us=now_ns // 1000, w_us={'trade': self.s['w_default_us'], 'liq': self.s['w_default_us']},
                    spill_dir=self.s['spill_dir'])
        if self.s['a1_roster_dir']:
            ecfg['a1_roster'] = self.s['a1_roster_dir']        # A1, A01, A02 on roster(D) only (LAB1 14:25:07Z (1))
        ecfg.update(self.s['engine'] or {})
        self.ecfg = ecfg
        self.dt_note = dt_open(self.s['state_dir'])
        last = self._last_alive()
        gap = self.s['planned_max_gap_s'] if (self.dt_note is not None and not self.dt_note.get('bad')) else None
        warm = self._newest_slot(now_ns, gap)
        if warm is not None:
            st, path = warm
            self.engine = EN.Engine(dict(ecfg, start_us=st['engine_now_us']))
            self.engine.restore(st['engine'])
            self.engine.cfg['spill_dir'] = self.s['spill_dir']; self.engine.mstore.spill = self.s['spill_dir']   # v10: the settings' folder wins
            n_sp = self._adopt_spilled()                                   # v12: an hour already on disk is never written again
            self.fol = FD.Follower(self.s['feed_root'], self.roster, st['follower']['start_ns'], feed_code=self.s['feed_code'],
                                   w_default_us=self.s['w_default_us'], batch_s=self.s['batch_s'], match_wait_s=self.s['match_wait_s'])
            for k, v in st['follower'].items():
                setattr(self.fol, k, v)
            self.sealed = set(st['sealed']); self.slot_i = 1 - st['slot']
            self.tx_files = list(st['tx_files']); n_tx = replay_tx(self.tx_files, self.engine)
            for d in sorted(self.sealed):
                self.engine.release_sealed(d)
            self.start_kind = 'WARM from %s (%.1f s old; %d values re-added from %d transport files)' % (
                os.path.basename(path), (now_ns - st['wall_ns']) / NS, n_tx, len(self.tx_files))
            if (now_ns - st['wall_ns']) > self.s['max_gap_s'] * NS:
                self.start_kind += '; past max_gap_s by a planned stop (planned_max_gap_s %d)' % self.s['planned_max_gap_s']
            if n_sp:
                self.start_kind += '; %d spilled hours adopted from disk' % n_sp
        else:
            self.engine = EN.Engine(ecfg); self.tx_files = []
            self.fol = FD.Follower(self.s['feed_root'], self.roster, now_ns, feed_code=self.s['feed_code'], w_default_us=self.s['w_default_us'],
                                   batch_s=self.s['batch_s'], match_wait_s=self.s['match_wait_s'])
            wd = os.path.join(self.s['state_dir'], 'warm_up'); os.makedirs(wd, exist_ok=True)
            with open(os.path.join(wd, 'warm_up_%d.json' % now_ns), 'x') as fw:
                json.dump(dict(kind='COLD', start_ns=now_ns, day=day_str(now_ns), coins=self.coins,
                               note='no D-1 minute counts (no THIN_FEED on this day), A01 no bar for 6 h: excluded from the ties'), fw)
        sw = RS.apply(self.engine, self.s['a1_roster_switch'])          # v8: after a COLD start or a WARM restore
        if sw:
            self.start_kind += '; ' + sw
        self.tx = Transport(self.s['state_dir'], now_ns, self.engine)
        self.paper = None; self.pp_n = len(getattr(self.engine, '_fired', [])); self.paper_note = 'off'
        if self.s['paper']:
            self._paper_start(warm[0] if warm is not None else None)
        e = self.engine
        self.start_kind += '; PAPER ' + self.paper_note
        self.start_kind += '; IND ' + ('on (producer pinned %s)' % __import__('livelayer_v1_ind_v2').PRODUCER_SHA16 if e.ind is not None else
                                       ('REFUSED: %s' % e.ind_refused if e.ind_refused else 'off'))
        self.log('SHADOW START %s: %s coins %d, feed %s, out %s' % (VERSION, self.start_kind, len(self.coins), self.s['feed_root'], self.s['out_root']))
        self.downtime_line = self._downtime_end(now_ns, last)              # v14: right after the start line
        self.log(self.downtime_line)

    # ------------------------------------------------------------------ checkpoint
    def _paper_start(self, st):
        """v16: the paper block from the settings (cards and costs by sha16), its state from the slot on a WARM start; any refusal: off, named"""
        if PAPER_DIR not in sys.path:
            sys.path.insert(0, PAPER_DIR)
        try:
            import livelayer_v1_paper_v2 as PP, livelayer_v1_paper_view_v1 as PV
            ps = self.s['paper']; cards = []
            sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
            if sha(ps['costs']) != ps.get('costs_sha16'):
                raise PP.Refused('REFUSED paper: costs %s sha16 %s, named %s' % (ps['costs'], sha(ps['costs']), ps.get('costs_sha16')))
            for c in ps['cards']:
                got = sha(c['path'])
                if got != c['sha16']:
                    raise PP.Refused('REFUSED paper: card %s sha16 %s, named %s' % (c['path'], got, c['sha16']))
                PP.check_law(c['path'])                                        # LAB1 MUST 08:11:30Z: a card runs inside the live process
                spec = importlib.util.spec_from_file_location('paper_card_%s' % got, c['path'])
                m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
                cards.append(dict(m.CARD, sha16=got))
            self.paper = PP.Paper(cards, ps['ledger_dir'], costs=ps['costs'], planted=bool(ps.get('planted')))
            self.paper_view = PV.EngineView(self.engine)
            if st is not None and st.get('paper'):
                self.paper.load(st['paper']); self.pp_n = st.get('pp_n', self.pp_n)
            self.paper_note = 'on (%d cards%s)' % (len(cards), ', planted' if ps.get('planted') else '')
        except Exception as x:                                             # a refusal never stops the live layer
            self.paper = None; self.paper_note = 'REFUSED: %s' % str(x)[:160]

    def _last_alive(self):
        """the newest checkpoint slot's file time (the last sign of life; read from the file system, no unpickle), or None"""
        best = None
        for p in self.slots:
            try:
                w = os.stat(p).st_mtime_ns
            except OSError:
                continue
            if best is None or w > best:
                best = w
        return best

    def _downtime_end(self, now_ns, last):
        """v14: the start's downtime row and line (planned, unplanned, short or unknown)"""
        sd = self.s['state_dir']; note = self.dt_note
        down = None if last is None else max(0, (now_ns - last) // NS)
        if note is not None:
            kind2 = 'planned'; reason = note['reason']
            src = os.path.join(dt_dir(sd), 'OPEN.json'); cd = os.path.join(dt_dir(sd), 'closed'); os.makedirs(cd, exist_ok=True)
            dst = os.path.join(cd, 'OPEN_%d_closed_%d.json' % (int(note.get('begin_ns') or 0), now_ns))
            if os.path.isfile(src) and not os.path.exists(dst):
                os.replace(src, dst)                                       # moved, never removed: the note stays readable
        elif last is None:
            kind2 = 'unknown'; reason = 'no checkpoint (a first start or a lost state)'
        elif down > self.s['max_gap_s']:
            kind2 = 'unplanned'; reason = 'no planned-stop note'
        else:
            kind2 = 'short'; reason = 'no planned-stop note'
        dt_row(sd, kind='end', kind2=kind2, begin_utc=utc(last), end_utc=utc(now_ns), down_s='' if down is None else down, reason=reason,
               start=self.start_kind[:120])
        if kind2 == 'planned':
            return 'DOWNTIME END planned: %s; down %s s (last checkpoint %s, start %s, %s)' % (reason, down, utc(last), utc(now_ns), self.start_kind[:4])
        if kind2 == 'unknown':
            return 'DOWNTIME END unknown: no checkpoint (start %s, %s)' % (utc(now_ns), self.start_kind[:4])
        return 'DOWNTIME END %s: down %s s (last checkpoint %s, start %s, %s)' % (kind2, down, utc(last), utc(now_ns), self.start_kind[:4])

    def _newest_slot(self, now_ns, planned_gap_s=None):
        best = None
        lim = self.s['max_gap_s'] if planned_gap_s is None else max(self.s['max_gap_s'], planned_gap_s)
        for i, p in enumerate(self.slots):
            try:
                with open(p, 'rb') as f:
                    st = pickle.load(f)
            except (OSError, EOFError, pickle.UnpicklingError, AttributeError, ValueError):
                continue
            if st.get('version') not in SLOTS_OK or now_ns - st['wall_ns'] > lim * NS or now_ns < st['wall_ns']:
                continue
            if best is None or st['wall_ns'] > best[0]['wall_ns']:
                best = (st, p)
        return best

    def checkpoint(self, now_ns, sync=True):
        t0 = time.perf_counter()
        try:
            return self._checkpoint(now_ns, sync)
        finally:
            self.tck = max(self.tck, time.perf_counter() - t0)

    def _adopt_spilled(self):
        """v12: after a WARM restore, each held metric hour whose spill file is already on disk is taken as spilled, never rewritten"""
        ms = self.engine.mstore; n = 0
        if not ms.spill:
            return 0
        for h in sorted(ms.hours):
            p = os.path.join(ms.spill, 'METRICS_ALARMS_%d.npz' % h)
            if os.path.exists(p):
                if EN.OUT.spill_loads(p):                                    # v13: whole: adopted, the RAM hour dropped
                    del ms.hours[h]
                    if (h, p) not in ms.spilled:
                        ms.spilled.append((h, p))
                    n += 1
                else:                                                        # v13: cut: moved aside (kept), the RAM hour spilled again
                    d = os.path.join(ms.spill, '_aside'); os.makedirs(d, exist_ok=True)
                    q = os.path.join(d, '%s.cut_%s' % (os.path.basename(p), time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())))
                    os.replace(p, q); self.log('SPILL FILE CUT moved aside: %s (hour %d spilled again from RAM)' % (q, h))
        return n

    def _reap(self, block=False):
        """v11: collect a finished checkpoint child (or wait for it when block); -> True when none is running"""
        pid = getattr(self, 'ck_pid', None)
        if pid is None:
            return True
        got, status = os.waitpid(pid, 0 if block else os.WNOHANG)
        if got == 0:
            return False
        rc = os.waitstatus_to_exitcode(status); self.ck_pid = None
        if rc == 0:
            self.ck_n['ok'] += 1
        else:
            self.ck_n['failed'] += 1; self.log('CHECKPOINT CHILD FAILED rc %s (slot %s kept as it was)' % (rc, self.ck_slot))
        return True

    def _checkpoint(self, now_ns, sync=True):
        if not hasattr(self, 'ck_n'):
            self.ck_n = dict(ok=0, skipped=0, failed=0); self.ck_pid = None
        fork = self.s['ckpt_fork'] and not sync and hasattr(os, 'fork')
        if fork and not self._reap():
            self.ck_n['skipped'] += 1; self.last_ckpt = now_ns          # the older slot stays; try again next minute
            return None
        if not fork:
            self._reap(block=True)                                       # never two writers of the slots
        cur = self.tx.write(self.engine, now_ns)
        self.tx_files = [x for x in self.tx_files if x[0] != cur[0]] + [cur]
        p = self.slots[self.slot_i]
        if fork:
            pid = os.fork()
            if pid == 0:                                                 # the child: a frozen copy (copy on write), pickle, write, leave
                try:
                    self._write_slot(now_ns, p)
                    os._exit(0)
                except BaseException:
                    os._exit(3)
            self.ck_pid = pid; self.ck_slot = os.path.basename(p)
            self.slot_i = 1 - self.slot_i; self.last_ckpt = now_ns
            return p
        self._write_slot(now_ns, p)
        self.slot_i = 1 - self.slot_i; self.last_ckpt = now_ns
        return p

    def _write_slot(self, now_ns, p):
        for parts in self.fol.parts.values():
            for part in parts:
                part.state['schema'] = None                       # read again from byte 0 after a restart (feed_v2_read.new_state)
        fstate = {k: v for k, v in self.fol.__dict__.items() if k not in ('RD', 'BL')}
        st = dict(version=VERSION, wall_ns=now_ns, engine_now_us=self.engine.now, engine=self.engine.checkpoint(), follower=fstate,
                  sealed=sorted(self.sealed), slot=self.slot_i, tx_files=list(self.tx_files),
                  paper=self.paper.state() if getattr(self, 'paper', None) is not None else None, pp_n=getattr(self, 'pp_n', 0))
        with open(p + '.tmp', 'wb') as f:
            pickle.dump(st, f, protocol=4); f.flush(); os.fsync(f.fileno())
        os.replace(p + '.tmp', p)

    # ------------------------------------------------------------------ one step
    def step(self, now_ns):
        t0 = time.perf_counter()
        got = self._step(now_ns)
        dt = time.perf_counter() - t0
        self.tw.append(dt); self.tdelay = max(self.tdelay, time.time_ns() - now_ns)
        return got

    def _step(self, now_ns):
        e = self.engine; f = self.fol
        got = f.poll(now_ns)
        for c, t0, t1, a, b in f.take_gaps():
            e.gap(c, t0, t1)
        for s in ('trade', 'liq'):
            w = max(int(self.s['w_floor_us']), f.w_for(s, now_ns))           # v9: LAB1 19:25:14Z, never under the floor
            e.w[s] = min(int(self.s['w_cap_us']), w) if self.s['w_cap_us'] else w   # v10: LAB1 22:24:52Z, never over the cap
        for s in ('trade', 'liq'):
            rows, wm = got[s]
            e.feed(s, rows, wm if wm is not None else e.start)
            if s == 'trade' and self.paper is not None:
                for r in rows:
                    self.paper.on_trade(r['coin'], r['t_ex_us'], r['px'])            # v16: the same rows the engine reads
        e.advance(now_ns // 1000)
        if self.paper is not None:                                          # v16: the fires drained since the last step
            fired = getattr(e, '_fired', [])
            new = fired[self.pp_n:]; self.pp_n = len(fired)
            self.paper.step(now_ns // 1000, new, self.paper_view)
        # day end: seal the day before once its seal time passed
        d_prev = day_str(now_ns - DAY_NS); d0_today = (now_ns // DAY_NS) * DAY_NS
        if now_ns >= d0_today + self.s['seal_at_s'] * NS and d_prev not in self.sealed and e.start < d0_today // 1000:
            self.checkpoint(now_ns)
            snap = self._snapshot(d_prev, now_ns)
            e.release_sealed(d_prev); self.sealed.add(d_prev)
            self.pp_n = len(getattr(e, '_fired', []))                        # v16: every fire left was handed to paper before the release
            self.tx.close(); self.tx = Transport(self.s['state_dir'], now_ns + 1, e)    # rotate the transport
            keep_from = d0_today - 3600 * NS                                   # X's last hour: A1's seal of X+1 reads it
            self.tx_files = [x for x in self.tx_files if x[2] >= keep_from]
            self.seal_state[d_prev] = dict(snap=snap, tries=0, state='START')
            self._start_child(d_prev)
        self._check_child()
        if getattr(self, 'ck_pid', None) is not None:
            self._reap()
        if now_ns - self.last_ckpt >= self.s['ckpt_s'] * NS:
            self.checkpoint(now_ns, sync=False)                            # v11: forked, the loop never waits
        if now_ns - self.last_status >= self.s['status_s'] * NS:
            self.status(now_ns)
        return got

    def _timing(self):
        t = sorted(self.tw); n = len(t)
        ck = getattr(self, 'ck_n', dict(ok=0, skipped=0, failed=0))
        txt = 'steps %d, compute p99 %.3f s max %.3f s, over 1 s %d, delay max %.3f s, checkpoint max %.3f s; ckpt children ok %d skipped %d failed %d' % (
            n, t[min(n - 1, int(.99 * n))] if n else 0, t[-1] if n else 0, sum(1 for x in t if x > 1.0), self.tdelay / NS, self.tck,
            ck['ok'], ck['skipped'], ck['failed'])
        self.tw = []; self.tdelay = 0; self.tck = 0.0
        return txt


    # ------------------------------------------------------------------ the day's seal, in a child process (LAB1 15:30:27Z: never in the loop)
    def _snapshot(self, day, now_ns):
        d = os.path.join(self.s['state_dir'], 'seal'); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, 'seal_%s.pkl' % day)
        st = dict(version=VERSION, day=day, wall_ns=now_ns, ecfg=self.ecfg, engine_now_us=self.engine.now, engine=self.engine.checkpoint(),
                  tx_files=list(self.tx_files), sealed=sorted(self.sealed))
        with open(p + '.tmp', 'wb') as f:
            pickle.dump(st, f, protocol=4); f.flush(); os.fsync(f.fileno())
        os.replace(p + '.tmp', p)
        return p

    def _start_child(self, day):
        ss = self.seal_state[day]; ss['tries'] += 1
        d = os.path.join(self.s['state_dir'], 'seal'); os.makedirs(d, exist_ok=True)
        log = os.path.join(d, 'seal_%s.try%d.log' % (day, ss['tries']))
        cmd = ['nice', '-n', str(self.s['seal_nice']), self.s['python'] or sys.executable, '-B', os.path.abspath(__file__),
               '--seal', ss['snap'], '--day', day, '--out', self.s['out_root']]
        ss['log'] = log; ss['proc'] = subprocess.Popen(cmd, stdout=open(log, 'x'), stderr=subprocess.STDOUT, cwd=HERE)
        ss['state'] = 'RUNNING'
        self.log('SEAL CHILD %s try %d started: pid %d, log %s' % (day, ss['tries'], ss['proc'].pid, log))

    def _check_child(self):
        for day, ss in sorted(self.seal_state.items()):
            if ss['state'] != 'RUNNING':
                continue
            rc = ss['proc'].poll()
            if rc is None:
                continue
            txt = open(ss['log']).read()
            if rc == 0 and 'SEALED %s' % day in txt:
                ss['state'] = 'SEALED'
                self.log([l for l in txt.splitlines() if l.startswith('SEALED')][-1])
            elif ss['tries'] < 2:
                self.log('SEAL CHILD %s try %d rc %s: retry from the same snapshot' % (day, ss['tries'], rc)); self._start_child(day)
            else:
                ss['state'] = 'FAILED'; self.log('SEAL FAILED %s after %d tries (rc %s): %s' % (day, ss['tries'], rc, txt[-300:].replace('\n', ' | ')))

    def wait_seals(self, timeout_s=600):
        """tests and run_s: wait for running seal children"""
        for day, ss in self.seal_state.items():
            if ss['state'] == 'RUNNING':
                ss['proc'].wait(timeout_s)
        self._check_child()

    def status(self, now_ns):
        f = self.fol; e = self.engine; c = f.counts
        lag = {s: (None if f.wm_ns[s] is None else round((now_ns - f.wm_ns[s]) / NS, 2)) for s in f.streams}
        self.log('STATUS %s rows trade %d liq %d; wm lag s %s; w us %s; holes %d, gap bins stale %d, after close %d; late rows %d; RAM now %.0f MB footprint %.0f MB, peak %.0f MB' % (
            datetime.datetime.fromtimestamp(now_ns // NS, datetime.timezone.utc).strftime('%H:%M:%SZ'), c['trade']['rows'], c['liq']['rows'], lag,
            dict(e.w), c['trade']['holes'], e.counts['gap_bins_stale'], e.counts['gap_after_close'], e.counts['late_rows'], *ram_now_mb(), rss_mb())
            + '; behind wm %s; marks %s; seals %s; start %s' % ({s: c[s].get('late_behind_wm', 0) for s in c}, self.fol.mcount,
                                                               {d: x['state'] for d, x in self.seal_state.items()}, self.start_kind[:4])
            + '; ' + self._timing())
        self.last_status = now_ns
        fp = ram_now_mb()[1]
        if fp > self.s['ram_alarm_mb']:
            self.log('ALARM RAM %.0f MB > %d MB (footprint, LAB1 MUST 17:11:25Z)' % (fp, self.s['ram_alarm_mb']))

    def run(self, clock_ns=time.time_ns, sleep=time.sleep):
        t_start = clock_ns()
        while True:
            now = clock_ns()
            self.step(now)
            if self.s['run_s'] is not None and now - t_start >= self.s['run_s'] * NS:
                self.checkpoint(now); self.wait_seals(); self.status(now); self.log('down: run_s %s' % self.s['run_s']); return 0
            sleep(max(0.0, self.s['poll_s'] - (clock_ns() - now) / NS))


def seal_child(snap, day, out):
    """the child: the engine rebuilt from the seal snapshot and the transport, day sealed by lab3.write (engine v7's seal)"""
    t = time.time(); st = pickle.load(open(snap, 'rb'))
    if st['version'] != VERSION or st['day'] != day:
        print('SEAL REFUSED: snapshot %s is %s day %s' % (snap, st['version'], st['day'])); return 3
    e = EN.Engine(dict(st['ecfg'], start_us=st['engine_now_us'])); e.restore(st['engine'])
    n = replay_tx(st['tx_files'], e)
    for d in st['sealed']:
        e.release_sealed(d)
    sh = e.seal(day, out)
    print('SEALED %s into %s: %s (%.1f s, %d values from %d transport files)' % (
        day, out, ', '.join('%s %s' % kv for kv in sorted(sh.items())), time.time() - t, n, len(st['tx_files'])))
    return 0


def main(argv):
    if len(argv) == 7 and argv[1] == '--seal' and argv[3] == '--day' and argv[5] == '--out':
        return seal_child(argv[2], argv[4], argv[6])
    if len(argv) == 6 and argv[1] == '--downtime' and argv[2] == '--settings' and argv[4] == '--reason':
        try:
            print(downtime_begin(json.load(open(argv[3])), argv[5], time.time_ns())); return 0
        except ValueError as ex:
            print(str(ex)); return 2
    if len(argv) != 3 or argv[1] != '--settings':
        print('USE: python3 -B livelayer_v1_shadow_v16.py --settings <settings.json> | --seal <snapshot> --day D --out <root> | '
              '--downtime --settings <settings.json> --reason "<text>"'); return 2
    try:
        s = json.load(open(argv[2]))
        sh = Shadow(s, time.time_ns(), log=lambda m: print(m, flush=True))
    except ValueError as ex:
        print(str(ex)); return 2
    return sh.run()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
