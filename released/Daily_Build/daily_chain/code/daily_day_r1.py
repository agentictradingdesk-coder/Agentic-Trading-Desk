#!/usr/bin/env python3
"""daily_day_r1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026; a rule of the owner: every tool runs from the release folder alone): THE DAY'S JOBS from this home = daily_day_v12 (this home's exact copy tree/team/LAYERS/scripts/daily_v12/daily_day_v12.py,
pinned 096356364dbbc3f3; it imports the copies of v11 and v10) with two things done to its texts, nothing else:
  1. the steps that have their own Daily_Build install (BODIES) keep v12's head byte for byte (the header, the temp line, the gate the
     supervisor reads) and get this home's body that calls that install's current (templates/<STEP>_R1_BODY.sh, pinned);
  2. every text is made to run this home's copies (code/rewrite_r1.py: every dev path of a copy this home holds -> this install's tree),
     then checked: a text that would still run dev code STOPS the build by name (rewrite_r1.left), so no day runs half from the dev tree.
Run it with this home's shim on (bin/dcsite, DC_TREE): the copies' own reads of other copies' dev paths are then read from the tree too.
  build(D, runner, dry, pins=None) -> (x, JL, lab, extra)   as daily_day_v12.build, the texts made as above
  python3 -B daily_day_r1.py <D> [<out folder>]              the dry plan (tags, lanes) and each text's check; the texts into <out folder>"""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE); TREE = os.path.join(HOME, 'tree'); TPLD = os.path.join(HOME, 'templates')
sys.path.insert(0, HERE)
import rewrite_r1 as RW                                                             # noqa: E402
sys.path.insert(0, os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'daily_v12'))
import daily_day_v12 as V12                                                         # noqa: E402

PIN12 = '096356364dbbc3f3'
BODIES = {'feedday': ('FEEDDAY_R1_BODY.sh', 'd9b94343b46a4e51'), 'dlinv': ('DLINV_R1_BODY.sh', '9fb7219a081a81a1'),   # step -> (this home's body, its pin)
          'pull_g_m': ('PULL_GM_R1_BODY.sh', 'de0c76018e2595d7'), 'pull_f': ('PULL_F_R1_BODY.sh', '9d4b33fe493a0018')}
HEADJ = re.compile(r'^J=\d+(;|$)', re.M)                                        # 'J=<id>;' (feedday, pull_f) or 'J=<id>' alone (dlinv, pull_g_m)


def s16b(b):
    return hashlib.sha256(b).hexdigest()[:16]


def check_pin():
    a = s16b(open(V12.__file__, 'rb').read())
    if a != PIN12:
        raise SystemExit('STOP: daily_day_v12 is %s, not %s (daily_day_r1 is made on that text)' % (a, PIN12))


def body(name, pin):
    b = open(os.path.join(TPLD, name), 'rb').read()
    if s16b(b) != pin:
        raise SystemExit('STOP: templates/%s is %s, not %s' % (name, s16b(b), pin))
    return b.decode('utf-8')


def to_install(tag, text, J, D, ids):
    """a step with its own install: v12's head (to the first J= line) + this home's body; any other step unchanged.
    ids: tag -> J of the day's steps (a pull's body names its download list's id, @JDL@, as its head's gate does)"""
    if tag not in BODIES:
        return text
    m = HEADJ.search(text)
    if not m:
        raise SystemExit('STOP: the %s text has no J= line (its head cannot be kept)' % tag)
    b = body(*BODIES[tag]).replace('@J@', str(J)).replace('@D@', D)
    if '@JDL@' in b:
        if 'dlinv' not in ids:
            raise SystemExit('STOP: the %s body needs the day\'s download list (dlinv), and the day has none' % tag)
        if 'JOB%d.log' % ids['dlinv'] not in text[:m.start()]:
            raise SystemExit('STOP: the %s head does not wait for the download list J%d (its gate names another id)' % (tag, ids['dlinv']))
        b = b.replace('@JDL@', str(ids['dlinv']))
    return text[:m.start()] + b


def mapped(tag, text, cx, have):
    t = RW.map_text(text, tag, cx, have)
    bad = RW.left(t, cx)
    if bad:
        raise SystemExit('STOP: the %s text would still run dev code: %s' % (tag, '; '.join('%s (%s)' % b for b in bad[:3])))
    return t


def build(D, runner, dry, pins=None):
    check_pin()
    x, JL, lab, extra = V12.build(D, runner, dry, pins)
    cx = os.path.realpath(TREE); have = RW.tree_have(cx)
    ids = dict((tag, J) for J, lane, tag, text in x.jobs)
    x.jobs[:] = [(J, lane, tag, mapped(tag, to_install(tag, text, J, D, ids), cx, have)) for J, lane, tag, text in x.jobs]
    lab = mapped('lab_sweep', lab, cx, have)
    extra = [(name, mapped(name, text, cx, have)) for name, text in extra]
    return x, JL, lab, extra


def main(argv):
    D = argv[0]; out = argv[1] if len(argv) > 1 else None
    x, JL, lab, extra = build(D, V12.DD.mac2here(V12.V11.RUNM), True)
    if out:
        os.makedirs(out)
    for J, lane, tag, text in x.jobs:
        print('DRY %-11s %s J%d (%d lines; no dev code)%s' % (tag, lane, J, text.count('\n'), ' install body' if tag in BODIES else ''))
        if out:
            open(os.path.join(out, '%s.job.sh' % tag), 'x').write(text)
    print('DRY lab_sweep J%d (%d lines; no dev code); extra %s' % (JL, lab.count('\n'), ' '.join(n for n, t in extra)))
    if out:
        open(os.path.join(out, 'lab_sweep.job.sh'), 'x').write(lab)
        for n, t in extra:
            open(os.path.join(out, 'extra_' + n), 'x').write(t)
    for n in x.notes:
        print('NOTE ' + n)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
