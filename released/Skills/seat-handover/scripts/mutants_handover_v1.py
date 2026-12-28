#!/usr/bin/env python3
"""Mutant check for handover_v1.py: each mutant reverts one fix (GPT F1-F9, C1-C4); the planted suite must fail on it. Run: python3 -B mutants_handover_v1.py (prints one line per mutant; all must say KILLED)."""
import os, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.abspath(__file__))
M = {
 'F1 takeover writes a sidecar': ("    print(text)\n\n\ndef session_id", "    open(os.path.join(h, '.takeover_last.json'), 'w').write('{}')\n    print(text)\n\n\ndef session_id"),
 'F2 brief cuts the probe': ("    if len(text.encode()) > BRIEF_MAX:\n        text = '[BRIEF", "    if len(text.encode()) > BRIEF_MAX:\n        text = text[:BRIEF_MAX]\n    if False:\n        text = '[BRIEF"),
 'F3 snapshot before event': ("    append_event(seat, {'revision': st['revision']", "    write_atomic(p, text)\n    append_event(seat, {'revision': st['revision']"),
 'F3 event keeps short value': ("'field': field, 'old': old, 'new': st_get(st, field),", "'field': field, 'old': old, 'new': short(st_get(st, field)),"),
 'F4 sign-on not exclusive': ("os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)\n    except FileExistsError", "os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)\n    except FileExistsError"),
 'F4 render unfenced': ("    fence(seat)   # F4: every other state command", "    (cmd == 'render') or fence(seat)   # F4: every other state command"),
 'F5 last match wins': ("        elif len(found) > 1:", "        elif False:"),
 'F6 rc 0 overrides failure': ("        elif any(x != '0' for x in rcs):", "        elif rcs[-1] != '0':"),
 'F7 seven-day cut': ("            seen.add(hid)\n            out.append", "            seen.add(hid)\n            if t and age_min(t) > 7 * 1440:\n                continue\n            out.append"),
 'F7 prose FOR counts': ("        if m.start() > FOR_SPAN:\n            break", "        if False:\n            break"),
 'WAKE never flagged': ("        if waiting:\n            flags.append('WAKE", "        if False:\n            flags.append('WAKE"),
 'C1 closed count only': ("    if said != sorted(' '.join(x.split()) for x in st['closed']):", "    if len(said) != len(st['closed']):"),
 'C1 goal unchecked': ("    if goal_id(st) not in rb.get('goal', '').split()[:1]:", "    if False:"),
 'C2 signon ignores STATE': ("    if rk.get('state_sha16') != sha16(os.path.join(h, 'STATE.json')):", "    if False:"),
 'C3 links only displayed': ("    bad += ['link blocks the read-back: ' + f for f in blocking_links(st)]", "    pass"),
 'C4 signon ignores live': ("    if rk.get('live') != live_now(seat)[2]:", "    if False:"),
 'old in-flight missed': ("        if qs in ('IN', 'RUN', 'HELD') and n not in have", "        if False and qs in ('IN', 'RUN', 'HELD') and n not in have"),
 'V14-1 no seat lock': ("    if _LOCKS.get(seat):\n        _LOCKS[seat] += 1", "    if True:\n        _LOCKS[seat] = _LOCKS.get(seat, 0) + 1"),
 'V14-3 gate without sign-on': ("        if not os.path.exists(act) or (open(act).read().split() or [''])[0] != sid:", "        if False:"),
 'V14-3 gate without smoke': ("        bad += ['smoke: ' + x for x in receipt_problems(seat, st, rc)]", "        pass"),
 'V14-3 gate ignores IN_DOUBT': ("        bad += ['operation %s is %s'", "        bad += [] and ['operation %s is %s'"),
 'V14-4 spacing collapsed': ("    if rb.get('next', '').strip().strip('`') != st['next']['command'].strip():", "    if ' '.join(rb.get('next', '').strip('`').split()) != ' '.join(st['next']['command'].split()):"),
 'V14-5 any approver': ("        if (r.get('approved_by') or '').strip() not in APPROVERS:", "        if False:"),
 'V14-6 deps not checked': ("    if lines_[2] != want[2]:", "    if False:"),
 'V14-7 no qualifiers': ("(?:\\s+[A-Z][A-Z0-9_.-]*){0,3}(?=", "(?="),
 'V14-7 baseline settles STOP': ("            if STOPWORDS.search(p['text']):\n                continue", "            if False:\n                continue"),
 'drift posts every round': ("        lines_ = ['DRIFT ' + ck[k] for k in sorted(ck) if k not in pk]", "        lines_ = ['DRIFT ' + ck[k] for k in sorted(ck)]"),
 'V14-2 short write accepted': ("            k = os.write(fd, buf[done:])\n            if k <= 0:\n                raise OSError('event log write wrote nothing')\n            done += k", "            os.write(fd, buf[done:])\n            done = len(buf)"),
 'V14-2 log ahead ignored': ("    if head is not None and head.get('revision', 0) > disk.get('revision', 0):\n        fail(", "    if False:\n        fail("),
 'V14-2 chain not checked': ("        if evs and ev.get('revision') != evs[-1].get('revision', 0) + 1:", "        if False:"),
 'V14-2 genesis not canonical': ("'field': 'GENESIS', 'sha256': sha256_text(dump(disk) + '\\n')", "'field': 'GENESIS', 'sha256': sha256_text(open(p).read())"),
 'init accepts FILL': ("    if 'FILL:' in dump(st):", "    if False:"),
 'F7 first recipient only': ("        out |= {x for x in re.split", "        return {re.split(r'\\s*(?:,|/|&|\\band\\b)\\s*', m.group(1))[0]}\n        out |= {x for x in re.split"),
 'F8 header not checked': ("    if lines_[:2] != want[:2]:", "    if False:"),
 'F9 sha not checked': ("        if full != (r.get('sha256') or '').strip():", "        if False:"),
 'F9 lexical last candidate': ("    if not os.path.exists(ap):\n        return", "    cands = sorted(glob.glob(os.path.join(root(), 'team', 'RESEARCH', 'PROCESS', '*', 'RULES_*_V*.md')))\n    if cands:\n        return open(cands[-1]).read().splitlines()\n    if not os.path.exists(ap):\n        return"),
}
src = open(os.path.join(SRC, 'handover_v1.py')).read()
for name, (a, b) in M.items():
    assert src.count(a) == 1, (name, src.count(a))
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'handover_v1.py'), 'w').write(src.replace(a, b))
    shutil.copy(os.path.join(SRC, 'test_handover_v1.py'), d)
    r = subprocess.run([sys.executable, '-B', os.path.join(d, 'test_handover_v1.py')], capture_output=True, text=True, timeout=300)
    fails = [l[5:] for l in r.stdout.splitlines() if l.startswith('FAIL ')]
    print('%-28s %s  %s' % (name, 'KILLED' if r.returncode else 'SURVIVED', '; '.join(fails)[:150]))
