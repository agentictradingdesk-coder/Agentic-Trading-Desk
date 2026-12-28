#!/usr/bin/env python3
"""equality_gate_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; DESIGN_live_layer_V1_2 5.2; ARCHITECTURE.md 12.4): two OUT
folders of equality_scenario_v1.py are EQUAL when they hold the same folders and files and every file is the same bytes, except these
named by-design differences, each CHECKED, never skipped:
  index.json of a sealed part   'built_utc' (the wall clock of the seal child) must be a UTC time on both sides; 'sources' (D4: the code
                                that ran) must name exactly the side's own code files with their sha16 (that side's CODE_SHA.tsv) and
                                every other source (the pins, the rosters seen) must be equal; every other field equal
  LOADED.tsv, children/*.tsv     per side: every LIVELAYER module (livelayer_v1_*, ll_*, livelayer_alarms) came from that edition's code
                                folder (code/ for V1.2 on; tree/team/LIVELAYER/ for V1.1), none from the other (R2), but the planted
                                kit's two (test_livelayer_v1_feed_v5, livelayer_v1_feed_v4, tree/ on both); every other team's module the
                                same (name, file, sha16) on both sides
  CODE_SHA.tsv                   per side: every file named was loaded by that side (LOADED.tsv) with that sha16
  RUN.json                       equal but edition, entry, seal_dir (and mode with --cross)
  SHADOW_LOG*.txt, seal logs     equal once 'pid <n>' is read as 'pid <pid>' (the seal child's process id) and, V1.2.1,
                                 'RAM now <n> MB footprint <n> MB, peak <n> MB' as 'RAM <mb>' (the process memory, machine-dependent)
The slots, the seal snapshot, the transport, warm_up, downtime, spill, the bands' table cache, the parts' value files, CLASSES.tsv (the
class names inside every pickle, D2) and at_kill/: bytes, no exception.
--cross compares a cross-edition WARM run (equality_scenario_v1.py --warm-from) with the same edition's full run: world/, children/,
SHADOW_LOG_WARM.txt, LOADED.tsv, CLASSES.tsv, CODE_SHA.tsv, RUN.json (at_kill/ and SHADOW_LOG.txt exist in the full run only).
USE: python3 -B equality_gate_v1.py <OLD_OUT> <NEW_OUT> [--cross]      exit 0 = EQUAL
     python3 -B equality_gate_v1.py --teeth                              the gate's own planted differences (seconds): exit 0 = every
                                                                         one judged right
     python3 -B equality_gate_v1.py --teeth-code <home> <NEW_OUT>        DESIGN 5.2's faults planted in a copy of <home>'s code/, the
                                                                         scenario run on each: each judged as FAULTS wants (3 NOT EQUAL,
                                                                         the design's swap of ind and flow named EQUIVALENT)"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
UTC = re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')
PID = re.compile(rb'pid (\d+)')
RAM = re.compile(rb'RAM now \d+ MB footprint \d+ MB, peak \d+ MB')   # V1.2.1: the process memory in the STATUS lines (the Mac's run twice: 2 differences, RAM only)
KIT_MODULES = {'test_livelayer_v1_feed_v5', 'livelayer_v1_feed_v4'}
LL_TREE = 'tree/team/LIVELAYER/'
CROSS_TOP = ('world/', 'children/', 'SHADOW_LOG_WARM.txt', 'LOADED.tsv', 'CLASSES.tsv', 'CODE_SHA.tsv', 'RUN.json')


def listing(top, cross=False):
    files, dirs = {}, set()
    for d, ds, fs in os.walk(top):
        for x in ds:
            r = os.path.relpath(os.path.join(d, x), top)
            if not cross or (r + '/').startswith(CROSS_TOP):
                dirs.add(r)
        for x in fs:
            r = os.path.relpath(os.path.join(d, x), top)
            if not cross or r.startswith(CROSS_TOP):
                with open(os.path.join(d, x), 'rb') as f:
                    files[r] = f.read()
    return files, dirs


def tsv(data):
    rows = [l.split('\t') for l in data.decode('utf-8').splitlines()[1:] if l]
    return rows


def is_ll(module, path):
    return module.startswith(('livelayer_v1_', 'll_')) or module == 'livelayer_alarms' or path.startswith((LL_TREE, 'code/'))


def loaded_ok(rows, edition, why, side):
    """the rows of one side: LIVELAYER modules from its own edition's folder only -> the other teams' rows (for the cross-side check)"""
    other = set()
    for r in rows:
        if len(r) != 3:
            why.append('%s LOADED row has %d fields: %r' % (side, len(r), r)); continue
        m, p, s = r
        if m in KIT_MODULES:
            if not p.startswith(LL_TREE + 'code/'):
                why.append('%s: the planted kit %s from %s, not tree/' % (side, m, p))
            continue
        if is_ll(m, p):
            want = 'code/' if edition == 'code' else LL_TREE
            if not p.startswith(want):
                why.append('%s: %s loaded from %s, not from its edition\'s %s (R2)' % (side, m, p, want))
            continue
        other.add((m, p, s))
    return other


def code_sha(files):
    return {r[0]: r[1] for r in tsv(files.get('CODE_SHA.tsv', b'file\tsha16\n'))}


def run_info(files):
    return json.loads(files.get('RUN.json', b'{}').decode('utf-8') or '{}')


def compare(old, new, cross=False):
    fo, do = listing(old, cross); fn, dn = listing(new, cross); why = []; rules = {}
    for x in sorted(do ^ dn):
        why.append('folder only in %s: %s' % ('old' if x in do else 'new', x))
    for x in sorted(set(fo) ^ set(fn)):
        why.append('file only in %s: %s' % ('old' if x in fo else 'new', x))
    ro, rn = run_info(fo), run_info(fn); eo, en = ro.get('edition', '?'), rn.get('edition', '?')
    co, cn = code_sha(fo), code_sha(fn)
    same = 0

    def ruled(name):
        rules[name] = rules.get(name, 0) + 1

    def loaded_of(files):
        out = {}
        for k, v in files.items():
            if k == 'LOADED.tsv' or (k.startswith('children/') and k.endswith('.tsv')):
                out[k] = tsv(v)
        return out
    lo_all, ln_all = loaded_of(fo), loaded_of(fn)
    for x in sorted(set(fo) & set(fn)):
        a, b = fo[x], fn[x]
        base = os.path.basename(x)
        if x in lo_all:
            oa, ob = loaded_ok(lo_all[x], eo, why, 'old ' + x), loaded_ok(ln_all[x], en, why, 'new ' + x)
            if oa != ob:
                why.append('%s: other teams\' modules differ: old only %s, new only %s' % (x, sorted(oa - ob)[:3], sorted(ob - oa)[:3]))
            elif a == b:
                same += 1
            else:
                ruled('LOADED: each side from its own code (R2)')
            continue
        if a == b:
            same += 1; continue
        if x == 'CODE_SHA.tsv':
            for side, cs, ld, ri in (('old', co, lo_all.get('LOADED.tsv', []), ro), ('new', cn, ln_all.get('LOADED.tsv', []), rn)):
                have = {(os.path.normpath(r[1]), r[2]) for r in ld if len(r) == 3}
                for f, s in cs.items():
                    if (os.path.normpath(os.path.join(ri.get('seal_dir', ''), f)), s) not in have:
                        why.append('%s CODE_SHA %s %s: not the file that ran (LOADED)' % (side, f, s))
            ruled('CODE_SHA: each side its own code (D4)'); continue
        if x == 'RUN.json':
            drop = ('edition', 'entry', 'seal_dir') + (('mode',) if cross else ())
            if {k: v for k, v in ro.items() if k not in drop} == {k: v for k, v in rn.items() if k not in drop}:
                ruled('RUN.json: edition and entry'); continue
            why.append('differs: RUN.json'); continue
        if base == 'index.json' and x.startswith('world/out/'):
            try:
                ja, jb = json.loads(a), json.loads(b)
            except ValueError:
                why.append('index.json not json: %s' % x); continue
            ok = True
            for side, j in (('old', ja), ('new', jb)):
                if not UTC.match(str(j.get('built_utc', ''))):
                    why.append('%s %s built_utc is not a UTC time: %r' % (side, x, j.get('built_utc'))); ok = False
            sa, sb = ja.pop('sources', None), jb.pop('sources', None); ja.pop('built_utc', None); jb.pop('built_utc', None)
            if ja != jb:
                why.append('differs (beyond built_utc and sources): %s' % x); continue
            if (sa is None) != (sb is None):
                why.append('sources in one side only: %s' % x); continue
            if sa is not None:
                for side, src, cs in (('old', sa, co), ('new', sb, cn)):
                    got = {k: v for k, v in src.items() if k in cs}
                    if got != cs:
                        why.append('%s %s sources: the code files %s, its CODE_SHA %s (D4)' % (side, x, sorted(got.items())[:4], sorted(cs.items())[:4])); ok = False
                if {k: v for k, v in sa.items() if k not in co} != {k: v for k, v in sb.items() if k not in cn}:
                    why.append('%s: the sources other than code (pins, rosters) differ' % x); ok = False
            if ok:
                ruled('index.json: built_utc and sources (D4)')
            continue
        if base.startswith('SHADOW_LOG') or (x.startswith('world/state/seal/') and base.endswith('.log')):
            norm = lambda x: RAM.sub(b'RAM <mb>', PID.sub(b'pid <pid>', x))
            if norm(a) == norm(b):
                ruled('logs: the seal child\'s pid, the process memory (RAM, footprint, peak)'); continue
        if (base.endswith('.pid') or base.endswith('.rc.lock')) and (x.startswith('world/state/seal/') or x.startswith('world/pct_cache/')):
            def kit_norm(t):                                        # V1.4.1: the live kit's child records (lk_l4_child): process id and start
                try:
                    j = json.loads(t); j.pop('pid', None); j.pop('start_ns', None); return json.dumps(j, sort_keys=True).encode()
                except ValueError:
                    return re.sub(rb'\d+', b'<n>', t)
            if kit_norm(a) == kit_norm(b):
                ruled('the live kit\'s child pid file and lock: process id and start (V1.4.1)'); continue
        why.append('differs: %s' % x)
    return why, same, rules, len(fo)


def report(why, same, rules, n, label):
    for w in why[:40]:
        print('  ' + w)
    print('EQUAL %s%s: %d files, %d byte-identical, %d equal by a named rule (%s), %d differences' % (
        'PASS' if not why else 'FAIL', label, n, same, sum(rules.values()), '; '.join('%s %d' % kv for kv in sorted(rules.items())) or 'none',
        len(why)))
    return 0 if not why else 1


# ------------------------------------------------------------------------------------------------------------------ teeth
def _tree(d, edition, loaded_extra=(), src_sha='aaaa', built='2026-10-31T12:00:00Z', pid=b'4242', ram=b'118'):
    w = lambda p, b: (os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True), open(os.path.join(d, p), 'wb').write(b))
    code = 'code/' if edition == 'code' else LL_TREE + 'code/'
    eng = 'livelayer_v1_engine_v17.py'
    w('RUN.json', json.dumps(dict(edition=edition, entry=code + 'livelayer_v1_shadow_v21.py', mode='full', base='/tmp/x',
                                  seal_dir=code.rstrip('/'))).encode())
    w('CODE_SHA.tsv', ('file\tsha16\n%s\t%s\n' % (eng, src_sha)).encode())
    rows = [('livelayer_v1_engine_v17', code + eng, src_sha), ('cusum.trigger', 'tree/team/BED/cusum/trigger.py', 'cccc'),
            ('test_livelayer_v1_feed_v5', LL_TREE + 'code/test_livelayer_v1_feed_v5.py', 'kkkk')] + list(loaded_extra)
    w('LOADED.tsv', ('module\tfile\tsha16\n' + ''.join('%s\t%s\t%s\n' % r for r in rows)).encode())
    w('world/state/shadow_ckpt_A.pkl', b'\x80\x04slot' + bytes(range(32)))
    w('world/out/day=20261025/PRICE/index.json', json.dumps(dict(built_utc=built, rows=7, sources={eng: src_sha, 'px3s_v2.py': 'pppp'})).encode())
    w('world/out/day=20261025/PRICE/v.lz4', b'values')
    w('SHADOW_LOG.txt', b'STATUS 23:52:00Z rows trade 373 liq 45; RAM now ' + ram + b' MB footprint 80 MB, peak 0 MB; behind wm 0\n'
      b'SEAL CHILD 20261025 try 1 started: pid ' + pid + b', log x\nSEALED 20261025 into y\n')
    return d


def teeth():
    t = tempfile.mkdtemp(prefix='ll_gate_teeth_'); bad = []
    base_old = _tree(os.path.join(t, 'old'), 'tree'); base_new = _tree(os.path.join(t, 'new'), 'code', src_sha='bbbb', pid=b'5151')

    def case(name, want_equal, edit=None, **kw):
        d = _tree(os.path.join(t, name), 'code', **dict(dict(src_sha='bbbb'), **kw))
        if edit:
            edit(d)
        why = compare(base_old, d)[0]
        if (not why) != want_equal:
            bad.append('%s: gate said %s' % (name, 'EQUAL' if not why else 'NOT EQUAL (%s)' % why[0]))

    def flip(d):
        p = os.path.join(d, 'world/state/shadow_ckpt_A.pkl'); b = bytearray(open(p, 'rb').read()); b[9] ^= 1; open(p, 'wb').write(bytes(b))

    def sub(rel, x, y):
        def f(d):
            p = os.path.join(d, rel); s = open(p, 'rb').read(); open(p, 'wb').write(s.replace(x, y, 1))
        return f
    if compare(base_old, base_new)[0]:
        bad.append('the two editions, by-design differences only: gate said NOT EQUAL (%s)' % compare(base_old, base_new)[0][0])
    case('slot_byte', False, flip)
    case('extra_file', False, lambda d: open(os.path.join(d, 'world/state/extra.pkl'), 'wb').write(b'x'))
    case('built_utc_only', True, built='2026-11-01T01:02:03Z')
    case('built_utc_not_a_time', False, built='soon')
    case('pid_only', True, pid=b'99')
    case('log_line_changed', False, sub('SHADOW_LOG.txt', b'SEALED 20261025', b'SEALED 20261026'))
    case('ram_only', True, ram=b'119')                                             # V1.2.1
    case('status_rows_changed', False, sub('SHADOW_LOG.txt', b'rows trade 373', b'rows trade 374'))   # V1.2.1
    case('sources_code_sha_not_the_file', False, sub('world/out/day=20261025/PRICE/index.json', b'"bbbb"', b'"bbbc"'))
    case('sources_pin_differs', False, sub('world/out/day=20261025/PRICE/index.json', b'"pppp"', b'"pppq"'))
    case('index_field_differs', False, sub('world/out/day=20261025/PRICE/index.json', b'"rows": 7', b'"rows": 8'))
    case('new_loads_a_tree_copy', False, loaded_extra=[('livelayer_v1_a1_v3', LL_TREE + 'code/livelayer_v1_a1_v3.py', 'a1a1')])
    case('other_team_sha_differs', False, sub('LOADED.tsv', b'\tcccc', b'\tcccd'))
    case('code_sha_not_loaded', False, sub('CODE_SHA.tsv', b'\tbbbb', b'\tbbbd'))
    for b in bad:
        print('TOOTH MISSING ' + b)
    print('TEETH %s: 15 planted cases (%s)' % ('PASS' if not bad else 'FAIL', t))
    return 1 if bad else 0


# DESIGN 5.2's three faults and one more, planted in a copy of code/, each with the verdict it must get (want). The design's third
# (ind and flow swapped) is EQUIVALENT: the two blocks keep separate state and neither writes to the row (their on_trade bodies: no
# r[...] =, update, pop, del), so their order among themselves cannot change an output; the gate says EQUAL on it (J: 31 Oct, named).
# The fan-out order that values depend on (D5: ind and flow fed BEFORE the id dedupe; the twin row of the scenario) is the fourth.
FAULTS = [
    ('keep_bins_199', 'NOT EQUAL', 'livelayer_v1_engine_v17.py', 'KEEP_BINS = 200 ', 'KEEP_BINS = 199 '),
    ('a1_tsil_959', 'NOT EQUAL', 'livelayer_v1_a1_v3.py', 'TSIL_US = 960 * US', 'TSIL_US = 959 * US'),
    ('fanout_ind_flow_swapped', 'EQUAL', 'livelayer_v1_engine_v17.py',
     "                if self.ind is not None:\n                    self.ind.on_trade(r)                                  # v14: before the id dedupe (the producer counts a repeat)\n"
     "                if self.flow is not None:\n                    self.flow.on_trade(r)                                 # v16: the same rows, before the id dedupe\n",
     "                if self.flow is not None:\n                    self.flow.on_trade(r)                                 # v16: the same rows, before the id dedupe\n"
     "                if self.ind is not None:\n                    self.ind.on_trade(r)                                  # v14: before the id dedupe (the producer counts a repeat)\n"),
    ('fanout_after_dedupe', 'NOT EQUAL', 'livelayer_v1_engine_v17.py',
     "                if self.ind is not None:\n                    self.ind.on_trade(r)                                  # v14: before the id dedupe (the producer counts a repeat)\n"
     "                if self.flow is not None:\n                    self.flow.on_trade(r)                                 # v16: the same rows, before the id dedupe\n",
     ''),
]


def teeth_code(home, new_out):
    """each fault in a fresh copy of the home; the scenario on it; the gate vs NEW_OUT must say NOT EQUAL (an EQUAL is printed: a fault
    the scenario cannot see is named, never hidden)"""
    t = tempfile.mkdtemp(prefix='ll_teeth_code_'); res = []
    for name, want, f, old, new in FAULTS:
        h = os.path.join(t, name, 'home')
        shutil.copytree(home, h, ignore=shutil.ignore_patterns('__pycache__', '.twins', '_moved_aside_*', '*.pre_*'))
        p = os.path.join(h, 'code', f); s = open(p).read()
        if s.count(old) != 1:
            res.append((name, 'PATCH_MISSED')); continue
        open(p, 'w').write(s.replace(old, new))
        if new == '':                                         # after the dedupe: the two calls moved below the id dedupe's continue
            s2 = open(p).read(); anchor = '                ids[tid] = j\n'
            s2 = s2.replace(anchor, anchor + old, 1); open(p, 'w').write(s2)
        o = os.path.join(t, name, 'out')
        r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'equality_scenario_v1.py'), h, o], capture_output=True, text=True)
        if r.returncode not in (0, 3) or not os.path.isdir(o):
            res.append((name, 'SCENARIO_RC_%d %s' % (r.returncode, (r.stdout + r.stderr)[-200:].replace('\n', ' | ')))); continue
        why = compare(new_out, o)[0]
        got = 'NOT EQUAL' if why else 'EQUAL'
        res.append((name, '%s %s (want %s)%s' % ('AS_WANTED' if got == want else 'WRONG', got, want,
                                                   ': %d differences, first: %s' % (len(why), why[0]) if why else '')))
    for name, r in res:
        print('FAULT %s %s' % (name, r))
    right = sum(1 for _, r in res if r.startswith('AS_WANTED'))
    print('TEETH CODE %s: %d of %d planted faults judged as wanted (%d NOT EQUAL, %d named EQUIVALENT) (%s)' % (
        'PASS' if right == len(FAULTS) else 'FAIL', right, len(FAULTS), sum(1 for x in FAULTS if x[1] == 'NOT EQUAL'),
        sum(1 for x in FAULTS if x[1] == 'EQUAL'), t))
    return 0 if right == len(FAULTS) else 1


def main(a):
    if a == ['--teeth']:
        return teeth()
    if len(a) == 3 and a[0] == '--teeth-code':
        return teeth_code(os.path.abspath(a[1]), os.path.abspath(a[2]))
    if len(a) not in (2, 3) or (len(a) == 3 and a[2] != '--cross'):
        print(__doc__); return 2
    why, same, rules, n = compare(a[0], a[1], len(a) == 3)
    return report(why, same, rules, n, ' (cross-edition WARM)' if len(a) == 3 else '')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
