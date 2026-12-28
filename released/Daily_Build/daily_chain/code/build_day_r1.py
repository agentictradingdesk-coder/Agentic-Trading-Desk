#!/usr/bin/env python3
"""build_day_r1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026; a rule of the owner: every tool runs from the release folder alone): THE ONE SUPERVISOR of day D from this home = build_day_v3 (this home's exact copy, pinned eca1287c5f64ef38; it imports the
copies of build_day_v2 1942df0dcb86968f and build_day_v1 fa03a411653060f6: order, gates, lanes, lint, repairs, resume, end) with three
things this home hands out, nothing else:
  gen         the day's jobs by daily_day_r1 (daily_day_v12's texts made to run this home's copies; a text that would still run dev code
              STOPS), the PCT stage and write texts written beside the LAB step as v3 does (cfg.tj/<D>, the data folder);
  marker      this home's copy of built_marker_v2 (7c15eeb875e01fd6, the file the dev chain runs);
  after_built this home's copies of file_hl_v4 (with this home's template HL_LIVE_DAY_R1: the sync from the hl_download install) and
              file_intel_v4 (its two templates from this home's tree, the same bytes as the dev chain's).
Every other root is build_day_v1's (the data: notes, receipts, the board, the runner, the stores). Run it with this home's shim on
(daily_chain.sh supervise does), so the copies' own reads of each other's dev paths are read from the tree.
  python3 -B build_day_r1.py <D> [--dry]"""
import argparse, datetime, hashlib, os, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE); TREE = os.path.join(HOME, 'tree'); TPL = os.path.join(HOME, 'templates')
sys.path.insert(0, os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'build_day_v3'))
import build_day_v3 as V3                                                           # noqa: E402
sys.path.insert(0, HERE)
import daily_day_r1 as R1                                                           # noqa: E402

B = V3.B
PIN_V3 = 'eca1287c5f64ef38'
DCT = os.path.join(TREE, 'team', 'LAYERS', 'tools', 'daily_chain_v1')
BM = os.path.join(DCT, 'built_marker_v2.py')
FH = os.path.join(DCT, 'file_hl_v4.py')
FI = os.path.join(DCT, 'file_intel_v4.py')
HLT = os.path.join(TPL, 'HL_LIVE_DAY_R1.job.sh'); HLPIN = '802300f003380b6a'
IT = os.path.join(TREE, 'team', 'LAYERS', 'jobs', 'daily_go_v6')


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def check_pin():
    V3.check_pin()
    if s16(V3.__file__) != PIN_V3:
        raise SystemExit('STOP: build_day_v3 is %s, not %s (build_day_r1 is made on that text)' % (s16(V3.__file__), PIN_V3))
    if s16(HLT) != HLPIN:
        raise SystemExit('STOP: %s is %s, not %s' % (HLT, s16(HLT), HLPIN))


def gen_jobs(D, cfg, dry=False):
    """daily_day_r1.build(D): [(J, lane, tag, text)], the notes, (JL, the LAB step); the PCT stage and write texts into cfg.tj/<D>/"""
    x, JL, lab, extra = R1.build(D, cfg.p(cfg.runner), dry)
    if not dry:
        d = cfg.p(os.path.join(cfg.tj, D)); os.makedirs(d, exist_ok=True)
        for name, text in extra:
            p = os.path.join(d, name)
            if not os.path.exists(p):
                with open(p, 'x') as f:
                    f.write(text)
    return list(x.jobs), list(x.notes), (JL, lab)


def run_marker(cfg, D):
    """this home's built_marker_v2 of D: (BUILT_<D>.ok there, its last line)"""
    r = subprocess.run([sys.executable, '-B', BM, D], capture_output=True, text=True)
    ok = os.path.isfile(cfg.p(os.path.join(cfg.built, 'BUILT_%s.ok' % D)))
    return ok, (r.stdout.strip().split('\n') or ['-'])[-1][:300]


def file_hl_intel(cfg, D):
    out = []
    for p, extra in ((FH, ['--tpl', HLT, '--tpin', HLPIN]),
                     (FI, ['--tpl', os.path.join(IT, 'INTEL_DAY_V2.job.sh'), '--rtpl', os.path.join(IT, 'INTEL_REBUILD_V2.job.sh')])):
        r = subprocess.run([sys.executable, '-B', p, '--day', D] + extra, capture_output=True, text=True)
        out.append('%s: rc %d %s' % (os.path.basename(p), r.returncode, (r.stdout.strip().split('\n') or ['-'])[-1][:250]))
    return out


def Cfg(**kw):
    d = dict(gen=gen_jobs, marker=run_marker, after_built=file_hl_intel)
    d.update(kw)
    return V3.Cfg(**d)


def main(argv):
    check_pin()
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args(argv)
    y = B.S(datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(1))
    if not (len(a.D) == 8 and a.D.isdigit() and '20261028' <= a.D <= y):
        raise SystemExit('D must be 20261028..%s (over): refused' % y)
    return B.run(a.D, Cfg(), a.dry)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
