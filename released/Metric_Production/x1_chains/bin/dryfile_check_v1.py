#!/usr/bin/env python3
"""dryfile_check_v1.py (Metric_Production / x1_chains V1.0, LAYERS 30 Oct 2026): the jobs the tool's chains_v10 files run from this home.
On a temp runner, work root and lab days (never the real ones), it asks the tool's chains_v10 for the job texts of a plan (COMBO3, FLOWX),
a light launch (LIQX) and a b (POSX1), --dry (nothing filed), and checks each text:
  J1 its first line sources this home's bin/x1_env.sh with the settings (the pythons, stores and isolation come from there)
  J2 FX is this home's tree/; every path it names under a FORBID root lies in this home, the settings file or a root the settings name
  J3 no machine python left (neither of the settings' two pythons, nor the two the nightly's jobs named): the jobs use $PY, the traps "$PYM"
  J4 the traps re-call the tool's own chains_v10 (this home's tree), never the dev tree's
  J5 FLOWX's job exports VOLAT_AGGTRADES from the settings (AGGTRADES), the others do not
  J6 no taskpolicy, no forbidden verb (rm, sleep, git, sudo, dd, timeout)
  python3 -B dryfile_check_v1.py <scratch dir (new)>      (after x1_env.sh: X1T_* in the environment) exit 0 = all OK"""
import contextlib, io, os, re, sys, types

W = os.path.realpath(sys.argv[1]); os.makedirs(W)
HOME = os.environ['X1T_HOME']; TREE = os.environ['X1T_TREE']
FORBID = [p for p in os.environ.get('CTXG_FORBID', '').split(':') if p]   # x1_env.sh sets it when the settings name FORBID
for k, d in (('X1T_WORK', 'work'), ('X1T_LAB_DAYS', 'lab_days'), ('X1T_RUNNER', 'runner'), ('X1T_RECEIPTS', 'receipts')):
    os.environ[k] = os.path.join(W, d); os.makedirs(os.environ[k])
for ln in ('Q_V12', 'Q_V14', 'Q_V15', 'Q_V16', 'Q_V17'):
    os.makedirs(os.path.join(W, 'runner', ln, 'IN'))
os.makedirs(os.path.join(W, 'runner', 'job_claims'))
sys.path.insert(0, os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'producers_v6'))
import chains_v10 as C  # noqa: E402

def dry(cmd, P, D1=20261028, D2=20261028, **kw):
    a = types.SimpleNamespace(cmd=cmd, P=P, D1=D1, D2=D2, frm=D1, to=D2, only=kw.get('only', ''), split=kw.get('split', 'BOOKX,COST,FLOWX'), block=10,
                              workers=1, cap_mb=0, parts=13, cap=2, dry=True, quota=3, tardis=C.TARDIS, runner=os.environ['X1T_RUNNER'], code=C.FX + '/team/PRODUCERS/code')
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        {'plan': C.plan, 'launch': C.launch, 'file_b': C.file_b}[cmd](a)
    return o.getvalue()

texts = {'plan COMBO3': dry('plan', 'COMBO3'), 'plan FLOWX': dry('plan', 'FLOWX'), 'launch LIQX': dry('launch', None, only='LIQX', split=''),
         'file_b POSX1': dry('file_b', 'POSX1')}
env = '. %s %s\n' % (os.environ['X1T_ENV'], os.environ['X1T_SETTINGS'])
NAMED = [HOME, os.environ['X1T_SETTINGS']] + [p for k in ('X1T_WORK', 'X1T_LAB_DAYS', 'X1T_RUNNER', 'X1T_RECEIPTS', 'X1T_TARDIS', 'X1T_TARDIS_UNION', 'X1T_AGGTRADES',
         'X1T_R6', 'X1T_ROSTERS', 'VOLAT_METRICS', 'VOLAT_DERIBIT', 'VOLAT_STORE', 'VOLAT_PACKS') for p in os.environ.get(k, '').split(':') if p]


def under(p, roots):
    return any(p == r or p.startswith(r.rstrip('/') + '/') for r in roots)


res = []
for k, t in texts.items():
    body = t.split('\n', 1)[1] if t.startswith('DRY ') else t
    outside = [x for x in re.findall(r'/[^\s\'"]+', body) if under(x, FORBID) and not under(x, NAMED)]
    res.append(('J1 %s: sources the home\'s x1_env.sh with the settings first' % k, body.startswith(env)))
    res.append(('J2 %s: FX is the home tree; nothing under FORBID (%s) outside the home and the settings\' roots%s' % (k, ':'.join(FORBID) or 'EMPTY', (': ' + ' '.join(outside[:3])) if outside else ''),
                bool(FORBID) and ('FX=%s\n' % TREE) in body and not outside))
    res.append(('J3 %s: no machine python left' % k, os.environ['PY'] not in body and os.environ['PYM'] not in body and 'Frameworks/Python' not in body and 'venvs/analyst' not in body))
    if 'trap ' in body:
        res.append(('J4 %s: the trap re-calls the home\'s chains_v10 with "$PYM"' % k, ('"$PYM" -B %s/team/LAYERS/scripts/producers_v6/chains_v10.py' % TREE) in body))
    res.append(('J5 %s: VOLAT_AGGTRADES from the settings for FLOWX only' % k, (('export VOLAT_AGGTRADES=%s\n' % os.environ['X1T_AGGTRADES']) in body) == ('FLOWX' in k)))
    res.append(('J6 %s: no taskpolicy, no forbidden verb' % k, 'taskpolicy' not in body and not C.BAD.search(body)))
for n, ok in res:
    print(('OK   ' if ok else 'FAIL ') + n)
bad = [n for n, ok in res if not ok]
print('%d of %d OK' % (len(res) - len(bad), len(res)))
sys.exit(0 if not bad else 3)
