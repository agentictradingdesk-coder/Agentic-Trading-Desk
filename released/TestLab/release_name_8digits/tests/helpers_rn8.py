"""Helpers of the release_name_8digits tests: planted homes, the tool's call, the edition's own functions, planted work_DB2 trees.

Sources: ASK.md (request, design), rulings 1 and 2, answers.toml (the contract), decisions.toml. Nothing here removes or changes a real
folder: release_day() and release_sweep() are only ever given a planted scratch root (rule R6 in the design).
"""

import atexit
import contextlib
import functools
import hashlib
import importlib
import importlib.util
import inspect
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE = Path('${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4')  # the real_sample home, only read
WORK_DB2 = Path('${DATA_DRIVE}/judge_scratch/work_DB2')  # the real_sample folder names, only listed
LSE = Path('${HOME_DIR}/volat_release/TestLab/layer0_selftest_events/LAYER0_SELFTEST_EVENTS_V1_0/src/layer0_selftest_events.py')  # ruling 2
PROGRAM = 'tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py'
NAME_LINE = re.compile(r'^RELEASE_NAME_RE = .*$', re.M)  # the one line of behaviour (line 2732 in LAYER0_V1_2_4)
SWEEP_LINE = r"    rx = re.compile('^' + re.escape(S_) + r'/work_DB2/drivers_(y[0-9]{11})/r2_l0b/([0-9]{8})$')"  # line 2777, must stay
OPENS, ENDS = 'RELEASE_NAME_RE = ', 'FILLKEY_RE = '  # every place to change lies between these two (ruling 2: lines 2732 to 2832)
WRONG_PATTERNS = {  # the two wrong patterns of ruling 2, and a range, which would take 6 and 7 digits too (design, meaning 2)
    'old': "RELEASE_NAME_RE = re.compile(r'^y[0-9]{11}$')",
    'any_length': "RELEASE_NAME_RE = re.compile(r'^y[0-9]+$')",
    'range_5_to_8': "RELEASE_NAME_RE = re.compile(r'^y[0-9]{11,14}$')",
}


# ------------------------------------------------------------------------------------------------------------ homes and files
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


def every_path(root):
    """every folder, file and link under root, links not followed -> relative paths"""
    return {Path(folder, n).relative_to(root).as_posix() for folder, dirs, files in os.walk(root) for n in dirs + files}


def vendor_row(home_path, data, change='exact'):
    """one VENDOR.tsv row in the real file's seven columns"""
    return '\t'.join([home_path, home_path.replace('tree/', '', 1), '0' * 16, sha16(data), str(len(data)), change, 'a role']) + '\n'


def small_home(root, program=None, more=None, rel=PROGRAM):
    """a planted home: VENDOR.tsv in the real form, the real run_day text (or the one given) at rel, two small files, and more if given"""
    files = {'tree/a/b.tsv': b'x\ty\n\xff\x00\n', rel: (BASE / PROGRAM).read_bytes() if program is None else program}
    files.update({'layer0.sh': b'#!/bin/bash\necho x\n'}, **(more or {}))
    text = '# VENDOR.tsv: planted\nhome_path\tdev_path\tdev_sha16\thome_sha16\tbytes\tchange\trole\n'
    for path, body in files.items():
        p = Path(root, path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body)
        text += vendor_row(path, body, 'patched: x' if path == rel else 'exact')
    Path(root, 'VENDOR.tsv').write_text(text, encoding='utf-8')
    return Path(root)


def scratch(prefix):
    """a temp folder of this test run, removed once at its end"""
    t = tempfile.mkdtemp(prefix=prefix)
    atexit.register(shutil.rmtree, t, ignore_errors=True)
    return Path(t).resolve()


# ------------------------------------------------------------------------------------------------------------ the tool's calls
def call(*argv):
    """the tool's command line in this process -> (exit code, what it printed)"""
    tool = importlib.import_module('release_name_8digits')
    old, sys.argv, said = sys.argv, ['release_name_8digits.py', *map(str, argv)], io.StringIO()
    try:
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = tool.main(sys.argv[1:]) if inspect.signature(tool.main).parameters else tool.main()
    except SystemExit as e:
        code = e.code
    finally:
        sys.argv = old
    return (0 if code is None else code), said.getvalue()


def stage(base, edition):
    """one staging that must succeed -> its STAGED line"""
    code, said = call('stage', '--base', base, '--edition', edition)
    assert code == 0, said
    return next(x for x in said.splitlines() if x.startswith('STAGED'))


def stage_lse(base, edition):
    """the released layer0_selftest_events on a base, as its own command"""
    cmd = [sys.executable, '-B', str(LSE), 'stage', '--base', str(base), '--edition', str(edition)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    assert r.returncode == 0, r.stdout + r.stderr


# ------------------------------------------------------------------------------------------------------ the edition's functions
def load(home):
    """a home's run_day file as a module, with the settings layer0.sh gives it (lines 51 to 53), its scratch root a planted folder"""
    t = scratch('rn8_env_')
    keep, no_byte_code = dict(os.environ), sys.dont_write_bytecode
    code = str(Path(home, 'tree'))
    os.environ.update(L0_FX=code, L0_SCRATCH=str(t / 'S'), L0_FOR=str(t / 'for'), L0_BOARDS=str(t / 'boards'))
    os.environ.update(PK_CODE=code + '/testbed/value_audit/code', L0_SHIM=str(Path(home, 'bin/l0_shim_v1.py')))
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location('run_day_of_' + t.name, Path(home, PROGRAM))
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = no_byte_code
        os.environ.clear()
        os.environ.update(keep)
    return mod


@functools.lru_cache(maxsize=None)
def small_edition():
    """one edition of the small planted home, shared by the tests that only read it or load it -> (home, edition)"""
    t = scratch('rn8_small_')
    home = small_home(t / 'home')
    stage(home, t / 'ed')
    return home, t / 'ed'


@functools.lru_cache(maxsize=None)
def edition_module():
    return load(small_edition()[1])


@functools.lru_cache(maxsize=None)
def base_module():
    return load(small_edition()[0])


def plant_text(home, to, change):
    """a copy of a home whose run_day text went through change(), which must change it"""
    shutil.copytree(home, to)
    p = Path(to, PROGRAM)
    old = p.read_text(encoding='utf-8')
    new = change(old)
    assert new != old
    p.chmod(0o644)
    p.write_text(new, encoding='utf-8')
    return Path(to)


def wrong_pattern(which):
    """a change of text: the run name's pattern replaced by a wrong one, found exactly once"""
    def change(text):
        assert len(NAME_LINE.findall(text)) == 1
        return NAME_LINE.sub(lambda _: WRONG_PATTERNS[which], text)
    return change


def widened_sweep(text):
    """a change of text: the sweep sees 8-digit names too (design, meanings 3 and 4: it must not)"""
    assert text.count(SWEEP_LINE) == 1
    return text.replace(SWEEP_LINE, SWEEP_LINE.replace('y[0-9]{11}', 'y(?:[0-9]{11}|[0-9]{14})'))


# ------------------------------------------------------------------------------------------------------------ planted work_DB2
def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def plant_day(root, day, name, members=('A1', 'C1')):
    """what a published day leaves, in the folder names of the real work_DB2: one cache (100 bytes), one links_ folder a member (the first
    holds a file of its own, 200 bytes; every other one a hard link to a pack), the test day, a pickle, the published file
    -> the folders that may be removed, as paths, in the order of the contract"""
    work, job = root / 'S/work_DB2', name[1:-6]
    put(work / f'drivers_{name}/r2_l0b/{day}/A1.tsv.gz', b'A1' * 10)
    put(work / f'drivers_{name}/judge_scratch/work_XDAY/cache/{day}/x.pkl', b'c' * 100)
    put(work / f'{day}_{name}/pickles/lvfill/K/{day}.pkl.gz', b'f' * 50)
    put(root / f'packs/{day}_{name}.npz', b'q' * 70)
    folders = [work / f'drivers_{name}/judge_scratch/work_XDAY/cache']
    for i, m in enumerate(members):
        folder = work / f'{day}_{name}/links_{m}_{job}_r2'
        if i == 0:
            put(folder / 'trades_v1/BTC/p.npz', b'p' * 200)
        else:
            folder.mkdir(parents=True)
            os.link(root / f'packs/{day}_{name}.npz', folder / 'q.npz')
        folders.append(folder)
    (root / f'Y/l0b/{day}_r1').mkdir(parents=True, exist_ok=True)
    os.link(work / f'drivers_{name}/r2_l0b/{day}/A1.tsv.gz', root / f'Y/l0b/{day}_r1/A1_{name}.tsv.gz')
    return [str(f) for f in folders]


def under(root, folders):
    """the paths of every_path(root) that are one of the folders or lie in one"""
    rel = [Path(f).relative_to(root).as_posix() for f in folders]
    return {p for p in every_path(root) if any(p == r or p.startswith(r + '/') for r in rel)}


def year_days(root, rows):
    """YEAR_DAYS.tsv of the planted year in the form the self-test plants: rows of (day, verdict, run name)"""
    text = '# YEAR_DAYS\nutc\tday\ttag\tverdict\tseal_sha16\tfiles\tbytes\ttest_day\tjob\tnote\n'
    for day, verdict, name in rows:
        text += f'2026-10-15T00:00:00Z\t{day}\tr1\t{verdict}\t-\t-\t-\t{root}/S/work_DB2/drivers_{name}/r2_l0b/{day}\t{name[1:-6]}\t-\n'
    put(root / 'Y/YEAR_DAYS.tsv', text.encode())


# ------------------------------------------------------------------------------------------------------------ whole self-tests
def start_selftest(home, out):
    """the run_day file of a home with --selftest, as layer0.sh line 116 runs it, in a child; its output goes to the file out"""
    tmp = Path(out).with_suffix('.t')  # short: the program cuts a line that holds this path four times
    (tmp / 'boards').mkdir(parents=True)
    (tmp / 'scratch').mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(('FAKE_', 'DB2_', 'L05_', 'COV', 'MUTANT', 'PYTHON'))}
    code = str(Path(home, 'tree'))
    env.update(TMPDIR=str(tmp), PYTHONDONTWRITEBYTECODE='1', L0_FX=code, L0_SCRATCH=str(tmp / 'scratch'), L0_FOR=str(tmp / 'for'))
    env.update(L0_BOARDS=str(tmp / 'boards'), PK_CODE=code + '/testbed/value_audit/code', L0_SHIM=str(Path(home, 'bin/l0_shim_v1.py')))
    with Path(out).open('wb') as f:
        cmd = [sys.executable, '-B', str(Path(home, PROGRAM)), '--selftest']
        return subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env, cwd=tmp), Path(out)


def finish(jobs, limit_s):
    """wait for every started child {key: (process, output file)} -> {key: (exit code, text, seconds)}; one over the limit: code None"""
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


def verdicts(text):
    """the PASS and FAIL lines of a self-test's output, the indented ones of the cuts too -> [(passed, name)], recounted from the text"""
    return [(m[1] == 'PASS', m[2]) for m in re.finditer(r'^ *(PASS|FAIL) +(.*)$', text, re.M)]
