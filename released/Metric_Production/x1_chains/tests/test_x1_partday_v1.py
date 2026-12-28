#!/usr/bin/env python3
"""test_x1_partday_v1.py (Metric_Production / x1_chains, LAYERS 27 Nov 2026): the opt-in partday command of x1_chains.sh, from this home, on planted
lab days: every refusal (planted faults) comes before any output; the nightly's run still refuses today; a marked part day passes the guards
and its run receipt names the cut. the nightly roots are those of a planted home copy, never the real ones.
  python3 -B tests/test_x1_partday_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)"""
import datetime as dt, glob, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'x1_chains.sh')


NIGHTLY = {}   # the nightly roots of a PLANTED home copy (its settings/SETTINGS_MAC_MINI.env): a guard test never names a real nightly root


def nightly(k):
    return NIGHTLY[k]


def planted_home(W, keys):
    hc = os.path.join(W, 'home_copy'); shutil.copytree(HOME, hc, ignore=shutil.ignore_patterns('.twins', '__pycache__'), symlinks=True)
    for d, ds, fs in os.walk(hc):   # the install is read-only: the copy is made writable first (BL8)
        for x in ds + fs:
            p = os.path.join(d, x)
            if not os.path.islink(p):
                os.chmod(p, os.stat(p).st_mode | 0o200)
    os.chmod(hc, os.stat(hc).st_mode | 0o200)
    for k in keys:
        NIGHTLY[k] = os.path.join(W, 'nightly_' + k.lower()); os.makedirs(NIGHTLY[k])
    open(os.path.join(hc, 'settings', 'SETTINGS_MAC_MINI.env'), 'w').write('# planted nightly\n' + ''.join('%s=%s\n' % (k, v) for k, v in NIGHTLY.items()))
    return os.path.join(hc, os.path.basename(SH))


def refused(o, want):
    """the refusal itself: a line 'REFUSED: ...' naming want (an echoed text that a later check then refuses for another reason is not enough)"""
    return any(l.startswith('REFUSED: ') and want in l for l in o.splitlines())


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_x1_partday_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    now = dt.datetime.now(dt.timezone.utc); D = now.strftime('%Y%m%d'); H = '%02d' % max(1, now.hour)
    lab, stage, out = os.path.join(W, 'lab_days'), os.path.join(W, 'work'), os.path.join(W, 'out')
    for d in (os.path.join(lab, 'day=' + D), stage, os.path.join(W, 'built', 'day=' + D, 'X1.COST')):
        os.makedirs(d)
    ok, bad = [], []

    def check(name, cond, info=''):
        (ok if cond else bad).append(name)
        if not cond:
            print('FAIL %s %s' % (name, str(info)[-500:]))

    def settings(name, **kw):
        d = dict(PYTHON=sys.executable, PYTHON_MAIN=sys.executable, LAB_DAYS=lab, WORK=stage, RECEIPTS=os.path.join(W, 'rec'), R6=os.path.join(W, 'r6'),
                 PACKS=os.path.join(W, 'packs'), TARDIS=os.path.join(W, 'fu'), OUT=out, FORBID='', QUIET='', PAR='1')
        d.update(kw); p = os.path.join(W, name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % kv for kv in d.items()))
        return p

    def entry(*a, sh=SH):
        r = subprocess.run(['/bin/bash', sh] + list(a), capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('CTXG_')})
        return r.returncode, r.stdout + r.stderr

    def runs():
        return sorted(glob.glob(os.path.join(out, 'x1_*')))
    PSH = planted_home(W, ('LAB_DAYS', 'WORK', 'RECEIPTS', 'R6', 'PACKS'))
    s = settings('s.env'); mark = os.path.join(lab, 'day=' + D, 'PART_DAY.json')
    tomorrow = (now + dt.timedelta(days=1)).strftime('%Y%m%d')
    for name, args, want in (('Q1 HH 00', (D, '00'), 'HH 00: 01..23'), ('Q1 HH 24', (D, '24'), 'HH 24: 01..23'), ('Q1 HH 7', (D, '7'), 'HH 7: 01..23'),
                             ('Q2 tomorrow', (tomorrow, '01'), '20260720 .. today'),
                             ('Q2 a cut hour in the future', (D, '23'), 'is in the future') if now.hour < 23 else ('Q2 skipped at 23Z', (D, '00'), 'HH 00'),
                             ('Q5 no PART_DAY.json in day=D', (D, H), 'has no PART_DAY.json')):
        rc, o = entry('partday', s, *args)
        check(name + ': refused (2)', rc == 2 and refused(o, want), o)
    rc, o = entry('partday', settings('s_nl.env', LAB_DAYS=nightly('LAB_DAYS')), D, H, 'NONE', sh=PSH)
    check("Q3 LAB_DAYS = the nightly's: refused (2)", rc == 2 and refused(o, "LAB_DAYS is the nightly's own root"), o)
    for k in ('WORK', 'RECEIPTS', 'R6', 'PACKS'):
        rc, o = entry('partday', settings('s_n%s.env' % k, **{k: nightly(k)}), D, H, 'NONE', sh=PSH)
        check("Q4 %s = the nightly's: refused (2)" % k, rc == 2 and "%s is the nightly's own root" % k in o, o)
    rc, o = entry('partday', settings('s_nod.env', LAB_DAYS=os.path.join(W, 'empty_lab')), D, H, 'NONE')
    check('Q6 no day=D: refused (2)', rc == 2 and refused(o, 'no day=%s' % D), o)
    lk = os.path.join(W, 'lab_link'); os.makedirs(lk); os.symlink(os.path.join(W, 'built', 'day=' + D), os.path.join(lk, 'day=' + D))
    open(os.path.join(W, 'built', 'day=' + D, 'PART_DAY.json'), 'w').write(json.dumps(dict(day=D, cut_hour=int(H))))
    rc, o = entry('partday', settings('s_lk.env', LAB_DAYS=lk), D, H, 'NONE')
    check('Q7 day=D a link to another (built) day: refused (2)', rc == 2 and refused(o, 'is a link'), o)
    rc, o = entry('partday', settings('s_built.env', LAB_DAYS=os.path.join(W, 'built')), D, H, 'NONE')
    check('Q7b a day with X1 parts but marked (planted): passes the marker, refused nowhere else before the run', 'has no PART_DAY.json' not in o, o)
    os.remove(os.path.join(W, 'built', 'day=' + D, 'PART_DAY.json'))
    rc, o = entry('partday', settings('s_built2.env', LAB_DAYS=os.path.join(W, 'built')), D, H, 'NONE')
    check('Q8 a built day (X1 parts there, no PART_DAY.json): refused (2)', rc == 2 and refused(o, 'has no PART_DAY.json'), o)
    open(mark, 'w').write(json.dumps(dict(day=D, cut_hour=int(H) % 23 + 1)))
    rc, o = entry('partday', s, D, H, 'NONE')
    check('Q9 PART_DAY.json of another cut hour: refused (2)', rc == 2 and refused(o, 'does not say day %s, cut_hour %d' % (D, int(H))), o)
    n0 = len(runs())
    rc, o = entry('run', s, D, 'NONE')
    check('Q10 flag off: run of today refused (2), no run folder', rc == 2 and refused(o, 'the day before today') and len(runs()) == n0, o)
    check('Q11 no refusal made a run folder', n0 == 0 or all('_H' in os.path.basename(x) for x in runs()), runs())
    open(mark, 'w').write(json.dumps(dict(day=D, cut_hour=int(H))))
    time.sleep(1.1)   # run folders are named to the second: a run in the same second as Q7b's would be refused as existing
    before = set(runs()); rc, o = entry('partday', s, D, H, 'NONE')
    r = [x for x in runs() if x not in before and os.path.basename(x).startswith('x1_%s_H%s_' % (D, H))]
    inp = open(os.path.join(r[0], 'INPUTS.txt')).read() if r else ''
    check('Q12 a marked part day passes the guards: its run folder x1_<D>_H<HH>_*, the cut in INPUTS.txt and the output',
          len(r) == 1 and ('PART DAY %s: cut %s:00Z' % (D, H)) in inp and ('PART DAY %s: cut %s:00Z' % (D, H)) in o, (r, inp, o))
    check('Q12 chains NONE: the run fails (rc not 0), nothing written into day=D but the marker', rc != 0 and os.listdir(os.path.join(lab, 'day=' + D)) == ['PART_DAY.json'], (rc, o, os.listdir(os.path.join(lab, 'day=' + D))))
    print('%d of %d OK' % (len(ok), len(ok) + len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
