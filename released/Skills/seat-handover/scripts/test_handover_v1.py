#!/usr/bin/env python3
"""Planted tests for handover_v1.py (PLAN_HANDOVER_IMPL_20261105 section 9, builds 1 to 3, 6 and 7). Run: python3 -B test_handover_v1.py (prints RESULT ALL PASS); V1.4 adds a planted test for each GPT fault F1 to F9"""
import datetime, json, os, re, subprocess, sys, tempfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handover_v1.py')
PASS, FAIL = [], []


def utc(dt=0):
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=dt)).strftime('%Y-%m-%dT%H:%M:%SZ')


def base_env():
    """The caller's own HANDOVER_SESSION (SKILL says export it) must never leak into the planted runs."""
    return {k: v for k, v in os.environ.items() if k not in ('HANDOVER_SESSION', 'HANDOVER_RELEASE')}


def run(root, *a, env=None):
    e = dict(base_env(), HANDOVER_ROOT=root, **(env or {}))
    r = subprocess.run([sys.executable, '-B', TOOL] + list(a), capture_output=True, text=True, env=e, timeout=60)
    return r.returncode, r.stdout + r.stderr


def run_patched(root, patch, *a, env=None):
    """GPT F3/F4: deterministic fault injection and race interleaving on the exact module, no hooks in the tool."""
    code = 'import os, sys\nsys.path.insert(0, %r)\nimport handover_v1 as h\n%s\nsys.argv = ["handover_v1.py"] + %r\nh.main()\n' % (
        os.path.dirname(TOOL), patch, list(a))
    e = dict(base_env(), HANDOVER_ROOT=root, **(env or {}))
    r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, env=e, timeout=60)
    return r.returncode, r.stdout + r.stderr


def files(d):
    return {os.path.join(p, f): os.path.getmtime(os.path.join(p, f)) for p, _, fs in os.walk(d) for f in fs}


def ok(name, cond, out=''):
    (PASS if cond else FAIL).append(name)
    if not cond:
        print('FAIL %s\n%s' % (name, out[-600:]))


def state(**over):
    st = {'seat': 'TST', 'updated_utc': utc(-5), 'goal': {'owner_words': 'test it on august', 'utc': '2026-11-04T17:11Z', 'success': 'V1 holds'},
          'intent': ['holdout safety first'], 'work_on': ['A'], 'closed': ['Sep 2026', 'second strategy'],
          'task': {'id': 'K1', 'aim': 'a', 'done_test': 'd'}, 'next': {'command': 'echo NEXT', 'expect': 'NEXT'},
          'if_blocked': 'ask the lead within 30 min', 'blocked': '', 'open_question': {'to': 'the owner', 'text': 'q', 'utc': '2026-11-05T07:21Z'},
          'decisions': [], 'misreadings': ['m'], 'contingencies': [{'if': 'the next command fails', 'then': 'repair inside the task or ask the lead'}],
          'smoke': {'command': 'echo SMOKE PASS', 'expect': 'SMOKE PASS'}, 'links': {'thread': 'THREAD.md'}}
    st.update(over)
    return st


def plant():
    r = tempfile.mkdtemp(prefix='ho_')
    os.makedirs(os.path.join(r, 'team', 'SKILLS', 'seat-handover'))
    os.makedirs(os.path.join(r, 'team', 'TST'))
    os.makedirs(os.path.join(r, 'hb'))
    for d in ('team/RESEARCH/PROCESS', 'team/RESEARCH/plans', 'team/RESEARCH/STRATEGIES', 'team/RESEARCH/KNOWLEDGE'):
        os.makedirs(os.path.join(r, d))
    open(os.path.join(r, 'team', 'START_HERE.md'), 'w').write('core\n')
    open(os.path.join(r, 'team', 'SKILLS', 'seat-handover', 'SEATS.tsv'), 'w').write('seat\tkind\thome\tboard\tcore\nTST\tlead\tteam/TST\thb/TST.txt\tyes\nSLP\tchecker\tteam/SLP\thb/SLP.txt\tyes\n')
    os.makedirs(os.path.join(r, 'team', 'SLP'))
    json.dump({'seat': 'SLP', 'doing': 'checking metric meanings', 'handover': {'next': ['python3 check.py'], 'blocked_on': []}}, open(os.path.join(r, 'team', 'SLP', 'agent.json'), 'w'))
    open(os.path.join(r, 'team', 'SLP', 'HANDOVER_SLP_V9.md'), 'w').write('h9\n'); open(os.path.join(r, 'team', 'SLP', 'HANDOVER_SLP_V10.md'), 'w').write('h10\n')
    open(os.path.join(r, 'hb', 'SLP.txt'), 'w').write('%s SLP last words before sleeping\n' % utc(-3000))
    open(os.path.join(r, 'team', 'SKILLS', 'seat-handover', 'SKILL.md'), 'w').write('---\nname: seat-handover\ndescription: test\n---\n')
    open(os.path.join(r, 'hb', 'TST.txt'), 'w').write('%s TST hello\n' % utc(-200))
    open(os.path.join(r, 'team', 'TST', 'THREAD.md'), 'w').write('t\n')
    json.dump(state(), open(os.path.join(r, 'team', 'TST', 'STATE.json'), 'w'))
    rr = os.path.join(r, 'orch1_20260817', 'runner')
    for d in ('job_claims', 'Q_CHAIN/DONE', 'Q_CHAIN/RUN', 'Q_CHAIN/logs'):
        os.makedirs(os.path.join(rr, d))
    open(os.path.join(rr, 'job_claims', 'J100.claim'), 'w').write('TST_lane\t%s\n' % utc(-60))
    open(os.path.join(rr, 'Q_CHAIN', 'DONE', '100_x.job.sh'), 'w').write('#\n')
    open(os.path.join(rr, 'Q_CHAIN', 'logs', '100_x.log'), 'w').write('job 100 rc 0\n')
    open(os.path.join(rr, 'job_claims', 'J102.claim'), 'w').write('TST_lane\t%s\n' % utc(-30))
    open(os.path.join(rr, 'Q_CHAIN', 'DONE', '102_x.job.sh'), 'w').write('#\n')
    open(os.path.join(rr, 'Q_CHAIN', 'logs', '102_x.log'), 'w').write('job 102 rc 2\nunrelated rc 0\n')
    open(os.path.join(rr, 'job_claims', 'J103.claim'), 'w').write('TST_lane\t%s\n' % utc(-20))
    open(os.path.join(rr, 'Q_CHAIN', 'DONE', '103_x.job.sh'), 'w').write('#\n')
    open(os.path.join(rr, 'Q_CHAIN', 'logs', '103_x.status'), 'w').write('job 103 rc 2\n')
    os.makedirs(os.path.join(r, 'team', 'RESEARCH', 'PLAYGROUND', 'tools', 'PGX', 'receipts', 'R1', 'J103'))
    open(os.path.join(r, 'team', 'RESEARCH', 'PLAYGROUND', 'tools', 'PGX', 'receipts', 'R1', 'J103', 'JOB_RESULT.txt'), 'w').write('job 103 rc 0\n')
    open(os.path.join(rr, 'job_claims', 'J101.claim'), 'w').write('TST_lane\t%s\n' % utc(-10))
    open(os.path.join(rr, 'job_claims', 'J90.claim'), 'w').write('TST_lane\t%s\n' % utc(-5 * 1440))
    open(os.path.join(rr, 'Q_CHAIN', 'RUN', '90_old.job.sh'), 'w').write('#\n')
    open(os.path.join(rr, 'Q_CHAIN', 'RUN', '101_x.job.sh'), 'w').write('#\n')
    return r


def main():
    r = plant()
    home = os.path.join(r, 'team', 'TST')
    sp = os.path.join(home, 'STATE.json')
    ev = os.path.join(home, 'STATE_EVENTS.jsonl')
    S1, S2 = {'HANDOVER_SESSION': 'S1'}, {'HANDOVER_SESSION': 'S2'}
    c, o = run(r, 'state', 'check', 'TST'); ok('check passes a good state', c == 0, o)
    json.dump(state(misreadings=['x' * 3200]), open(sp, 'w')); c, o = run(r, 'state', 'check', 'TST'); ok('over 3 KB refused', c == 1 and 'over 3072' in o, o)
    st = state(); del st['intent']; json.dump(st, open(sp, 'w')); c, o = run(r, 'state', 'check', 'TST'); ok('missing field refused', c == 1 and 'missing field intent' in o, o)
    json.dump(state(updated_utc=utc(30)), open(sp, 'w')); c, o = run(r, 'state', 'check', 'TST'); ok('typed future time refused', c == 1 and 'later than the clock' in o, o)
    json.dump(state(), open(sp, 'w'))
    c, o = run(r, 'state', 'set', 'TST', 'updated_utc', '"2026-01-01T00:00:00Z"'); ok('set updated_utc refused', c == 1, o)
    c, o = run(r, 'state', 'set', 'TST', 'task.aim', 'new aim'); ok('set works and logs', c == 0 and 'task.aim' in open(os.path.join(home, 'STATE_LOG.tsv')).read(), o)
    evs = [json.loads(l) for l in open(ev)]
    ok('F3 first write makes a genesis event then a full event', evs[0]['field'] == 'GENESIS' and evs[-1]['state']['task']['aim'] == 'new aim', str(evs)[:300])
    for i in range(6):
        run(r, 'state', 'decide', 'TST', 'decision %d' % i, utc(-100 + i))
    ok('decide keeps last 5 ids', len(json.load(open(sp))['decisions']) == 5)
    ok('revision counts every save', json.load(open(sp)).get('revision', 0) >= 7)
    did = json.load(open(sp))['decisions'][0]
    c, o = run(r, 'state', 'supersede', 'TST', did, 'replaced by a later ruling'); ok('supersede works', c == 0, o)
    c, o = run(r, 'op', 'intent', 'TST', 'OP7', 'no prefix'); ok('F5 op id without the seat prefix refused', c == 1 and 'TST-OP1' in o, o)
    c, o = run(r, 'op', 'intent', 'TST', 'TST-OP7', 'submit August rerun'); ok('op intent logged', c == 0, o)
    c, o = run(r, 'op', 'intent', 'TST', 'TST-OP8', 'second job'); ok('op intent 2 logged', c == 0, o)
    q = os.path.join(r, 'orch1_20260817', 'runner', 'Q_CHAIN', 'RUN')
    open(os.path.join(q, '101_x.job.sh'), 'w').write('# OP: TST-OP7\n')
    run(r, 'op', 'intent', 'TST', 'TST-OP1', 'third'); open(os.path.join(q, '101_y.job.sh'), 'w').write('# OP: TST-OP10\n')
    run(r, 'op', 'intent', 'TST', 'TST-OP9', 'fourth')
    open(os.path.join(q, '101_z.job.sh'), 'w').write('# OP: TST-OP9\n'); open(os.path.join(q, '101_w.job.sh'), 'w').write('#OP:TST-OP9\n')
    c, o = run(r, 'agents', 'register', 'TST', 'A1', 'brief x'); ok('agent id without seat prefix refused', c == 1, o)
    c, o = run(r, 'agents', 'register', 'TST', 'TST-A1', 'brief x'); ok('agent registered', c == 0, o)
    before = files(r)
    c, o = run(r, 'takeover', 'TST')
    ok('F1 takeover writes nothing anywhere', files(r) == before and c == 0, o[-300:])
    ok('brief shows the finished job DONE', '100 TST_lane Q_CHAIN/DONE rc 0 VERIFIED' in o, o)
    ok('F6 an explicit failure is not overridden by an unbound rc 0', '102 TST_lane Q_CHAIN/DONE rc 2 FAILED' in o, o)
    ok('F6 a failure in the log and rc 0 in a receipt is FAILED with CONFLICT, never VERIFIED', '103 TST_lane Q_CHAIN/DONE rc 2 FAILED (CONFLICT: also rc 0)' in o, o)
    ok('an in-flight job older than 48 h is still shown', '90 TST_lane Q_CHAIN/RUN not finished' in o, o)
    ok('brief shows the running job and the agent', '101 TST_lane Q_CHAIN/RUN' in o and 'TST-A1 LIVE' in o, o)
    ok('brief under 12 KB', len(o.encode()) <= 12288, str(len(o)))
    ok('brief lists all IN_FORCE decisions but the superseded one', o.count('decision ') == 5 and did not in o.split('Owner decisions IN FORCE')[1].split('##')[0], o)
    ok('op with a job found; op without a job IN_DOUBT', 'TST-OP7 submit August rerun -> Q_CHAIN/RUN/101_x.job.sh' in o and 'TST-OP8 second job -> IN_DOUBT' in o, o)
    ok('F5 TST-OP1 does not match a job tagged TST-OP10', 'TST-OP1 third -> IN_DOUBT' in o, o)
    ok('F5 two jobs with one OP id is a CONFLICT, not last match', 'TST-OP9 fourth -> CONFLICT: 2 jobs' in o, o)
    c, o = run(r, 'takeover', 'TST', '--dry'); ok('takeover --dry still accepted', c == 0 and files(r) == before, o[-200:])
    st = json.load(open(sp)); st['links'] = {'thread': 'THREAD.md 0000000000000000', 'gone': 'NOPE.md'}; json.dump(st, open(sp, 'w'))
    c, o = run(r, 'takeover', 'TST'); ok('missing link and wrong sha16 flagged', 'missing NOPE.md' in o and 'sha16 now' in o, o)
    ok('F3 a hand edit shows as STATE differing from its event log', 'differs from the last event' in o, o[:600])
    c, o = run(r, 'state', 'recover', 'TST'); ok('F3 recover rebuilds STATE from the last event', c == 0 and json.load(open(sp))['links'] == {'thread': 'THREAD.md'}, o)
    c, o = run(r, 'state', 'check', 'TST'); ok('state check OK after recover', c == 0, o)
    rb = os.path.join(r, 'rb.txt')

    def readback(task='K1', nxt='echo NEXT', live='101, 90, TST-A1', closed='Sep 2026 | second strategy', probe=None, sha=None, env=S1, goal=None):
        _, b = run(r, 'takeover', 'TST')
        mm = re.search(r'([ABCD])\) repair inside the task or ask the lead', b)
        right = mm.group(1) if mm else 'Z'
        p = right if probe is None else [x for x in 'ABCD' if x != right][0]
        s16 = sha or (re.search(r'sha16 ([0-9a-f]{16}) revision', b).group(1) if re.search(r'sha16 ([0-9a-f]{16}) revision', b) else 'x')
        gid = goal or (re.search(r'goal id: ([0-9a-f]{8})', b).group(1) if re.search(r'goal id: ([0-9a-f]{8})', b) else 'x')
        open(rb, 'w').write('state: %s\ngoal: %s test august\ntask: %s\nnext: %s\nlive: %s\nclosed: %s\nprobe: %s\n' % (s16, gid, task, nxt, live, closed, p))
        return run(r, 'readback', 'TST', rb, env=env)
    c, o = run(r, 'takeover', 'TST', '--signon', env=S1); ok('sign-on refused before a readback', c == 1 and 'readback OK' in o, o)
    c, o = readback(env={}); ok('readback needs a session id', c == 1 and 'HANDOVER_SESSION' in o, o)
    c, o = readback(task='K9'); ok('wrong task MISMATCH', c == 1 and 'task' in o, o)
    c, o = readback(nxt='echo OTHER'); ok('wrong next MISMATCH', c == 1 and 'next' in o, o)
    c, o = readback(nxt='echo  NEXT'); ok('V14-4 a next command with changed spacing MISMATCH', c == 1 and 'byte for byte' in o, o)
    c, o = readback(live='101, 90'); ok('missing live agent MISMATCH', c == 1 and 'live' in o, o)
    c, o = readback(probe='WRONG'); ok('wrong probe MISMATCH', c == 1 and 'probe' in o, o)
    c, o = readback(sha='0000000000000000'); ok('F1 read-back of an older brief (wrong STATE sha16) MISMATCH', c == 1 and 'run takeover again' in o, o)
    c, o = readback(goal='deadbeef'); ok('C1 wrong goal id MISMATCH', c == 1 and 'goal id' in o, o)
    c, o = readback(closed='no restrictions at all | none'); ok('C1 a closed list of the right length but wrong content MISMATCH', c == 1 and 'closed' in o, o)
    c, o = readback(closed='Sep 2026'); ok('C1 a closed list missing an item MISMATCH', c == 1 and 'closed' in o, o)
    st = json.load(open(sp)); st['links'] = {'thread': 'THREAD.md', 'spec': 'GONE_SPEC.md', 'hist_old': 'OLD_GONE.md'}; json.dump(st, open(sp, 'w'))
    c, o = readback(); ok('C3 a missing required link blocks the read-back; a missing history link does not', c == 1 and 'GONE_SPEC' in o and 'OLD_GONE' not in o.split('MISMATCH')[1], o)
    run(r, 'state', 'recover', 'TST')
    c, o = readback(); ok('right readback OK', c == 0 and 'READBACK OK' in o, o)
    c, o = run(r, 'gate', 'TST', 'echo OTHER', env=S1); ok('gate refuses a command other than the read-back', c == 1 and 'not the read-back' in o, o)
    c, o = run(r, 'gate', 'TST', 'echo  NEXT', env=S1); ok('V14-4 gate refuses changed spacing', c == 1 and 'byte for byte' in o, o)
    open(os.path.join(r, 'hb', 'TST.txt'), 'a').write('%s OWNER FOR TST: cancel that, wait\n' % utc())
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('gate refuses after a new board request', c == 1 and 'new board request' in o, o)
    c, o = readback(); c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('V14-3 gate refuses before sign-on and without a smoke receipt', c == 1 and 'sign on first' in o and 'smoke' in o, o)
    c, o = readback(); json.dump(dict(json.load(open(sp)), misreadings=['changed']), open(sp, 'w'))
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('gate refuses when STATE changed after the read-back', c == 1 and 'STATE changed' in o, o)
    run(r, 'state', 'recover', 'TST')
    c, o = readback()
    tok1 = open(os.path.join(home, '.gate_token.S1.json')).read()
    c, o = readback(env=S2); ok('F1 a second observer readback does not overwrite the first one', c == 0 and open(os.path.join(home, '.gate_token.S1.json')).read() == tok1, o)
    c, o = run(r, 'takeover', 'TST', '--signon'); ok('sign-on refused without a session id', c == 1 and 'HANDOVER_SESSION' in o, o)
    race = ('_real = os.path.exists\n_n = [0]\ndef _ex(p):\n    q = _real(p)\n    if str(p).endswith("ACTIVE_AGENT") and _n[0] == 0:\n'
            '        _n[0] = 1\n        open(p, "w").write("RIVAL 2026-11-05T00:00:00Z\\n")\n    return q\nh.os.path.exists = _ex')
    c, o = run_patched(r, race, 'takeover', 'TST', '--signon', env=S1)
    act = os.path.join(home, 'ACTIVE_AGENT')
    ok('F4 a rival claim between the check and the write wins; sign-on refused, no overwrite', c == 1 and ('signed on first' in o or 'ACTIVE_AGENT exists' in o) and open(act).read().startswith('RIVAL'), o[-300:])
    os.rename(act, act + '.rival_test')
    c, o = readback(); run(r, 'state', 'set', 'TST', 'next.expect', 'NEXT!')
    c, o = run(r, 'takeover', 'TST', '--signon', env=S1); ok('C2 STATE changed after the read-back: sign-on refused', c == 1 and 'STATE changed after your read-back' in o, o)
    c, o = readback(); open(os.path.join(r, 'orch1_20260817', 'runner', 'job_claims', 'J104.claim'), 'w').write('TST_lane\t%s\n' % utc())
    open(os.path.join(r, 'orch1_20260817', 'runner', 'Q_CHAIN', 'RUN', '104_x.job.sh'), 'w').write('#\n')
    c, o = run(r, 'takeover', 'TST', '--signon', env=S1); ok('C4 a job that started after the read-back: sign-on refused', c == 1 and 'live jobs or agents changed' in o, o)
    c, o = readback(live='101, 104, 90, TST-A1')
    c, o = run(r, 'takeover', 'TST', '--signon', env=S1); ok('sign-on after readback', c == 0 and 'SIGNED ON' in o, o)
    for oid in ('TST-OP8', 'TST-OP1', 'TST-OP9'):
        run(r, 'op', 'done', 'TST', oid, 'checked by hand', env=S1)
    L4 = '101, 104, 90, TST-A1'
    c, o = readback(live=L4); c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('V14-3 gate refuses a signed-on session without a smoke receipt', c == 1 and 'smoke' in o and 'sign on first' not in o, o)
    _, rl = run(r, 'state', 'receipt', 'TST'); subprocess.run(['bash', '-c', rl.splitlines()[0]], cwd=r, timeout=30)
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1)
    ok('GPT existing cancellation still blocks gate after readback', c == 1 and 'unresolved stop or hold' in o, o)
    _, pending = run(r, 'inbox', 'list', 'TST')
    stop_id = next(l.split()[0] for l in pending.splitlines() if 'cancel that, wait' in l)
    run(r, 'inbox', 'done', 'TST', stop_id, 'Synthetic owner supersession: proceed with the planted safe command', env=S1)
    gates = lambda: sum(1 for l in open(os.path.join(home, 'STATE_LOG.tsv')) if '\tGATE\t' in l)
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('gate runs the read-back command once, in the documented order', c == 0 and 'NEXT' in o and 'GATE ran' in o, o)
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('gate refuses a second use', c == 1 and 'already used' in o, o)
    c, o = readback(live=L4)
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1)
    ok('GPT renewed readback cannot replay a completed state action', c == 1 and 'already has an intent' in o, o)
    run(r, 'state', 'set', 'TST', 'next.expect', 'NEXT race fixture', env=S1)
    c, o = readback(live=L4)
    _, rl = run(r, 'state', 'receipt', 'TST'); subprocess.run(['bash', '-c', rl.splitlines()[0]], cwd=r, timeout=30)
    g0 = gates()
    twin = ('_rw = h.write_atomic\n_n = [0]\ndef _w(path, text):\n    if path.endswith(".json") and ".gate_token." in path and _n[0] == 0:\n        _n[0] = 1\n'
            '        import subprocess\n        r2 = subprocess.run([sys.executable, "-B", h.__file__, "gate", "TST", "echo NEXT"], env=dict(os.environ, HANDOVER_LOCK_WAIT="0.5"), capture_output=True, text=True)\n'
            '        print("CHILD", r2.returncode, r2.stdout.strip()[-100:])\n    return _rw(path, text)\nh.write_atomic = _w')
    c, o = run_patched(r, twin, 'gate', 'TST', 'echo NEXT', env=S1)
    ok('V14-1 a second gate during the first one is refused (seat busy); the action runs once', c == 0 and 'CHILD 1' in o and 'busy' in o and gates() == g0 + 1, o[-400:])
    race2 = ('_ra = h.append_event\n_n = [0]\ndef _ae(seat, ev, *a):\n    if _n[0] == 0 and ev.get("field") == "task.aim":\n        _n[0] = 1\n        import subprocess\n'
             '        r2 = subprocess.run([sys.executable, "-B", h.__file__, "state", "set", "TST", "next.expect", "RIVAL"], env=dict(os.environ, HANDOVER_LOCK_WAIT="0.5"), capture_output=True, text=True)\n'
             '        print("CHILD", r2.returncode, r2.stdout.strip()[-100:])\n    return _ra(seat, ev, *a)\nh.append_event = _ae')
    c, o = run_patched(r, race2, 'state', 'set', 'TST', 'task.aim', 'race test', env=S1)
    ok('V14-1 a second writer during a commit is refused; no acknowledged update is lost', c == 0 and 'CHILD 1' in o and json.load(open(sp))['next']['expect'] != 'RIVAL' and json.load(open(sp))['task']['aim'] == 'race test', o[-400:])
    run(r, 'op', 'intent', 'TST', 'TST-OP20', 'a submit not yet seen', env=S1)
    c, o = readback(live=L4); _, rl = run(r, 'state', 'receipt', 'TST'); subprocess.run(['bash', '-c', rl.splitlines()[0]], cwd=r, timeout=30)
    c, o = run(r, 'gate', 'TST', 'echo NEXT', env=S1); ok('V14-3 gate refuses while an operation is IN_DOUBT', c == 1 and 'TST-OP20 is IN_DOUBT' in o, o)
    run(r, 'op', 'done', 'TST', 'TST-OP20', 'checked', env=S1)
    c, o = run(r, 'takeover', 'TST', '--signon', env=S2); ok('second session refused', c == 1 and 'ACTIVE_AGENT exists' in o, o)
    c, o = run(r, 'state', 'set', 'TST', 'task.aim', 'x'); ok('write without the session fenced', c == 1 and 'signed on by session S1' in o, o)
    c, o = run(r, 'state', 'set', 'TST', 'task.aim', 'x', env=S2); ok('write from another session fenced', c == 1, o)
    c, o = run(r, 'state', 'render', 'TST'); ok('F4 render is fenced too', c == 1 and 'signed on by session S1' in o, o)
    c, o = run(r, 'state', 'set', 'TST', 'task.aim', 'y', env=S1); ok('write from the signed-on session works', c == 0, o)
    aj = os.path.join(home, 'agent.json'); json.dump({'seat': 'TST', 'windows': {'find': 'x'}, 'handover': {}}, open(aj, 'w'))
    c, o = run(r, 'state', 'set', 'TST', 'task.aim', 'z', env=S1); j = json.load(open(aj))
    ok('agent.json kept in step (M8)', j['handover'].get('doing') == 'K1: z' and j['windows'] == {'find': 'x'} and j['updated_utc'] == json.load(open(sp))['updated_utc'], o)
    long_v = 'L' * 500 + 'TAIL_END'
    c, o = run(r, 'state', 'set', 'TST', 'task.done_test', long_v, env=S1)
    last = [json.loads(l) for l in open(ev)][-1]
    ok('F3 a 500-character value is whole in the event log', c == 0 and last['new'] == long_v and last['revision'] == json.load(open(sp))['revision'], o)
    breaklog = ('_rl = h.log\ndef _log(seat, name, header, row):\n    if name == "STATE_LOG.tsv":\n        raise OSError("injected STATE_LOG failure")\n'
                '    return _rl(seat, name, header, row)\nh.log = _log')
    c, o = run_patched(r, breaklog, 'state', 'set', 'TST', 'task.aim', 'after_fault', env=S1)
    last = [json.loads(l) for l in open(ev)][-1]
    ok('F3 a log failure after the snapshot loses nothing: the event holds the committed state',
       json.load(open(sp))['task']['aim'] == 'after_fault' and last['state']['task']['aim'] == 'after_fault' and last['revision'] == json.load(open(sp))['revision'], o[-300:])
    c, o = run(r, 'state', 'check', 'TST'); ok('F3 check flags agent.json behind after the interrupted write', c == 1 and 'agent.json is behind' in o, o)
    c, o = run(r, 'state', 'recover', 'TST', env=S1); c2, o2 = run(r, 'state', 'check', 'TST')
    ok('F3 recover puts agent.json back in step', c == 0 and c2 == 0 and json.load(open(aj))['handover']['doing'] == 'K1: after_fault', o + o2)
    rev0 = json.load(open(sp))['revision']
    c, o = run_patched(r, 'def _boom(*a, **k):\n    raise OSError("injected event failure")\nh.append_event = _boom', 'state', 'set', 'TST', 'task.aim', 'never_written', env=S1)
    ok('F3 an event failure leaves STATE untouched', c != 0 and json.load(open(sp))['task']['aim'] == 'after_fault' and json.load(open(sp))['revision'] == rev0, o[-200:])
    open(os.path.join(r, 'hb', 'OTHER.txt'), 'w').write('%s OTHER FOR TST: late request inserted with an old time\n' % utc(-300))
    c, o = run(r, 'takeover', 'TST'); ok('late inserted old-time request is pending', 'late request inserted' in o, o)
    with open(os.path.join(r, 'hb', 'NOISE.txt'), 'w') as f:
        for i in range(1000):
            f.write('%s NOISE FOR TST: request %d %s\n' % (utc(-60), i, 'x' * 200))
    c, o = run(r, 'takeover', 'TST'); ok('F2 a brief over 12 KB keeps the probe and the instructions, and says it is over', '## PROBE' in o and '--signon' in o and 'NOISE' in o and o.startswith('[BRIEF OVER 12 KB'), o[-500:])
    ok('F7 a big brief still lists every pending id', all(re.search(r'[0-9a-f]{12}', x) for x in o.split('unseen ids: ')[1].split('\n')[0].split(', ')) and o.split('unseen ids: ')[1].split('\n')[0].count(', ') >= 1000, o[:200])
    os.rename(os.path.join(r, 'hb', 'NOISE.txt'), os.path.join(r, 'hb', 'NOISE.preserved'))  # retain fixture, remove only from board scan
    _, li = run(r, 'inbox', 'list', 'TST')
    hid = re.search(r'([0-9a-f]{12}) \S+ .*late request inserted', li).group(1) if re.search(r'([0-9a-f]{12}) \S+ .*late request inserted', li) else 'x'
    c, o = run(r, 'inbox', 'done', 'TST', 'abcdefabcdef', 'answered', env=S1); ok('F7 inbox done refuses an id that is not pending', c == 1 and 'not a pending' in o, o)
    c, o = run(r, 'inbox', 'done', 'TST', hid, 'answered', env=S1); ok('inbox done', c == 0, o)
    c, o = run(r, 'takeover', 'TST'); ok('answered request no longer pending', 'late request inserted' not in o, o)
    with open(os.path.join(r, 'hb', 'MANY.txt'), 'w') as f:
        f.write('%s X FOR OTHER, TST: two recipients\n' % utc(-2))
        f.write('2026-01-01T00:00:00Z X FOR TST: ten months old and never answered\n')
        for i in range(31):
            f.write('%s X FOR TST: req %02d\n' % (utc(-2), i))
        f.write('%s X FOR TST: long %s LONG_TAIL\n' % (utc(-2), 'y' * 480))
        f.write('%s Y check: no new FOR TST or FOR ALL after 10:00:00Z, prose only\n' % utc(-2))
        f.write('%s Y applying FOR TST 10:01:00Z (quoted elsewhere), prose only\n' % utc(-2))
        f.write('%s Y FOR ALL (rule): everyone reads this\n' % utc(-2))
        f.write('%s OWNER FOR TST REVIEW: STOP ALL ACTIONS\n' % utc(-2))
        f.write('%s X FOR TST: please also check the docs\n' % utc(-2))
        f.write('%s Y %s quoting FOR TST: old words, prose only\n' % (utc(-2), 'z' * 120))
    c, o = run(r, 'inbox', 'list', 'TST')
    ok('F7 a multi-recipient line is pending', 'two recipients' in o, o[-300:])
    ok('V14-7 qualifiers after the recipient list (FOR TST REVIEW:) are a request', 'STOP ALL ACTIONS' in o, o[-400:])
    ok('a FOR mentioned in prose is not a request; an addressed FOR ALL is', 'prose only' not in o and 'everyone reads this' in o, o[-400:])
    ok('F7 an old unanswered line is pending (no age cut)', 'ten months old' in o, o[-300:])
    ok('F7 31 requests: none lost', all('req %02d' % i in o for i in range(31)), o[-300:])
    ok('F7 inbox list shows the full line', 'LONG_TAIL' in o, o[-300:])
    c, o = run(r, 'takeover', 'TST'); ok('F7 the brief marks a cut line and points to inbox list', 'inbox list shows it whole' in o and 'LONG_TAIL' not in o, o[-300:])
    t0 = utc(-1)
    open(os.path.join(r, 'hb', 'MANY.txt'), 'a').write('%s X FOR TST: after the baseline\n' % utc())
    c, o = run(r, 'inbox', 'baseline', 'TST', t0, 'migrated to V1.4', env=S1); c2, o2 = run(r, 'inbox', 'list', 'TST')
    seen_line = [l for l in o2.splitlines() if 'ten months old' in l]
    stop_line = [l for l in o2.splitlines() if 'STOP ALL ACTIONS' in l]
    ok('V14-7 baseline marks older lines SEEN (read, not resolved), one row each, and keeps newer ones unseen', c == 0 and seen_line and ' SEEN ' in seen_line[0]
       and 'after the baseline' in o2 and sum(1 for l in open(os.path.join(home, 'INBOX.tsv')) if '\tSEEN\t' in l) >= 33, o + o2[-300:])
    stop_id = stop_line[0].split()[0] if stop_line else 'x'
    ok('V14-7 a STOP line is never settled by a baseline (shown unseen, and no SEEN row written)', stop_line and ' SEEN ' not in stop_line[0]
       and not any(l.startswith(stop_id + '\t') for l in open(os.path.join(home, 'INBOX.tsv'))), o2[-300:])
    pdir = os.path.join(r, 'team', 'RESEARCH', 'PROCESS', 'S1')
    os.makedirs(pdir)
    open(os.path.join(pdir, 'RULES_ZZZ_V99.md'), 'w').write('UNAPPROVED_RULE\n')
    c, o = run(r, 'takeover', 'TST'); ok('F9 an unapproved pack is never loaded; bootstrap policy shown', 'UNAPPROVED_RULE' not in o and 'none approved yet' in o, o[-400:])
    pack = os.path.join(pdir, 'RULES_S1_V1.md')
    open(pack, 'w').write(''.join('rule line %d\n' % i if i != 18 else 'MANDATORY_LINE_18\n' for i in range(1, 21)))
    import hashlib
    open(os.path.join(r, 'team', 'RESEARCH', 'PROCESS', 'RULES_APPROVED.tsv'), 'w').write(
        'stage\tseats\tpath\tsha256\tapproved_by\tutc\nS1\tTST\tteam/RESEARCH/PROCESS/S1/RULES_S1_V1.md\t%s\tGPT\t%s\n' % (hashlib.sha256(open(pack, 'rb').read()).hexdigest(), utc(-1)))
    c, o = run(r, 'takeover', 'TST'); ok('F9 the approved pack loads whole (line 18 included), the candidate does not', 'MANDATORY_LINE_18' in o and 'UNAPPROVED_RULE' not in o, o[-500:])
    ap_path = os.path.join(r, 'team', 'RESEARCH', 'PROCESS', 'RULES_APPROVED.tsv'); ap_good = open(ap_path).read()
    open(ap_path, 'w').write(ap_good.replace('\tGPT\t', '\tNOT_AN_APPROVER\t'))
    c, o = run(r, 'takeover', 'TST'); ok('V14-5 a pack approved by a non-approver is not loaded', 'NOT APPROVED BY AN APPROVER' in o and 'MANDATORY_LINE_18' not in o, o[-500:])
    open(ap_path, 'w').write(ap_good)
    open(pack, 'a').write('sneaked in\n')
    c, o = run(r, 'takeover', 'TST'); ok('F9 a pack changed after approval is refused', 'CHANGED SINCE APPROVAL' in o and 'MANDATORY_LINE_18' not in o, o[-500:])
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', env=S1); ok('READY close refused without a smoke receipt', c == 1 and 'smoke receipt is needed' in o, o)
    rev = json.load(open(sp))['revision']
    bad_rc = os.path.join(r, 'smoke_bad.txt')
    open(bad_rc, 'w').write('receipt: TST task K1 revision %d\ncommand: echo SMOKE PASS\ndeps: none\nSMOKE PASS\nrc 1\n' % rev)
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', '--smoke-receipt', bad_rc, env=S1); ok('F8 READY refused with a failed receipt (rc 1)', c == 1 and 'smoke failed' in o, o)
    open(bad_rc, 'w').write('receipt: TST task OTHER revision %d\ncommand: echo SMOKE PASS\ndeps: none\nCHECK_OK SMOKE PASS\nrc 0\n' % rev)
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', '--smoke-receipt', bad_rc, env=S1); ok('F8 READY refused with a foreign receipt (task OTHER)', c == 1 and 'foreign or stale' in o, o)
    open(bad_rc, 'w').write('receipt: TST task K1 revision %d\ncommand: echo SMOKE PASS\ndeps: none\nSMOKE PASS\nrc 0\n' % (rev - 1))
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', '--smoke-receipt', bad_rc, env=S1); ok('F8 READY refused with a receipt from an older revision', c == 1 and 'foreign or stale' in o, o)
    c, o = run(r, 'state', 'close', 'TST', '--status', 'BLOCKED', '--reason', 'input missing', env=S1); ok('close refused without a journal entry', c == 1 and 'journal' in o, o)
    open(os.path.join(home, 'JOURNAL_TST.md'), 'w').write('## %s session\n' % utc()[:10])
    with open(os.path.join(home, 'AGENTS_LIVE.tsv'), 'a') as f:
        f.write('TST-A2\tLIVE\t%s\tsilent agent\n' % utc(-45))
    c, o = run(r, 'state', 'close', 'TST', '--status', 'BLOCKED', '--reason', 'input missing', env=S1); ok('close refused with a silent live agent', c == 1 and 'TST-A2' in o, o)
    run(r, 'agents', 'done', 'TST', 'TST-A2', 'x', env=S1); run(r, 'agents', 'done', 'TST', 'TST-A1', 'x', env=S1)
    c, o = run(r, 'state', 'close', 'TST', '--status', 'BLOCKED', '--reason', 'input missing', env=S1); ok('BLOCKED close passes without a smoke (failed work can hand over)', c == 0 and 'CLOSED TST BLOCKED' in o, o)
    open(os.path.join(r, 'smoke.py'), 'w').write('print("SMOKE PASS")\n')
    run(r, 'state', 'set', 'TST', 'smoke.command', 'python3 smoke.py')
    _, rl = run(r, 'state', 'receipt', 'TST'); subprocess.run(['bash', '-c', rl.splitlines()[0]], cwd=r, timeout=30)
    open(os.path.join(r, 'smoke.py'), 'w').write('import sys\nprint("SMOKE PASS")\nsys.exit(0)  # changed\n')
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', '--smoke-receipt', os.path.join(home, 'SMOKE_RECEIPT.txt'))
    ok('V14-6 READY refused when the smoke code changed after its receipt', c == 1 and 'smoke code changed' in o, o)
    c, o = run(r, 'state', 'receipt', 'TST'); line = o.splitlines()[0] if o else ''
    subprocess.run(['bash', '-c', line], cwd=r, timeout=30)
    c, o = run(r, 'state', 'close', 'TST', '--status', 'READY', '--smoke-receipt', os.path.join(home, 'SMOKE_RECEIPT.txt'))
    ok('F8 READY close passes with the receipt the tool describes', c == 0 and 'CLOSED TST READY' in o, o + open(os.path.join(home, 'SMOKE_RECEIPT.txt')).read() if os.path.exists(os.path.join(home, 'SMOKE_RECEIPT.txt')) else o)
    open(os.path.join(r, 'hb', 'TST.txt'), 'a').write('%s TST working\n' % utc(-1))
    st = json.load(open(sp)); st['updated_utc'] = utc(-90); st['blocked'] = utc(-40) + ' input missing'; json.dump(st, open(sp, 'w'))
    with open(os.path.join(home, 'AGENTS_LIVE.tsv'), 'a') as f:
        f.write('TST-A3\tLIVE\t%s\tquiet\n' % utc(-50))
    c, o = run(r, 'drift'); ok('drift flags stale state, unasked block and a silent agent',
                            c == 1 and 'STATE is' in o and 'blocked' in o and 'TST-A3' in o, o)
    c, o = run(r, 'drift', '--post'); n1 = sum(1 for _ in open(os.path.join(r, 'hb', 'DRIFT.txt')))
    c2, o2 = run(r, 'drift', '--post'); ok('drift --post posts only what changed (a second round adds nothing)', sum(1 for _ in open(os.path.join(r, 'hb', 'DRIFT.txt'))) == n1, o2)
    ok('drift --post writes hb/DRIFT.txt', os.path.exists(os.path.join(r, 'hb', 'DRIFT.txt')) and 'DRIFT' in open(os.path.join(r, 'hb', 'DRIFT.txt')).read(), o)
    import shutil; shutil.move(os.path.join(r, 'orch1_20260817'), os.path.join(r, 'orch_moved'))
    c, o = run(r, 'takeover', 'TST'); ok('missing runner reported UNKNOWN, not none', 'UNKNOWN: runner folder not found' in o, o)
    shutil.move(os.path.join(r, 'orch_moved'), os.path.join(r, 'orch1_20260817'))
    open(os.path.join(r, 'hb', 'TST.txt'), 'a').write('%s TST FOR SLP: please check the metric meanings\n' % utc(-120))
    before = files(r)
    c, o = run(r, 'takeover', 'SLP')
    ok('a seat without STATE.json gets a migration brief and a draft, and nothing is written', c == 0 and 'MIGRATION BRIEF SLP' in o and 'checking metric meanings' in o
       and 'python3 check.py' in o and 'HANDOVER_SLP_V10.md' in o and re.search(r'Requests waiting for you: [1-9]', o) and files(r) == before, o[-600:])
    c, o = run(r, 'drift'); ok('drift: WAKE for requests a sleeping seat has not seen, and MIGRATION PENDING', 'WAKE SLP: 1 request' in o and 'MIGRATION PENDING SLP' in o, o)
    _, b = run(r, 'takeover', 'SLP'); draft = json.loads(b.split('## Draft STATE.json', 1)[1])
    dp = os.path.join(r, 'slp_draft.json'); json.dump(draft, open(dp, 'w'))
    c, o = run(r, 'state', 'init', 'SLP', dp); ok('state init refuses a draft with FILL: left', c == 1 and 'FILL:' in o, o)
    def fill(v):
        if isinstance(v, dict):
            return {k: fill(x) for k, x in v.items()}
        if isinstance(v, list):
            return [fill(x) for x in v]
        return v.replace('FILL: ', 'filled ') if isinstance(v, str) else v
    draft = fill(draft); draft['goal']['utc'] = '2026-11-05T08:39Z'; json.dump(draft, open(dp, 'w'))
    c, o = run(r, 'state', 'init', 'SLP', dp); c2, o2 = run(r, 'state', 'check', 'SLP')
    ok('state init installs a filled draft with a full first event; state check OK', c == 0 and c2 == 0 and json.loads(open(os.path.join(r, 'team', 'SLP', 'STATE_EVENTS.jsonl')).readline())['field'] == 'INIT', o + o2)
    c, o = run(r, 'state', 'init', 'SLP', dp); ok('state init never overwrites an existing STATE', c == 1 and 'already has' in o, o)
    # V14-2 journal, on a fresh planted root
    r2 = plant(); h2 = os.path.join(r2, 'team', 'TST'); sp2 = os.path.join(h2, 'STATE.json'); ev2 = os.path.join(h2, 'STATE_EVENTS.jsonl')
    json.dump(state(), open(sp2, 'w'), indent=2)   # a hand-made, pretty-printed first STATE
    c, o = run_patched(r2, '_ra = h.append_event\n_n = [0]\ndef _ae(*a):\n    _n[0] += 1\n    if _n[0] == 2:\n        raise OSError("crash after genesis")\n    return _ra(*a)\nh.append_event = _ae',
                       'state', 'set', 'TST', 'task.aim', 'first')
    c, o = run(r2, 'state', 'recover', 'TST'); ok('J2 a crash after a genesis of a pretty-printed STATE recovers (canonical genesis hash)', c == 0 and 'RECOVERED' in o, o)
    c, o = run_patched(r2, 'def _w(fd, b):\n    return os.__dict__["_real_write"](fd, b[:1])\nos._real_write = os.write\nh.os.write = _w', 'state', 'set', 'TST', 'task.aim', 'short writes')
    c2, o2 = run(r2, 'state', 'check', 'TST')
    ok('J1 one-byte writes still leave a whole event line', c == 0 and c2 == 0 and json.loads(open(ev2).read().strip().splitlines()[-1])['state']['task']['aim'] == 'short writes', o + o2)
    c, o = run_patched(r2, '_rw = h.write_atomic\ndef _w(path, text):\n    if path.endswith("STATE.json"):\n        raise OSError("crash before the snapshot")\n    return _rw(path, text)\nh.write_atomic = _w',
                       'state', 'set', 'TST', 'task.aim', 'durable but unpublished')
    c, o = run(r2, 'state', 'set', 'TST', 'task.aim', 'next write'); ok('J3 a writer refuses while the log is ahead of STATE', c == 1 and 'ahead of STATE' in o, o)
    c, o = run(r2, 'state', 'recover', 'TST'); c2, o2 = run(r2, 'state', 'set', 'TST', 'task.aim', 'after recover'); c3, o3 = run(r2, 'state', 'check', 'TST')
    revs = [json.loads(l)['revision'] for l in open(ev2) if l.strip()]
    ok('J3 recover publishes the durable event, then writes continue with unique revisions', c == 0 and c2 == 0 and c3 == 0 and len(revs) == len(set(revs)), o + o2 + o3 + str(revs))
    os.rename(sp2, sp2 + '.gone')
    c, o = run(r2, 'state', 'recover', 'TST'); ok('J4 recover rebuilds a missing STATE.json from the log', c == 0 and json.load(open(sp2))['task']['aim'] == 'after recover', o)
    os.rename(sp2, sp2 + '.gone2'); dp2 = os.path.join(r2, 'd.json'); json.dump(state(), open(dp2, 'w'))
    c, o = run(r2, 'state', 'init', 'TST', dp2); ok('J4 init refuses when an event log exists without STATE', c == 1 and 'run state recover' in o, o)
    run(r2, 'state', 'recover', 'TST')
    import hashlib
    good = open(ev2).read(); lines = good.strip().splitlines(); j = json.loads(lines[-1])
    j.update(revision=j['revision'] + 5, prev=hashlib.sha256(lines[-1].encode()).hexdigest()); open(ev2, 'a').write(json.dumps(j, separators=(',', ':')) + '\n')
    c, o = run(r2, 'state', 'check', 'TST'); ok('V14-2 a revision jump with a valid prev link still breaks the chain', c == 1 and 'chain broken' in o and 'revision' in o, o)
    open(ev2, 'w').write(good)
    open(ev2, 'a').write(lines[-1] + '\n')
    c, o = run(r2, 'state', 'check', 'TST'); c2, o2 = run(r2, 'state', 'set', 'TST', 'task.aim', 'x')
    ok('V14-2 a duplicated revision breaks the chain: check flags it and writers refuse', c == 1 and 'chain broken' in o and c2 == 1 and 'chain broken' in o2, o + o2)
    c, o = run(r, 'index', 'build'); ok('index built under 4 KB', c == 0 and os.path.getsize(os.path.join(r, 'team', 'INDEX.md')) <= 4096, o)
    open(os.path.join(r, 'team', 'SKILLS', 'seat-handover', 'SEATS.tsv'), 'a').write('GHOST\tbuilder\tteam/GHOST\thb/GHOST.txt\n')
    c, o = run(r, 'index', 'check'); ok('dead path flagged', c == 1 and 'team/GHOST' in o, o)
    print('handover_v1 tests: %d PASS, %d FAIL' % (len(PASS), len(FAIL)))
    print('RESULT ALL PASS' if not FAIL else 'RESULT FAIL: ' + '; '.join(FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
