"""Helpers of the layer0_selftest_events tests: planted homes, the tool's call, and runs of a home's own self-test.

Sources: ASK.md (request, design), rulings 1 and 2, answers.toml (the contract). No test name of layer 0 is typed whole here: names are
read from the base's own output (design, Never recompute). The short KEYS below only point at the five changed tests.
"""

import contextlib
import hashlib
import inspect
import io
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

BASE = Path('${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4')  # the real_sample home (ASK.md, Reuses)
PROGRAM = 'tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py'
OPENS = 'the selftest (fake tools, planted roots)'  # answers.toml input: the line that opens the self-test part
KEYS = {  # the start of each changed test's name, as the base file writes it (ASK.md: editions 12, 15 first test, 17 GO, 18, 18)
    'e12': 'edition 12 (O): the engine starts beside the second pool',
    'e15': 'edition 15 (Y): --early-second 3 --early-mb 16000',
    'e17': 'edition 17 (G): --l05-gate: layer 0 ended, the engine waited',
    'e18s': 'edition 18 (L1): the second pool ended rc 5 AFTER the seal',
    'e18n': 'edition 18 (L1): the second pool ended rc 5 with the day NOT sealed',
}
RUNS = {'e12': 'o12', 'e15': 'o15', 'e17': 'o17go', 'e18s': 'o18sealed', 'e18n': 'o18noseal'}  # the out folder of each changed test's run
WAIT_LINE = 'the engine waits for GO there'  # the log line edition 17 waits for (ASK.md, the change asked for)
SEAL_LINE = 'AFTER the seal'  # the log line edition 18, day sealed, waits for (design, step 5)

# Runs inside a child Python: loads a run_day file, puts a delay before each stand-in program, runs one part of its self-test.
# argv: the file, the part, the delay (s), which runs are made, which runs are delayed (patterns of the run's out folder name), and the
# seconds the first stand-in pool takes to exit after its work (ruling 2, change H). A run that is not made gives code 99 and no log, so
# its test line says FAIL: a skipped run can never look passed. Parts whose runs do not go through main() are delayed throughout.
DRIVER = r'''
import importlib.util, json, os, re, sys, tempfile, time
path, part, delay = sys.argv[1:4]
only, held, slow_exit = re.compile(sys.argv[4]), re.compile(sys.argv[5]), sys.argv[6]
sys.path.insert(0, os.path.dirname(path)); sys.argv = [path, '--selftest']
spec = importlib.util.spec_from_file_location('run_day_under_test', path)
m = importlib.util.module_from_spec(spec); sys.modules['run_day_under_test'] = m; spec.loader.exec_module(m)
late = os.path.join(tempfile.gettempdir(), 'LATE'); starts = late + '.starts'
STAND_INS = ('FAKE_DB', 'FAKE_SEAL', 'FAKE_OK', 'FAKE_WORDS', 'FAKE_FILL', 'FAKE_ENG', 'FAKE_LYR', 'FAKE_ENG8', 'FAKE_FIRE8', 'FAKE_SPOT8',
             'FAKE_VERDICT8', 'FAKE_SBX8')
if slow_exit != '0':
    done = "print('POOL first done')"
    assert m.FAKE_DB.count(done) == 1
    m.FAKE_DB = m.FAKE_DB.replace(done, "__import__('time').sleep(%s); " % slow_exit + done)
for k in STAND_INS:
    setattr(m, k, 'import time as _late\n_s = open(%r).read()\n_late.sleep(float(_s))\nopen(%r, "a").write("x" if _s == "0" else "L")\n' % (
        late, starts) + getattr(m, k))


def set_late(s):
    with open(late, 'w') as f:
        f.write(s)


real_main, real_planted = m.main, m.planted
outside = delay if held.pattern == '.*' else '0'


def some(a):
    key = os.path.basename(str(a.out))
    if not only.fullmatch(key):
        return 99
    set_late(delay if held.fullmatch(key) else '0'); t0 = time.time()
    try:
        return real_main(a)
    finally:
        set_late(outside)
        print('RUN %s took %.1f s' % (key, time.time() - t0), flush=True)
        j = os.path.join(str(a.out), 'RUN.json')
        if getattr(a, 'l05_gate', None) and os.path.isfile(j):
            g = json.load(open(j)).get('l05_gate') or {}
            print('GATE %s waited %s limit %s file %s' % (key, g.get('waited'), getattr(a, 'l05_gate_s', None), os.path.isfile(a.l05_gate)), flush=True)


def planted(t):
    set_late('0')
    got = real_planted(t)
    set_late(outside)
    open(starts, 'w').close()
    return got


def log_of(o):
    return open(o + '/RUN.log').read() if os.path.isfile(o + '/RUN.log') else ''


set_late('0'); m.main, m.planted = some, planted
if part == 'flow':                                                  # the whole self-test without the parts run beside it
    m.year_units = m.v8_units = m.v9_units = m.real_test = lambda *a: None
    code = m.selftest()
else:
    t = tempfile.mkdtemp(prefix='part_'); ok = []; code = 0
    c, D, pins = m.planted(t)
    vars(m).update(c); m.PROGS = pins
    m.V7_PIN = m.sha16(c['V7_DIR'] + '/prod_L1_v7_arch.py'); m.ENGINE_PIN = m.sha16(c['L05H'] + '/' + m.ENGINE_REL)
    pin0, pin5 = m.sha16(c['L0H'] + '/MANIFEST.tsv'), m.sha16(c['L05H'] + '/MANIFEST.tsv')
    A = lambda *x: m.cli([D, '--job', '10999', '--l0-pin', pin0, '--l05-pin', pin5] + list(x))
    try:
        if part == 'year':
            m.year_units(t, c, ok)
        elif part == 'real':
            m.real_test(t, ok, c, D, pin0, pin5)
        else:
            getattr(m, part + '_units')(t, c, D, A, log_of, ok)     # v8 holds editions 8 to 18 and 22, v9 editions 9 and 11
    finally:
        for name, good in ok:
            print(('PASS ' if good else 'FAIL ') + name, flush=True)
with open(starts) as f:
    seen = f.read()
print('STARTS %d DELAYED %d' % (len(seen), seen.count('L')), flush=True)
sys.exit(code)
'''


def sha16(data):
    """first 16 hex signs of the sha256 of some bytes"""
    return hashlib.sha256(data).hexdigest()[:16]


def tree(root):
    """every file of a folder: relative path -> sha16 of its bytes"""
    out = {}
    for folder, _, files in os.walk(root):
        for f in files:
            p = Path(folder, f)
            out[p.relative_to(root).as_posix()] = sha16(p.read_bytes())
    return out


def call(*argv):
    """the tool's command line in this process -> (exit code, what it printed)"""
    import layer0_selftest_events as tool

    old, sys.argv, said = sys.argv, ['layer0_selftest_events.py', *map(str, argv)], io.StringIO()
    try:
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = tool.main(sys.argv[1:]) if inspect.signature(tool.main).parameters else tool.main()
    except SystemExit as e:
        code = e.code
    finally:
        sys.argv = old
    return (0 if code is None else code), said.getvalue()


def stage_cli(base, edition, limit=None):
    """the one command of the card, as a child process (for fixtures shared by several tests)"""
    import layer0_selftest_events as tool

    cmd = [sys.executable, '-B', str(tool.__file__), 'stage', '--base', str(base), '--edition', str(edition)]
    cmd += [] if limit is None else ['--wait-limit-s', str(limit)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def vendor_row(home_path, data, change='exact'):
    """one VENDOR.tsv row in the real file's seven columns"""
    return '\t'.join([home_path, home_path.replace('tree/', '', 1), '0' * 16, sha16(data), str(len(data)), change, 'a role']) + '\n'


def small_home(root, program=None, more=None):
    """a planted home: VENDOR.tsv as the real one, the real run_day text (or the one given), two small files, and more files if given"""
    files = {'tree/a/b.tsv': b'x\ty\n\xff\x00\n', PROGRAM: (BASE / PROGRAM).read_bytes() if program is None else program}
    files.update({'layer0.sh': b'#!/bin/bash\necho x\n'}, **(more or {}))
    text = '# VENDOR.tsv: planted\nhome_path\tdev_path\tdev_sha16\thome_sha16\tbytes\tchange\trole\n'
    for rel, body in files.items():
        p = Path(root, rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body)
        text += vendor_row(rel, body, 'patched: x' if rel == PROGRAM else 'exact')
    Path(root, 'VENDOR.tsv').write_text(text, encoding='utf-8')
    return Path(root)


def writable(path):
    """let a test write one file of its own copy in tmp_path (never of the release)"""
    assert BASE not in path.parents
    path.parent.chmod(0o755)
    if path.exists():
        path.chmod(0o644)


GATE_LOOP = '            while time.time() - tg < gs:\n                if os.path.isfile(L(g)):\n'
GATE_IF = "        if getattr(a, 'l05_gate', None):                                                 # edition 17 (G)"
UNSEALED = '                    if not sealed18():  '
ENGINE_TRY = '            try:\n                run.l05_rc = layer05(run, a, D, run.only, py)\n'
LATE = ("            t_late = time.time()\n            while not os.path.exists(L(tday + '/SEAL_%s.tsv' % D)) and time.time() - t_late < 300:\n"
        '                time.sleep(0.1)\n')
WRONG = {  # design, Meanings decided 6, and ruling 1 point 2
    'no_wait': (GATE_LOOP, "            verdict = 'GO'\n" + GATE_LOOP.replace('time.time() - tg < gs', 'False')),  # Example 3
    'no_gate': (GATE_IF, GATE_IF.replace("getattr(a, 'l05_gate', None)", 'False')),  # the same, and the wait line is never logged
    'silent': (WAIT_LINE, 'the engine is here'),  # the awaited line never comes while the run goes on
    'stops_sealed': (UNSEALED, UNSEALED.replace('not sealed18()', 'True')),
    'goes_on_unsealed': (UNSEALED, UNSEALED.replace('not sealed18()', 'False')),
    'engine_late': (ENGINE_TRY, LATE + ENGINE_TRY),
}


def plant_wrong(home, wrong, program=None):
    """a copy of a staged run_day file, beside it, with one wrong program: the place found exactly once before the self-test part"""
    text = Path(home, PROGRAM).read_text(encoding='utf-8')
    cut = text.index(OPENS)
    old, new = WRONG[wrong]
    assert text[:cut].count(old) == 1, (text[:cut].count(old), old)
    rel = program or str(Path(PROGRAM).parent / f'wrong_{wrong}.py')
    writable(Path(home, rel))  # the release is read-only, and so may a staged copy of it be
    Path(home, rel).write_text(text[:cut].replace(old, new) + text[cut:], encoding='utf-8')
    return rel


def start(home, out, part='v8', delay=0, only='.*', held='.*', slow_exit=0, program=PROGRAM, script=None):
    """start a part of a home's self-test (or a script) in a child; its output goes to the file out -> (process, out)"""
    tmp = Path(out).with_suffix('.t')  # short: run_day cuts its PACK PROBE line, which holds this path four times, at 900 characters
    (tmp / 'boards').mkdir(parents=True)
    (tmp / 'scratch').mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(('FAKE_', 'DB2_', 'L05_', 'COV', 'MUTANT', 'PYTHON'))}
    code = str(Path(home, 'tree'))  # the settings of layer0.sh, env_setup
    env.update(TMPDIR=str(tmp), PYTHONDONTWRITEBYTECODE='1', L0_FX=code, L0_SCRATCH=str(tmp / 'scratch'), L0_FOR=str(tmp / 'for'))
    env.update(L0_BOARDS=str(tmp / 'boards'), PK_CODE=code + '/testbed/value_audit/code', L0_SHIM=str(Path(home, 'bin/l0_shim_v1.py')))
    cmd = script or [sys.executable, '-B', '-c', DRIVER, str(Path(home, program)), part, str(delay), only, held, str(slow_exit)]
    with open(out, 'wb') as f:
        return subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env, cwd=tmp), Path(out)


def finish(jobs, limit_s):
    """wait for every started child {name: (process, its output file)} -> {name: (exit code, text, seconds)}; one over the limit: code None"""
    t0, done = time.monotonic(), {}
    while len(done) < len(jobs):
        late = time.monotonic() - t0 > limit_s
        for k, (proc, out) in jobs.items():
            if k in done or (proc.poll() is None and not late):
                continue
            code = proc.poll()
            if code is None:
                proc.kill()
                proc.wait()
            done[k] = (code, out.read_text(encoding='utf-8', errors='replace'), time.monotonic() - t0)
        time.sleep(0.2)
    for _, out in jobs.values():
        shutil.rmtree(out.with_suffix('.t'), ignore_errors=True)
    return done


def lines_of(text):
    """the test lines of a self-test's output -> [(passed, name)], recounted from the text (R9)"""
    return [(m[1] == 'PASS', m[2]) for m in re.finditer(r'^(PASS|FAIL) +(.*)$', text, re.M)]


def line_for(text, key):
    """the one line of a changed test"""
    hit = [x for x in lines_of(text) if x[1].startswith(KEYS[key])]
    assert len(hit) == 1, (key, text[-3000:])
    return hit[0]


def seconds_of(text, key):
    """how long the run of a changed test took, from the driver's own line"""
    return float(re.findall(rf'^RUN {RUNS[key]} took ([0-9.]+) s$', text, re.M)[-1])


def gate_of(text, key):
    """(seconds waited, the gate limit given, is there a GO file) of a gated run, from the driver's own line"""
    waited, limit, there = re.findall(rf'^GATE {RUNS[key]} waited (\S+) limit (\S+) file (\S+)$', text, re.M)[-1]
    return float(waited), limit, there == 'True'
