#!/usr/bin/env python3
"""copies_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; DESIGN_live_layer_V1_2 s2 'V1.2 also moves the other 10 chain files into
code/ as copies whose only changed lines are path lines'): THE ONE TABLE of the V1.2 copies in code/ (and of the test moved to tests/ll/)
and of every text changed in them, each change with its reason. It builds them and it is the guard S08 checks them by (tests/ll/test_structure_v1.py): a copy in code/ must
be its tree/ source with exactly these texts replaced (each old text found exactly once in the source), byte for byte.
The sources are the V1.1 release's files (RELEASE_LIVE_LIVE_LAYER_V1_1.json, sha16 named below): a source that is not that file refuses.
V1.3 refactors the blocks (a1_v3, alarms_v4, ind_v2, flow_v1, band_v1) and V1.4 the engine, seal, out_v3 and the entry where they sit;
each row then leaves this table.
USE: python3 -B copies_v1.py --check [home]    exit 0 = every copy is its source with only the listed changes
     python3 -B copies_v1.py --build [home]    writes the missing copies into code/ (never over a file; a different one refuses)"""
import hashlib
import os
import sys

HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LL = 'tree/team/LIVELAYER/'
IMP_PATHS = 'V1.2: the path default from its one place, ll_l1_paths (DESIGN R4); env first, as before'

# (destination relative to the home, source in the home, source sha16 in RELEASE_LIVE_LIVE_LAYER_V1_1.json, [(old, new, reason)])
COPIES = [
    ('code/livelayer_v1_shadow_v18.py', LL + 'code/livelayer_v1_shadow_v18.py', 'd7d45202b756f18d', [
        ('        self.log(self.downtime_line)\n',
         "        self.log(self.downtime_line)\n        self.export = None                                                 # V1.3: the live export, off unless the settings name a folder\n        if self.s['export_dir']:\n            import ll_l4_export as XP\n            self.export = XP.Exporter(self.s['export_dir']); self.export.mark(self.engine)\n            dr = self.engine.alarms.drain\n            def drain_tee():\n                f, m = dr(); self.export.sink(f, m)\n                return f, m\n            self.engine.alarms.drain = drain_tee\n",
         'V1.3: the live export, off unless export_dir is set '),
        ('        e.advance(now_ns // 1000)\n',
         '        e.advance(now_ns // 1000)\n        if self.export is not None:\n            self.export.step(e, now_ns // 1000)                            # V1.3: never waits; a failed write is counted (ll_l4_export)\n'
         '        if e.bands is not None and getattr(e.bands, \'events\', None):       # V1.4: the band table child\'s lines (started, in use, FAILED)\n'
         '            for x in e.bands.events:\n                self.log(x)\n            del e.bands.events[:]\n'
         '        hr = FD.hour_of_ns(now_ns - 3600 * NS)                             # V1.4 (F8): once an hour, the follower\'s hours before the last whole one\n'
         '        if hr != getattr(self, \'_freed_before\', None):                    # freed (its w histograms and done parts), never one it may still read\n'
         '            self._freed_before = hr; f.release_hours_before(min([hr] + list(f.hour.values())))\n',
         'V1.3: the live export step'),
        ('import livelayer_v1_roster_switch_v1 as RS\n',
         'import ll_l3_roster as RS\nimport ll_l1_inputs as INP   # V1.4: the input kinds (V4-R1)\n',
         'the A1 roster switch moved to ll_l3_roster (verbatim)'),
        ("DEFAULTS = dict(feed_root=None, roster_csv=None, out_root='${HOME_DIR}/volat_store/lab_days_live', state_dir=None, spill_dir=None,\n"
         "                poll_s=0.25, ckpt_s=60, max_gap_s=120, seal_at_s=300, status_s=60, run_s=None, w_default_us=250_000, feed_code=None,\n"
         "                a1_roster_dir=None, batch_s=0.1, match_wait_s=10.0, python=None, seal_nice=10, engine={}, env={}, ram_alarm_mb=2048, a1_roster_switch=None, w_floor_us=0, w_cap_us=0, ckpt_fork=True, planned_max_gap_s=7200)\n"
         "ENV_REQUIRED = ('LIVELAYER_C22', 'LIVELAYER_SCOUT_ALARMS', 'LIVELAYER_LAB3', 'LIVELAYER_FEED_CODE')   # LAB1 MUST 16:13:03Z\n"
         "ENV_ALLOWED = ENV_REQUIRED + ('LIVELAYER_E_PX2',)\n",
         'from ll_l1_settings import load_settings, roster   # V1.2: DEFAULTS, ENV_REQUIRED, ENV_ALLOWED, load_settings, roster moved to ll_l1_settings\n',
         'the settings moved to ll_l1_settings (verbatim); the two names this module calls are imported'),
        ("def load_settings(cfg):\n"
         "    bad = sorted(set(cfg) - set(DEFAULTS))\n"
         "    if bad:\n"
         "        raise ValueError('SETTINGS ERROR unknown keys %s' % bad)\n"
         "    s = dict(DEFAULTS); s.update(cfg)\n"
         "    for k in ('feed_root', 'roster_csv', 'state_dir'):\n"
         "        if not s[k]:\n"
         "            raise ValueError('SETTINGS ERROR %s missing' % k)\n"
         "    env = dict(s['env'] or {})\n"
         "    bad = sorted(set(env) - set(ENV_ALLOWED))\n"
         "    miss = [k for k in ENV_REQUIRED if not env.get(k)]\n"
         "    if bad or miss:\n"
         "        raise ValueError('SETTINGS ERROR env: unknown %s, missing %s (LAB1 MUST 16:13:03Z: %s)' % (bad, miss, ', '.join(ENV_REQUIRED)))\n"
         "    nodir = [k for k, v in sorted(env.items()) if not os.path.isdir(v)]\n"
         "    if nodir:\n"
         "        raise ValueError('SETTINGS ERROR env: not a folder %s' % ['%s=%s' % (k, env[k]) for k in nodir])\n"
         "    os.environ.update(env)                                        # read later by the alarms, the PRICE rule, lab3, the feed; the child inherits\n"
         "    if not s['feed_code']:\n"
         "        s['feed_code'] = env['LIVELAYER_FEED_CODE']\n"
         "    return s\n"
         "\n"
         "\n"
         "def roster(path):\n"
         "    \"\"\"{coin: (usdt symbol, usdc symbol or None)} from a ROSTER csv (lines starting # skipped; columns coin, binance_symbol)\"\"\"\n"
         "    out = {}\n"
         "    for r in csv.DictReader(l for l in open(path) if not l.startswith('#')):\n"
         "        sym = r.get('binance_symbol') or r['coin'] + 'USDT'\n"
         "        out[r['coin']] = (sym, sym[:-4] + 'USDC' if sym.endswith('USDT') else None)\n"
         "    return out\n"
         "\n"
         "\n",
         '',
         'load_settings and roster moved to ll_l1_settings (verbatim)'),
        ('        self.s = load_settings(settings); self.log = log\n',
         '        self.s = load_settings(settings); self.log = log\n        self.inputs = INP.check(self.s)                                    # V1.4: an OUTSIDE input refuses the start, before any read (ll_l1_inputs)\n',
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the input kinds checked at the start (V4-R1)'),
        ("        ecfg.update(self.s['engine'] or {})\n        self.ecfg = ecfg\n",
         "        ecfg.update(self.s['engine'] or {})\n        if ecfg.get('bands'):                                              # V1.4: the bands on the own day store and the release seed\n            ecfg.setdefault('bands_root', self.s['out_root']); ecfg.setdefault('bands_seed', self.s['bands_seed'])\n            INP.check(dict(self.s, engine=ecfg))\n        self.ecfg = ecfg\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the own bands root (= out_root) and the seed, checked'),
        ("            self.engine.cfg['spill_dir'] = self.s['spill_dir']; self.engine.mstore.spill = self.s['spill_dir']   # v10: the settings' folder wins\n",
         "            self.engine.cfg['spill_dir'] = self.s['spill_dir']; self.engine.mstore.spill = self.s['spill_dir']   # v10: the settings' folder wins\n            ro = self.engine.a1.roster                                     # V1.4: the settings' (RELEASE) A1 roster folder wins over the slot's\n            if self.s['a1_roster_dir'] and ro.coins_ref is None and ro.planted is None:\n                ro.folder = self.engine.cfg['a1_roster'] = self.s['a1_roster_dir']\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): a V1_3_6 slot carries the WDBLACK roster folder (V4-R4)'),
        ('        self.last_status = now_ns\n        fp = ram_now_mb()[1]\n',
         "        self.last_status = now_ns\n        b = e.bands; td = b.loaded() if b is not None else None            # V1.4: the band table in use, and its alarm after 03:00Z (V4-R9)\n        if b is not None or e.cfg.get('bands'):\n            inf = getattr(b, 'info', None) or {}\n            self.log('BANDS %s' % ('REFUSED: %s' % e.bands_refused if b is None else 'table %s own %s seed %s (seed day %s)' % (\n                td or 'seed', ','.join(inf.get('own') or ()) or '-', ','.join(sorted({m.split('.')[0] for m in inf.get('seed') or ()})) or '-', getattr(b, 'seed_day', '-'))))\n            d1 = int(day_str(now_ns - DAY_NS))\n            if (now_ns % DAY_NS) >= 3 * 3600 * NS and (td is None or int(td) < d1):\n                self.log('ALARM BANDS table %s older than %d after 03:00Z (the owner: bands the only values stale, a few hours)' % (td or 'seed %s' % getattr(b, 'seed_day', '-'), d1))\n        fp = ram_now_mb()[1]\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the BANDS status line and its alarm'),
        ("            + '; ' + self._timing())\n",
         "            + '; ' + self._timing()\n"
         "            + '; band_table_day=%d' % (int((getattr(e.bands, 'info', None) or {}).get('table_day') or 0) if e.bands is not None else 0))   # V1.4: live_watch reads it (LIVE4 19:21Z)\n",
         'V1.4 (LIVE4 19:05Z, 19:21Z for live_watch): every STATUS line ends band_table_day=YYYYMMDD, the day of the band table in use (the seed\'s day for the seed alone; 0 when no bands)'),
        ('import ll_l1_inputs as INP   # V1.4: the input kinds (V4-R1)\n',
         "import ll_l1_inputs as INP   # V1.4: the input kinds (V4-R1)\nfrom ll_l2_pins import load_kit   # V1.4.1 (R1 A10): the shared live kit, vendored and pinned\nCH = load_kit('lk_l4_child')\n",
         "V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the live kit's child (lk_l4_child.SpawnTask) for the seal child"),
        ('    def __init__(self, settings, now_ns, log=print):\n        self.s = load_settings(settings); self.log = log\n        self.inputs = INP.check(self.s)',
         '    def __init__(self, settings, now_ns, log=print, strict=True):\n        self.s = load_settings(settings); self.log = log; self.strict = strict   # V1.4.1 (R1 A1c): strict unless a planted test world opts out by name\n        self.inputs = INP.check(self.s, strict=strict)',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1c): the start guard is strict by default (empty root lists refused); only a test passes strict=False'),
        ('            INP.check(dict(self.s, engine=ecfg))\n',
         '            INP.check(dict(self.s, engine=ecfg), strict=self.strict)\n',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1c): the same strictness for the engine paths'),
        ("            if self.s['a1_roster_dir'] and ro.coins_ref is None and ro.planted is None:\n                ro.folder = self.engine.cfg['a1_roster'] = self.s['a1_roster_dir']\n",
         "            base = ro.old if isinstance(ro, RS.SwitchRoster) else ro          # V1.4.1 (R1 A8): a slot holding a SwitchRoster: its old roster takes the folder\n            if self.s['a1_roster_dir'] and getattr(base, 'coins_ref', None) is None and getattr(base, 'planted', None) is None:\n                base.folder = self.engine.cfg['a1_roster'] = self.s['a1_roster_dir']\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A8): a WARM start from a slot holding a SwitchRoster raised AttributeError'),
        ('    def _start_child(self, day):\n        ss = self.seal_state[day]; ss[\'tries\'] += 1\n        d = os.path.join(self.s[\'state_dir\'], \'seal\'); os.makedirs(d, exist_ok=True)\n        log = os.path.join(d, \'seal_%s.try%d.log\' % (day, ss[\'tries\']))\n        cmd = [\'nice\', \'-n\', str(self.s[\'seal_nice\']), self.s[\'python\'] or sys.executable, \'-B\', os.path.abspath(__file__),\n               \'--seal\', ss[\'snap\'], \'--day\', day, \'--out\', self.s[\'out_root\']]\n        ss[\'log\'] = log; ss[\'proc\'] = subprocess.Popen(cmd, stdout=open(log, \'x\'), stderr=subprocess.STDOUT, cwd=HERE)\n        ss[\'state\'] = \'RUNNING\'\n        self.log(\'SEAL CHILD %s try %d started: pid %d, log %s\' % (day, ss[\'tries\'], ss[\'proc\'].pid, log))\n\n    def _check_child(self):\n        for day, ss in sorted(self.seal_state.items()):\n            if ss[\'state\'] != \'RUNNING\':\n                continue\n            rc = ss[\'proc\'].poll()\n            if rc is None:\n                continue\n            txt = open(ss[\'log\']).read()\n            if rc == 0 and \'SEALED %s\' % day in txt:\n                ss[\'state\'] = \'SEALED\'\n                self.log([l for l in txt.splitlines() if l.startswith(\'SEALED\')][-1])\n            elif ss[\'tries\'] < 2:\n                self.log(\'SEAL CHILD %s try %d rc %s: retry from the same snapshot\' % (day, ss[\'tries\'], rc)); self._start_child(day)\n            else:\n                ss[\'state\'] = \'FAILED\'; self.log(\'SEAL FAILED %s after %d tries (rc %s): %s\' % (day, ss[\'tries\'], rc, txt[-300:].replace(\'\\n\', \' | \')))\n\n    def wait_seals(self, timeout_s=600):\n        """tests and run_s: wait for running seal children"""\n        for day, ss in self.seal_state.items():\n            if ss[\'state\'] == \'RUNNING\':\n                ss[\'proc\'].wait(timeout_s)\n        self._check_child()\n\n',
         '    def _start_child(self, day):\n        ss = self.seal_state[day]                                          # V1.4.1 (R1 A10): the seal child is the live kit\'s SpawnTask (lk_l4_child)\n        if ss.get(\'task\') is None:\n            d = os.path.join(self.s[\'state_dir\'], \'seal\'); os.makedirs(d, exist_ok=True)\n            cmd = [self.s[\'python\'] or sys.executable, \'-B\', os.path.abspath(__file__), \'--seal\', ss[\'snap\'], \'--day\', day, \'--out\', self.s[\'out_root\']]\n            ss[\'task\'] = CH.SpawnTask(day, cmd, d, word=\'SEAL\', ok_text=\'SEALED\', tries_max=2, nice=self.s[\'seal_nice\'], cwd=HERE, log=self.log)\n        ss[\'task\'].start(); ss[\'tries\'] = ss[\'task\'].tries; ss[\'log\'] = ss[\'task\'].log\n        ss[\'state\'] = \'RUNNING\'\n\n    def _check_child(self):\n        for day, ss in sorted(self.seal_state.items()):\n            if ss[\'state\'] != \'RUNNING\':\n                continue\n            st = ss[\'task\'].check(); ss[\'tries\'] = ss[\'task\'].tries; ss[\'log\'] = ss[\'task\'].log   # never blocks; a retry and FAILED are the kit\'s\n            if st == \'OK\':\n                ss[\'state\'] = \'SEALED\'\n                txt = open(ss[\'log\'], errors=\'replace\').read() if ss[\'log\'] and os.path.exists(ss[\'log\']) else \'\'\n                self.log(([l for l in txt.splitlines() if l.startswith(\'SEALED\')] or [\'SEALED %s (up to date)\' % day])[-1])\n            elif st == \'FAILED\':\n                ss[\'state\'] = \'FAILED\'\n\n    def wait_seals(self, timeout_s=600):\n        """tests and run_s: wait for running seal children"""\n        for day, ss in self.seal_state.items():\n            if ss[\'state\'] == \'RUNNING\':\n                ss[\'task\'].wait(timeout_s)\n        self._check_child()\n\n',
         "V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): one child rule, the live kit's (SpawnTask: rc file, adoption, hung kill, one retry), instead of the shadow's own"),
        ("            + '; band_table_day=%d' % (int((getattr(e.bands, 'info', None) or {}).get('table_day') or 0) if e.bands is not None else 0))   # V1.4: live_watch reads it (LIVE4 19:21Z)\n",
         "            + '; band_newest_day=%d; band_table_day=%d' % ((e.bands.newest_day(), e.bands.oldest_day()) if e.bands is not None and hasattr(e.bands, 'oldest_day') else (0, 0)))   # V1.4.1 (R1 M2): the OLDEST day any banded metric uses (live_watch), the newest beside it\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 M2): band_table_day is the oldest data day used across the banded metrics, band_newest_day the newest'),
        ("getattr(b, 'seed_day', '-'))))\n",
         "getattr(b, 'seed_day', '-')) + '; carried %s; days oldest %d newest %d' % (','.join(sorted(inf.get('carried') or ())) or '-', b.oldest_day(), b.newest_day())))\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 M1, M2): the BANDS line names the carried metrics and the oldest and newest data day'),
        ("            d1 = int(day_str(now_ns - DAY_NS))\n            if (now_ns % DAY_NS) >= 3 * 3600 * NS and (td is None or int(td) < d1):\n                self.log('ALARM BANDS table %s older than %d after 03:00Z (the owner: bands the only values stale, a few hours)' % (td or 'seed %s' % getattr(b, 'seed_day', '-'), d1))\n",
         "            d1 = int(day_str(now_ns - DAY_NS)); od = b.oldest_day() if b is not None else 0   # V1.4.1 (R1 M2): on the oldest day used, once an hour\n            hr = now_ns // (3600 * NS)\n            if (now_ns % DAY_NS) >= 3 * 3600 * NS and od < d1 and getattr(self, '_bands_alarm_hr', None) != hr:\n                self._bands_alarm_hr = hr\n                self.log('ALARM BANDS oldest band day %d older than %d after 03:00Z: table %s, metrics of that day %s (the owner: bands the only values stale, a few hours)' % (\n                    od, d1, td or 'seed', ','.join(b.metrics_of_day(od)[:8]) if b is not None else '-'))\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 M2): the alarm reads the oldest data day used (an own table with seed or carried rows is seen), once an hour'),
        ('        sh = Shadow(s, time.time_ns(), log=lambda m: print(m, flush=True))\n',
         "        tw = os.environ.get('LIVELAYER_TEST_WORLD') == '1'               # V1.4.1 (R1 A1c): only a planted test world, named in the env, is not strict\n        if tw:                                                             # (render drops this name: a rendered service is always strict)\n            print('START NOT STRICT: LIVELAYER_TEST_WORLD=1 (a planted test world)', flush=True)\n        sh = Shadow(s, time.time_ns(), log=lambda m: print(m, flush=True), strict=not tw)\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1c): the entry is strict; a planted test world opts out by the env name LIVELAYER_TEST_WORLD=1 (render drops it)'),
        ("ecfg.setdefault('bands_seed', self.s['bands_seed'])",
         "ecfg.setdefault('bands_seed', self.s['bands_seed']); ecfg.setdefault('bands_seed_days', self.s['seed_days'])",
         'V1.4.1 (LIVE4_LL 7 Nov 2026; LIVE4 judge 23:4xZ: the seed days in an OWN store, its manifest in the release): the seed DAYS store of the settings goes to the engine (checked against history/SEED_DAYS_MANIFEST.tsv by ll_l1_inputs.check)'),
    ]),
    ('code/livelayer_v1_engine_v16.py', LL + 'code/livelayer_v1_engine_v16.py', 'd93c51a08969e9b8', [
        ('import livelayer_v1_price as PRC          # noqa: E402\n',
         'import ll_l3_price as PRC          # noqa: E402\n',
         'the PRICE block moved to ll_l3_price (its PRC.<name> reads unchanged)'),
        ("IND_DIR = os.path.join(os.path.dirname(HERE), 'indicators')\n",
         'IND_DIR = HERE\n',
         'path line: livelayer_v1_ind_v2 sits beside the engine in code/ (no ../indicators beside code/)'),
        ("FLOW_DIR = os.path.join(os.path.dirname(HERE), 'flow')\n",
         'FLOW_DIR = HERE\n',
         'path line: livelayer_v1_flow_v1 and _band_v1 sit beside the engine in code/'),
        ("FLOW_FILE = '../flow/livelayer_v1_flow_v1.py'; BAND_FILE = '../flow/livelayer_v1_band_v1.py'\n",
         "FLOW_FILE = 'livelayer_v1_flow_v1.py'; BAND_FILE = 'livelayer_v1_band_v1.py'\n",
         "path line: the seal's sources name these files relative to the seal's folder (code/)"),
        ("IND_FILE = '../indicators/livelayer_v1_ind_v2.py'\n",
         "IND_FILE = 'livelayer_v1_ind_v2.py'\n",
         "path line: as FLOW_FILE"),
        ("CODE_FILES = ('livelayer_v1_engine_v16.py', 'livelayer_v1_price.py', 'livelayer_v1_a1_v3.py', 'livelayer_v1_seal_v9.py',\n"
         "              'livelayer_v1_catalog_v3.py', 'livelayer_v1_out_v3.py', ALARMS_DEFAULT)\n",
         "CODE_FILES = ('livelayer_v1_engine_v16.py', 'll_l0_base.py', 'll_l1_paths.py', 'll_l2_pins.py', 'll_l3_price.py', 'livelayer_v1_a1_v3.py',\n"
         "              'livelayer_v1_seal_v9.py', 'll_l4_catalog.py', 'livelayer_v1_out_v3.py', 'll_l4_seal_flow.py', ALARMS_DEFAULT)   # V1.2 (D4): the files that now hold V1.1's price and catalog; V1.4: ll_l4_seal_flow (FLOW_LIVE, BAND_LIVE)\n",
         "D4: the seal's sources name the code that ran: V1.1's price is now ll_l0_base + ll_l1_paths + ll_l2_pins + ll_l3_price, its "
         "catalog ll_l4_catalog (by design a different 'sources' text in every index.json; the parts' own sha16 leave index.json out)"),
        ("            import livelayer_v1_band_v1 as BD\n            self.bands = BD.LiveBands(self.cfg.get('bands_root') or BD.ROOT, codes=self.cfg.get('bands_codes') or LIVE_BAND_CODES)\n",
         "            import ll_l4_bandtable as BT                                   # V1.4: the live layer's OWN table (own days + the release seed)\n            self.bands = BT.OwnBands(self.cfg.get('bands_root') or '', self.cfg.get('bands_cache') or os.path.join(tempfile.gettempdir(), 'livelayer_pct_cache'),\n                                     self.cfg.get('bands_seed') or '', codes=self.cfg.get('bands_codes') or LIVE_BAND_CODES)\n",
         "V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the bands on the own table (ll_l4_bandtable.OwnBands): never the research build's lab_days (V4-R6, R10)"),
        ('            if BAND_FILE not in self.code_files:\n                self.code_files = tuple(self.code_files) + (BAND_FILE,)\n',
         "            if BAND_FILE not in self.code_files:\n                self.code_files = tuple(self.code_files) + (BAND_FILE, 'll_l4_bandtable.py')\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the seal names the own table code that ran'),
        ("        want_flow, want_bands, bands_root = self.cfg.get('flow'), self.cfg.get('bands'), self.cfg.get('bands_root')\n",
         "        want_flow, want_bands, bands_root = self.cfg.get('flow'), self.cfg.get('bands'), self.cfg.get('bands_root')\n        bands_own = {k: self.cfg.get(k) for k in ('bands_cache', 'bands_seed')}   # V1.4: this start's, never the slot's (a V1_3_6 slot has no seed)\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): a WARM start keeps its own bands cache and seed'),
        ("        self.cfg['flow'], self.cfg['bands'], self.cfg['bands_root'] = want_flow, want_bands, bands_root   # v16 the same\n",
         "        self.cfg['flow'], self.cfg['bands'], self.cfg['bands_root'] = want_flow, want_bands, bands_root   # v16 the same\n        self.cfg.update(bands_own)                                         # V1.4\n",
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): as above'),
        ('    def seal(self, day, root):\n        import livelayer_v1_seal_v9 as SEAL\n        return SEAL.seal_day(self, str(day), root)\n',
         '    def seal(self, day, root):\n        import livelayer_v1_seal_v9 as SEAL\n        import ll_l4_seal_flow as SF                                       # V1.4: FLOW_LIVE and BAND_LIVE first, so a day with A1 has them (V4-R5)\n        got = SF.seal_flow(self, str(day), root)\n        got.update(SEAL.seal_day(self, str(day), root))\n        return got\n',
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): the flow rows and the bands are sealed (engine_v16: "NOT sealed yet")'),
        ('import livelayer_v1_out_v3 as OUT           # noqa: E402\n',
         'import livelayer_v1_out_v3 as OUT           # noqa: E402\nimport ll_l4_seal_flow as SF          # noqa: E402,F401  (V1.4: loaded by the service itself, as every CODE_FILES file: the gate\'s LOADED rule)\n',
         'V1.4 (LIVE4_LL 6 Nov 2026, ARCHITECTURE.md V1.4 3.1): ll_l4_seal_flow is in CODE_FILES, so the service loads it (D4, R2: the file that ran)'),
        ("     'bands' true (bands_root, default lab_days): each A1",
         "     'bands' true (bands_root = the own day store, no default: V1.4.1): each A1",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A9): the docstring said the bands read lab_days'),
        ('        """(p, table day) of a live value: the newest built PCT at or before its day (the table day looked up once a minute)"""\n',
         '        """(p, data day) of a live value: the own band table (ll_l4_bandtable.OwnBands; the day is the metric\'s own, carried or seed day, V1.4.1)"""\n',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A9): the docstring said the newest built PCT'),
        ('        got = SF.seal_flow(self, str(day), root)\n',
         "        try:                                                               # V1.4.1 (R1 A6): a failed flow seal never stops the value parts\n            got = SF.seal_flow(self, str(day), root)\n        except Exception as x:\n            import traceback; traceback.print_exc()\n            got = {'FLOW_LIVE': 'FAILED %s: %s' % (type(x).__name__, str(x)[:200])}\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A6): PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE and IND_LIVE are written even when FLOW_LIVE/BAND_LIVE fail (named in the SEALED line)'),
        ("                                     self.cfg.get('bands_seed') or '', codes=self.cfg.get('bands_codes') or LIVE_BAND_CODES)\n",
         "                                     self.cfg.get('bands_seed') or '', codes=self.cfg.get('bands_codes') or LIVE_BAND_CODES,\n                                     seed_days=self.cfg.get('bands_seed_days'))       # V1.4.1: the OWN seed DAYS store\n",
         'V1.4.1 (LIVE4_LL 7 Nov 2026; LIVE4 judge 23:4xZ: the seed days in an OWN store, its manifest in the release): the table child reads the seed DAYS store the settings name'),
        ("        bands_own = {k: self.cfg.get(k) for k in ('bands_cache', 'bands_seed')}",
         "        bands_own = {k: self.cfg.get(k) for k in ('bands_cache', 'bands_seed', 'bands_seed_days')}",
         "V1.4.1 (LIVE4_LL 7 Nov 2026; LIVE4 judge 23:4xZ: the seed days in an OWN store, its manifest in the release): a restore keeps this start's seed DAYS store, never the slot's"),
    ]),
    ('code/livelayer_v1_seal_v9.py', LL + 'code/livelayer_v1_seal_v9.py', '17afdbecbe0cbae1', [
        ('import livelayer_v1_price as PRC       # noqa: E402\n',
         'import ll_l3_price as PRC       # noqa: E402\n',
         'the PRICE block moved to ll_l3_price (its PRC.<name> reads unchanged)'),
        ('import livelayer_v1_catalog_v3 as CAT  # noqa: E402\n',
         'import ll_l4_catalog as CAT  # noqa: E402\n',
         'live_rows and seal_rows moved to ll_l4_catalog (verbatim)'),
        ('from livelayer_v1_out_v2 import REASONS as OUT_REASONS   # noqa: E402\n',
         'from livelayer_v1_out_v3 import REASONS as OUT_REASONS   # noqa: E402\n',
         "REASONS, one definition (B5): out_v3's tuple, equal to out_v2's (both (None, 'NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT'))"),
        ("LAB3_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'LAB3', 'code')\n",
         'from ll_l1_paths import LAB3_DEFAULT  # noqa: E402\n',
         IMP_PATHS),
    ]),
    ('code/livelayer_v1_feed_v5.py', LL + 'code/livelayer_v1_feed_v5.py', 'ccfea0f7ce2a766b', [
        ("FEED_CODE_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'FEED', 'code')\n",
         'from ll_l1_paths import FEED_CODE_DEFAULT\n',
         IMP_PATHS + ' (V1.2 moves the follower whole: the name is kept, D2, for its Part inside the slots)'),
        ('            self.parts[s] = [p for p in self.parts[s] if not (p.done and p.hour < hour)]\n',
         "            self.parts[s] = [p for p in self.parts[s] if not (p.done and p.hour < hour)]\n        keep = {p.path for s in self.parts for p in self.parts[s]}         # V1.4.1 (REVIEW_V1_4_R1 A11): a freed part's column flag is freed too\n        self.cols = {k: v for k, v in self.cols.items() if k in keep}\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A11): Follower.cols grew by one entry per part path for the whole run'),
    ]),
    ('code/livelayer_v1_a1_v3.py', LL + 'code/livelayer_v1_a1_v3.py', 'a6429b77c0e6694a', [
        ("        if d0_us in self.cache:\n",
         "        if self.cache.get(d0_us) is not None:           # LIVE4 2 Nov: 'no file yet' is not remembered, in a checkpoint least of all: a weekly file landing after midnight is taken at the next call\n",
         'V1.3.6: a late weekly file is taken'),
        ("            if not os.path.exists(p):\n                s = None ",
         "            if not os.path.exists(p):\n"
         "                # the owner: \"It should computing the same coins until the addition of a new coin takes place\": last week's coins until the week's file lands, not remembered\n"
         "                # V1.4 (LIVE4_LL 6 Nov): the newest earlier week's file, no 4-week limit (the release never receives a file by itself)\n"
         "                mon = monday(d0_us)\n"
         "                older = sorted(n for n in (os.listdir(self.folder) if os.path.isdir(self.folder) else ()) if len(n) == 19 and n.startswith('ROSTER_') and n.endswith('.csv') and n[7:15].isdigit() and n[7:15] < mon)\n"
         "                if older:\n"
         "                    q = os.path.join(self.folder, older[-1])\n"
         "                    return frozenset(r['coin'] for r in csv.DictReader(l for l in open(q) if not l.startswith('#')))\n"
         "                s = None ",
         'V1.3.6: last week\'s coins until the file lands ; V1.4: the newest earlier week, no 4-week limit'),
        ("ROSTER_DIR_DEFAULT = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52r/volat-agent/forensics/knowledge/roster'\n",
         'ROSTER_DIR_DEFAULT = None                       # V1.4.1 (R1 A1d): no code default outside the release; the settings name the folder\n',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1d): the WDBLACK root_year52r default removed'),
        ('        self.planted = planted; self.cache = {}; self.seen = {}; self.coins_ref = coins_ref\n',
         "        self.planted = planted; self.cache = {}; self.seen = {}; self.coins_ref = coins_ref\n        if self.folder is None and planted is None and coins_ref is None:\n            raise ValueError('SETTINGS ERROR no A1 roster folder (a1_roster_dir): no default outside the release (V1.4.1, REVIEW_V1_4_R1 A1d)')\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1d): a live Roster without a folder is refused by name, never a default'),
    ]),
    ('code/livelayer_v1_out_v3.py', LL + 'code/livelayer_v1_out_v3.py', 'dbdfda6eb0b7769b', []),
    ('code/livelayer_v1_alarms_v4.py', LL + 'code/livelayer_v1_alarms_v4.py', 'ebfe373eee64f5b4', [
        ("R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')\n",
         'from ll_l1_paths import ALARMS_TEAM as R\n',
         IMP_PATHS + ' (the team folder of SCOUT\'s alarms, c22 and the cards)'),
    ]),
    ('code/livelayer_v1_ind_v2.py', LL + 'indicators/livelayer_v1_ind_v2.py', '323421e21a372dce', [
        ("PRODUCER_DEFAULT = (os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code') + '/'\n"
         "                    'prod_NAUTILUS_v4.py')\n",
         'from ll_l1_paths import NAUTILUS_DEFAULT as PRODUCER_DEFAULT\n',
         IMP_PATHS),
    ]),
    ('code/livelayer_v1_flow_v1.py', LL + 'flow/livelayer_v1_flow_v1.py', 'a4032e73bbd55af9', [
        ("PRODUCER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code')\n",
         'from ll_l1_paths import PRODUCER_DIR\n',
         IMP_PATHS),
    ]),
    ('code/livelayer_v1_band_v1.py', LL + 'flow/livelayer_v1_band_v1.py', '02db317f4d740e26', [
        ("LAB3 = os.environ.get('LIVELAYER_LAB3') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'LAB3', 'code')\n"
         "PCTMAKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PCTMAKER', 'code')\n",
         'from ll_l1_paths import LAB3_DEFAULT, PCTMAKER_DEFAULT as PCTMAKER\n'
         "LAB3 = os.environ.get('LIVELAYER_LAB3') or LAB3_DEFAULT\n",
         IMP_PATHS + ' (the band child runs this file as a script: code/ is its sys.path[0])'),
        ("ROOT = os.environ.get('LIVELAYER_LAB_DAYS', '')\n",
         "ROOT = ''                                                              # V1.4.1 (R1 A1d): no default store; never LIVELAYER_LAB_DAYS\n",
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1d): no code default that points outside'),
        ('    def table_day(self, now_day):\n        """the newest day <= now_day whose PCT part is built (the folder scan is cheap: days are folders)"""\n        days = sorted(int(n[4:]) for n in os.listdir(self.root) if n.startswith(\'day=\') and n[4:].isdigit() and int(n[4:]) <= int(now_day))\n        for d in reversed(days[-5:]):\n            if self.DY.is_part(os.path.join(self.root, \'day=%d\' % d), \'PCT\'):\n                return d\n        return None\n\n',
         '',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the research table_day is dead code (OwnBands has its own)'),
        ('    def _rows(self, d):\n        """day d\'s table as TableRows, only the rows of self.codes (prefixes) when set"""\n        t = self.TB.read_table(self.rd, self.table, d)\n        if self.codes is not None:\n            import pyarrow.compute as pc\n            m = None\n            for c in self.codes:\n                x = pc.starts_with(t[\'metric\'], c)\n                m = x if m is None else pc.or_(m, x)\n            t = t.filter(m)\n        return self.BM.TableRows(t)\n\n    def load(self, d):\n        """make day d\'s table ready now (a start: before any live step)"""\n        rows = self._rows(d)\n        self._b = {d: _make_fast(self.LB)(table=rows, none_values=self.none, reason_grades=self.rg)}\n\n',
         '',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the research table read (_rows, load) is dead code (OwnBands.load)'),
        ('    def _file(self, cache, d):\n        import hashlib                                                     # the root is in the name: two roots never share a table\n        r = hashlib.sha256((\'%s|%s\' % (os.path.abspath(self.root), self.codes)).encode()).hexdigest()[:8]   # root and codes in the name\n        return os.path.join(cache, \'PCT_ROWS_%s_%s_%d.pkl\' % (r, self.table, d))\n\n    def prefetch(self, d, cache):\n        """day d\'s rows made by a forked child into cache (once); -> True when ready and taken"""\n        f = self._file(cache, d)\n        if os.path.exists(f):\n            try:\n                rows = pickle.load(open(f, \'rb\'))\n            except Exception:\n                return False                                          # not whole yet (the child writes tmp then replaces)\n            self._b = {d: _make_fast(self.LB)(table=rows, none_values=self.none, reason_grades=self.rg)}\n            return True\n        ch = getattr(self, \'_child\', None)\n        if ch is not None and ch[0] == d:\n            if ch[1].poll() is not None and ch[1].returncode != 0:         # the child failed: named, retried at a later minute\n                self.prefetch_failed = (d, ch[1].returncode); self._child = None\n            return False\n        import subprocess\n        os.makedirs(cache, exist_ok=True)\n        pre = [\'/usr/sbin/taskpolicy\', \'-b\', \'nice\', \'-n\', \'10\'] if os.path.exists(\'/usr/sbin/taskpolicy\') else []\n        p = subprocess.Popen(pre + [sys.executable, \'-B\', os.path.abspath(__file__), \'build\', self.root, self.table, str(d), f, \',\'.join(self.codes or ())],\n                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)\n        self._child = (d, p)\n        return False\n\n    def build_file(self, d, f):\n        """the child\'s work: day d\'s rows, pickled, written whole"""\n        rows = self._rows(d)\n        with open(f + \'.tmp\', \'wb\') as fh:\n            pickle.dump(rows, fh, protocol=4); fh.flush(); os.fsync(fh.fileno())\n        os.replace(f + \'.tmp\', f)\n\n',
         '',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the old prefetch child and its build are dead code (OwnBands.prefetch on the live kit)'),
        ("if __name__ == '__main__' and len(sys.argv) == 7 and sys.argv[1] == 'build':      # the prefetch child: build ROOT TABLE DAY FILE CODES\n    LiveBands(sys.argv[2], sys.argv[3], codes=[c for c in sys.argv[6].split(',') if c] or None).build_file(int(sys.argv[4]), sys.argv[5])\n",
         '',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the old child entry is dead code'),
        ('"""livelayer_v1_band_v1.py (BUILD1, 23 Oct 2026; flow/README.md; LAB1 RULING 09:18:31Z; the owner 09:13Z \'the percentages come from the pct\ntable and bands ... fixed from the previous day\'). THE LIVE BAND of a live value: lab3/bands.py Bands.p_window (pct_read_v3\'s band, the\n30-day fallback, the none value, the reason grades) on the value, against the NEWEST BUILT PCT part of lab_days (normally D-1\'s), never a\ntable of its own and never an older one silently: every band carries its table day. Nothing is computed here but the lookup: the rule\nis PCTMAKER\'s band_maker one (TableRows, Bands, cell_reasons\' reader grade), imported, not re-made.\n  LiveBands(root).table_day(now_day)     the newest built PCT day at or before now_day (None: TABLE_NOT_BUILT)\n  LiveBands(root).band(code, coin, value, reason, now_day) -> (p int, table_day or None, why \'\')\nCOST (named re-code, the only one): lab3\'s grade_cells builds the three sides\' cut arrays (_Side, from pct_read_v2.cuts_from_row) at\nevery call (0.7 ms a value: 3,000 values a minute would be 2 s); here they are built ONCE per (code, owner, table) and kept, the rest of\ngrade_cells and p_window line for line (test G1: = BAND.BASE on every sampled cell).\nLOADING A NEW TABLE (1.3 s: read_table and TableRows) never runs on the live step: load(d) is for a start (before any step); later\na newer table is made by a CHILD PROCESS (prefetch: a fresh python started by posix_spawn under taskpolicy -b + nice 10, never os.fork:\na fork copies the live process\'s memory map, 1.1 s of CPU in a big process; it writes the rows pickled, whole, tmp + os.replace) and\ntaken (0.15 s) once its file is whole; until then the table already loaded is used, its day carried with every band (LAB1: never an older table silently).\nMEMORY (the owner: v18 now): codes= keeps only the table rows of the codes the live layer bands (prefixes, e.g. A1.S01, A1.S02,\nB1., B2., B3.): the whole PCT24 table as Python rows is about 306 MB of footprint; None (default, the build-equality test G1) keeps all.\nReads lab_days with purpose \'build\' (the band maker\'s own purpose: the table of a blind month is read to place a live value, never for\nresearch). PAPER F258."""\n',
         '"""livelayer_v1_band_v1.py (BUILD1, 23 Oct 2026; V1.4.1 copy, LIVE4_LL 6 Nov 2026): THE LIVE BAND LOOKUP of a live value: lab3/bands.py\nBands.p_window (pct_read_v3\'s band, the 30-day fallback, the none value, the reason grades) on the value, against the table it is given.\nSince V1.4 the table is the live layer\'s OWN (ll_l4_bandtable.OwnBands: own days, seed days, the release seed); this module keeps\nonly the lookup: LiveBands(root, table, codes) with _bands, loaded, band (every band carries its day), and FastBands (the cut arrays\nbuilt once per (code, owner, table), test G1: = BAND.BASE on every sampled cell). No store is read here and no default store exists\n(V1.4.1, REVIEW_V1_4_R1 A1d, A9, A10: the research table_day, load, prefetch and child entry are removed). PAPER F258."""\n',
         'V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A9): the docstring described lab_days as the table'),
    ]),
    ('tests/ll/test_livelayer_v1_feed_v5.py', LL + 'code/test_livelayer_v1_feed_v5.py', '1aa8fa381f0cf3b3', [
        ('HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)\n',
         "HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(os.path.dirname(HERE))      # V1.2: moved to tests/ll\n"
         "sys.path.insert(0, os.path.join(HOME, 'tree', 'team', 'LIVELAYER', 'code')); sys.path.insert(0, os.path.join(HOME, 'code'))\n",
         'path lines: the subject, livelayer_v1_feed_v5, from code/ (first); feed_v4 and engine_v6, the older kit it compares with, '
         'from tree/ (the tree copy stays: shadow_v16/v17 tests import it as their planted kit, lesson b)'),
        ('import livelayer_v1_feed_v5 as FD, livelayer_v1_feed_v4 as FD4\n',
         'import livelayer_v1_feed_v5 as FD, livelayer_v1_feed_v4 as FD4\n'
         "assert os.path.dirname(os.path.abspath(FD.__file__)) == os.path.join(HOME, 'code'), 'feed_v5 not from code/: %s' % FD.__file__\n",
         'the module guard (lesson a): the subject is the code/ file, never an older same-named copy'),
    ]),
]


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def patched(home, src, want, edits):
    """(the copy's bytes, '') or (None, why): the source checked by sha16, every old text found exactly once"""
    p = os.path.join(home, src)
    if not os.path.isfile(p):
        return None, 'source missing: %s' % src
    b = open(p, 'rb').read()
    if sha16(b) != want:
        return None, 'source %s is %s, not the V1.1 release file %s' % (src, sha16(b), want)
    s = b.decode('utf-8')
    for old, new, _ in edits:
        if s.count(old) != 1:
            return None, '%s: an old text found %d times: %r' % (src, s.count(old), old[:80])
        s = s.replace(old, new)
    return s.encode('utf-8'), ''


def check(home=HOME):
    """-> [why] (empty: every copy in code/ is its source with exactly the listed texts changed)"""
    bad = []
    for name, src, want, edits in COPIES:
        b, why = patched(home, src, want, edits)
        if b is None:
            bad.append(why); continue
        q = os.path.join(home, name)
        if not os.path.isfile(q):
            bad.append('copy missing: %s' % name)
        elif open(q, 'rb').read() != b:
            bad.append('%s differs from %s with the %d listed changes' % (name, src, len(edits)))
    return bad


def build(home=HOME):
    out = []
    for name, src, want, edits in COPIES:
        b, why = patched(home, src, want, edits)
        if b is None:
            raise SystemExit('REFUSED: ' + why)
        q = os.path.join(home, name)
        if os.path.exists(q):
            if open(q, 'rb').read() != b:
                raise SystemExit('REFUSED: %s exists and differs (never written over)' % name)
            out.append('KEPT %s (equal)' % name); continue
        with open(q, 'xb') as f:
            f.write(b)
        out.append('WROTE %s from %s, %d changes, sha16 %s' % (name, src, len(edits), sha16(b)))
    return out


def main(a):
    if not a or a[0] not in ('--check', '--build') or len(a) > 2:
        print(__doc__); return 2
    home = os.path.abspath(a[1]) if len(a) == 2 else HOME
    if a[0] == '--build':
        print('\n'.join(build(home)))
    bad = check(home)
    for b in bad:
        print('COPY NOT AS LISTED ' + b)
    n = sum(len(e) for _, _, _, e in COPIES)
    print('COPIES %s: %d copies, %d listed changes, %d not as listed' % ('OK' if not bad else 'FAILED', len(COPIES), n, len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
