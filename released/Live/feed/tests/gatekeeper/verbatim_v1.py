"""verbatim_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026): the proof that V1.3 MOVED the gatekeeper's V1.2 code and did not rewrite it. For
every function, class and constant of the gatekeeper's modules in code/ (gk_*.py and the two entries), the V1.2 definition of the same
name in feed_gatekeeper.py or feed_gatekeeper_v4.py must have the same source text once the declared name changes are applied to the V1.2
text; every other definition must be listed in NEW_OR_CHANGED with its reason, and when it has a V1.2 origin (ORIGIN) the lines that
differ from it are counted and shown, so a reviewer reads only those.
USE: python3 -B verbatim_v1.py <V1.2 folder with feed_gatekeeper.py and feed_gatekeeper_v4.py> <V1.3 code/>   (exit 0 = all accounted for)"""
import ast
import difflib
import os
import sys

OLD_FILES = ('feed_gatekeeper.py', 'feed_gatekeeper_v4.py')
TEXT = [('V3.read_gate(', 'read_gate('), ('V3.write_gate(', 'write_gate('), ('V3.STALE_S', 'STALE_S'), ('V3.FEED2_HEALTH', 'FEED2_HEALTH'),
        ('for s in HEAVY]', 'for s in LAG_STREAMS]'), ("__import__('calendar').timegm(", 'calendar.timegm(')]   # V1.2 -> V1.3, on V1.2 text only
NEW_OR_CHANGED = {
    'CALM_TICKS,RISE_ROWS,RISE_FLOOR_MS,CALM_S': "V4's line without its own STALE_S (300 = V3's STALE_S: one definition)",
    'read_last': "V4's feed_rows, the one tail reader (max_bytes given by each caller: 2 MB for the old journal, 8 MB for feed_v2)",
    'old_view': "new: the per-row half of V3's tail_rows (one old-recorder row as the gate counts it)",
    'feed2_view': "new: the second half of V3's feed2_rows (after its read), unchanged lines",
    'tail_rows': "V3's tail_rows = read_last + old_view (the same rows; JSON that is not an object raises AttributeError in both, the "
                 "message naming the oldest such row instead of the newest)",
    'feed2_rows': "V3's feed2_rows = read_last(n + 1) + feed2_view",
    'feed_rows': "V4's feed_rows = read_last (8 MB)",
    'v3_decision': "new: V3 tick's middle (the rule at `now` for a gate reading `current`; reads the health, writes nothing)",
    'tick_v3': "V3's tick: read the gate, v3_decision, write on a change",
    'tick_v4': "V4's tick: v3_decision(health_dir, now, 'RUN', STALE_S, feed2_dir) instead of _v3_decision's swap of V3's read_gate and "
               "write_gate (the same answer: V1.2 asked V3 as if the gate read RUN and dropped its write)",
    'HEAVY': "V4's alias of V3's LAG_STREAMS, kept in the entry for its readers (a comment added)",
    '__all__': "new: each entry's public names (V1.2's, so the tests change only their path lines)",
    'decide_v4': "V4's text; two lines typed for pyright with the same tests: the rising rule compares `up` (= rv once None is not in rv), "
                 "and the 5-minute rule calls write_max once a row (pure)",
}
ORIGIN = {'decide_v4': 'decide_v4', 'read_last': 'feed_rows', 'feed2_view': 'feed2_rows', 'tail_rows': 'tail_rows', 'feed2_rows': 'feed2_rows', 'feed_rows': 'feed_rows',
          'v3_decision': 'tick', 'tick_v3': 'tick', 'tick_v4': 'tick', 'HEAVY': 'HEAVY',
          'CALM_TICKS,RISE_ROWS,RISE_FLOOR_MS,CALM_S': 'CALM_TICKS,RISE_ROWS,RISE_FLOOR_MS,CALM_S,STALE_S'}
GONE = {'_v3_decision': "V4's swap of V3's read_gate and write_gate for one call: replaced by v3_decision (D-GK1)"}


def defs(path):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    lines = src.splitlines(); out = {}
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            name = n.name
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            name = n.targets[0].id
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple):
            name = ','.join(e.id for e in n.targets[0].elts if isinstance(e, ast.Name))
        else:
            continue
        out[name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
    return out


def norm(text):
    for a, b in TEXT:
        text = text.replace(a, b)
    return text


def mine(f):
    return f.endswith('.py') and (f.startswith('gk_') or f in OLD_FILES)


def main(old_dir, new_dir):
    old = {}
    for f in OLD_FILES:
        for k, v in defs(os.path.join(old_dir, f)).items():
            old.setdefault(k, []).append((f, norm(v)))
    same, other, bad, used = 0, [], [], set()
    for f in sorted(x for x in os.listdir(new_dir) if mine(x)):
        for name, text in defs(os.path.join(new_dir, f)).items():
            cands = old.get(name, [])
            hit = [of for of, v in cands if v == text]
            if hit:
                same += 1; used.add((hit[0], name)); continue
            if name in NEW_OR_CHANGED:
                note = ''
                o = ORIGIN.get(name)
                if o:
                    src = [(of, v) for of, v in old.get(o, [])]
                    if name == 'tick_v4':
                        src = [x for x in src if x[0] == 'feed_gatekeeper_v4.py']
                    elif o == 'tick':
                        src = [x for x in src if x[0] == 'feed_gatekeeper.py']
                    if src:
                        of, v = src[0]; used.add((of, o))
                        d = [x for x in difflib.unified_diff(v.splitlines(), text.splitlines(), lineterm='', n=0) if x[:1] in '+-' and x[:3] not in ('+++', '---')]
                        note = ' [vs V1.2 %s:%s: %d lines out, %d in]' % (of, o, sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                        if len(d) <= 8:
                            note += ''.join('\n      %s' % x[:150] for x in d)
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.2: %s)' % (f[:-3], name, ', '.join(x for x, _ in cands) or 'none'))
    left = sorted('%s:%s' % k for k in ((of, n) for n, vs in old.items() for of, _ in vs) if k not in used and k[1] not in GONE
                  and not any(k[1] == n2 for _, n2 in used))
    for n, why in GONE.items():
        other.append('(gone) %s: %s' % (n, why))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.2 DEFINITION NOT FOUND IN V1.3 ' + x)
    bad += left
    print('VERBATIM %s: %d definitions moved as they were, %d new or changed by design (listed), %d unexplained' % (
        'PASS' if not bad else 'FAIL', same, len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
