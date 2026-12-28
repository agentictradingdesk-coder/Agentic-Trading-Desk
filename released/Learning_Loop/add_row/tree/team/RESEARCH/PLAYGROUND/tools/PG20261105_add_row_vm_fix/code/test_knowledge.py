"""Planted tests for the KNOWLEDGE table of the learning loop (add_row.py writes it, loop_check.py --knowledge checks it), plus mutants
on the changed lines: each mutant must make a test FAIL. Seconds, temp folder, no real data.
Usage: python3 -B test_knowledge.py
"""
import hashlib, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))

METRICS = '# METRICS_V1 planted\n# SCALES: none\ncode\tcard_name\tshort\nA1.S01\tEF.a\ta\nC2.S04\tEF.b\tb\n'


def run(sd, s, *a):
    return subprocess.run([sys.executable, '-B', os.path.join(sd, s), *a], capture_output=True, text=True)


def row(**k):
    r = dict(kid='K1-01', mechanism='EXAMPLE_A', layer='MECHANISM', claim='a claim about why it happens', metric_codes='A1.S01',
             evidence_ref='team/RESEARCH/MAP.md', evidence_kind='OUR_CARD', waves='none', tries='none', status='HYPOTHESIS',
             depends_on='none', supersedes='none', topic='topic:EXAMPLE_A')
    r.update(k)
    return [f'{c}={v}' for c, v in r.items() if v is not None]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else ''


def tests(sd):
    fails = []
    with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as t2:
        os.makedirs(os.path.join(t, 'team', 'LAB3'))
        open(os.path.join(t, 'team', 'LAB3', 'METRICS_V1.tsv'), 'w').write(METRICS)
        kd = os.path.join(t, 'team', 'RESEARCH', 'KNOWLEDGE', 'ALARM')
        os.makedirs(kd)
        os.makedirs(os.path.join(t, 'team', 'RESEARCH', 'rcpt'))
        open(os.path.join(t, 'team', 'RESEARCH', 'MAP.md'), 'w').write('map')
        for g in ('G1.tsv', 'G2.tsv', 'G3.tsv'):
            open(os.path.join(t, 'team', 'RESEARCH', 'rcpt', g), 'w').write('grade')
        k = os.path.join(kd, 'KNOWLEDGE_SCOUT_V1.tsv')

        def must(name, code, *args, f=k):
            r = run(sd, 'add_row.py', f, *args)
            if (r.returncode == 0) != (code == 0):
                fails.append(f'{name}: exit {r.returncode} {(r.stderr or r.stdout)[-120:]}')
            return r
        # refusals on an empty table: nothing may be written
        must('blank claim', 1, *row(claim=' '))
        must('unknown layer', 1, *row(layer='SIGNAL'))
        must('unknown evidence_kind', 1, *row(evidence_kind='BLOG'))
        must('unknown status', 1, *row(status='PROVEN'))
        must('SUPPORTED from a card', 1, *row(status='SUPPORTED', evidence_kind='OUR_CARD', waves='12', evidence_ref='team/RESEARCH/rcpt/G1.tsv'))
        must('REFUTED from a note', 1, *row(status='REFUTED', evidence_kind='NOTE', waves='12', evidence_ref='team/RESEARCH/rcpt/G1.tsv'))
        must('SUPPORTED with waves none', 1, *row(status='SUPPORTED', evidence_kind='OUR_GRADE', waves='none', evidence_ref='team/RESEARCH/rcpt/G1.tsv'))
        must('SUPPORTED with waves 12.5', 1, *row(status='SUPPORTED', evidence_kind='OUR_GRADE', waves='12.5', evidence_ref='team/RESEARCH/rcpt/G1.tsv'))
        must('SUPPORTED with a missing receipt file', 1, *row(status='SUPPORTED', evidence_kind='OUR_GRADE', waves='12', evidence_ref='team/RESEARCH/rcpt/NOPE.tsv'))
        must('PAPER not HYPOTHESIS', 1, *row(evidence_kind='PAPER', status='REVIEW', evidence_ref='doi:10.1016/j.jfineco.2006.05.003'))
        must('PAPER RETIRED', 1, *row(evidence_kind='PAPER', status='RETIRED', evidence_ref='doi:10.1016/j.jfineco.2006.05.003'))
        must('metric code not in METRICS_V1', 1, *row(metric_codes='A1.S01,Z9.S99'))
        must('no evidence', 1, *row(evidence_ref='none'))
        must('waves a word', 1, *row(waves='many'))
        must('tries a word', 1, *row(tries='some'))
        must('depends_on unknown kid', 1, *row(depends_on='K9-99'))
        must('supersedes unknown kid', 1, *row(supersedes='K9-99'))
        must('seat differs from the file', 1, *row(seat='LAB1'))
        must('hand stamp after the clock', 1, *row(utc='2099-01-01T00:00:00Z'))
        must('not a clock stamp', 1, *row(utc='6 Nov'))
        must('unknown column', 1, *row(note='x'))
        must('missing column', 1, *row(topic=None))
        if 'is named KNOWLEDGE_<SEAT>' not in must('file name without a seat', 1, *row(), f=os.path.join(kd, 'KNOWLEDGE_V1.tsv')).stderr:
            fails.append('file name without a seat: not refused by its rule')
        lone = os.path.join(t2, 'elsewhere', 'KNOWLEDGE_SCOUT_V1.tsv')  # no team/LAB3 above it
        os.makedirs(os.path.dirname(lone))
        if 'no team/LAB3/METRICS_V1.tsv' not in must('table outside the forensics tree', 1, *row(), f=lone).stderr:
            fails.append('table outside the forensics tree: not refused by its rule')
        if os.path.exists(k) or os.path.exists(lone):
            fails.append('a refused row wrote the table')
        # good rows
        r = must('good HYPOTHESIS row', 0, *row())
        if os.path.exists(k):
            head, last = open(k).read().rstrip('\n').split('\n')[0].split('\t'), open(k).read().rstrip('\n').split('\n')[-1].split('\t')
            want = ['kid', 'utc', 'seat', 'mechanism', 'layer', 'claim', 'metric_codes', 'evidence_ref', 'evidence_kind', 'waves', 'tries', 'status',
                    'depends_on', 'supersedes', 'curator_ref', 'topic']
            if head != want:
                fails.append(f'header {head}')
            elif last[2] != 'SCOUT' or last[14] != 'none' or not last[1].endswith('Z'):
                fails.append(f'seat, curator_ref or utc not filled: {last}')
        must('used kid', 1, *row())
        n_twins = len([x for x in os.listdir(kd) if x.startswith('KNOWLEDGE_SCOUT_V1.tsv.pre_')])
        must('SUPPORTED from our grade', 0, *row(kid='K1-02', status='SUPPORTED', evidence_kind='OUR_GRADE', waves='14', evidence_ref='job 20270001 team/RESEARCH/rcpt/G1.tsv'))
        if len([x for x in os.listdir(kd) if x.startswith('KNOWLEDGE_SCOUT_V1.tsv.pre_')]) != n_twins + 1:
            fails.append('no twin before the append')
        must('PAPER HYPOTHESIS', 0, *row(kid='K1-03', evidence_kind='PAPER', evidence_ref='doi:10.1016/j.jfineco.2006.05.003', metric_codes='none'))
        must('two metric codes, two depends', 0, *row(kid='K1-04', layer='GOOD', metric_codes='A1.S01,C2.S04', depends_on='K1-01,K1-02'))
        must('independent row', 0, *row(kid='K1-05', layer='OBSERVE'))
        must('dependent of a dependent', 0, *row(kid='K1-06', layer='BAD', depends_on='K1-04'))
        must('dependent two', 0, *row(kid='K1-07', layer='ARCHETYPE', depends_on='K1-02'))
        must('other mechanism', 0, *row(kid='K3-01', mechanism='EXAMPLE_B', layer='MECHANISM', depends_on='K1-01'))
        must('a curator ref given', 0, *row(kid='K1-08', layer='BACKGROUND', curator_ref='CURATED_V8:L12'))
        must('REVIEW written as a word', 0, *row(kid='K1-09', status='REVIEW'))
        must('supersedes itself', 1, *row(kid='K1-10', supersedes='K1-10'))
        o = run(sd, 'loop_check.py', k, '--knowledge')
        if o.returncode != 0 or 'REVIEW\t' in o.stdout:
            fails.append('clean table not passed or REVIEW without a refutation: ' + o.stdout[-300:])
        # the cascade: refute K1-02 by a correction row; its 2 dependents K1-04, K1-07 (and K1-06 through K1-04) show REVIEW
        if not os.path.exists(k):
            return fails + ['good rows not written']
        must('correction REFUTED', 0, *row(kid='K1-02_C1', status='REFUTED', evidence_kind='OUR_GRADE', waves='9', evidence_ref='team/RESEARCH/rcpt/G2.tsv', supersedes='K1-02'))
        before = sha(k)
        o = run(sd, 'loop_check.py', k, '--knowledge')
        rev = {l.split('\t')[1] for l in o.stdout.split('\n') if l.startswith('REVIEW\t')}
        if rev != {'K1-04', 'K1-07', 'K1-06'}:
            fails.append(f'cascade: REVIEW rows {sorted(rev)}, want K1-04 K1-06 K1-07')
        if sha(k) != before:
            fails.append('loop_check edited the table')
        if o.returncode != 0:
            fails.append('a REVIEW view is not a problem of the table: ' + o.stdout[-200:])
        # RETIRED also cascades
        must('correction RETIRED', 0, *row(kid='K1-01_C1', status='RETIRED', supersedes='K1-01'))
        o = run(sd, 'loop_check.py', k, '--knowledge')
        rev = {l.split('\t')[1] for l in o.stdout.split('\n') if l.startswith('REVIEW\t')}
        if rev != {'K1-04', 'K1-07', 'K1-06', 'K3-01'}:
            fails.append(f'RETIRED cascade: REVIEW rows {sorted(rev)}')
        # the page: one mechanism, live rows only, the view status
        o = run(sd, 'loop_check.py', k, '--knowledge', '--mechanism', 'EXAMPLE_A')
        page = [l.split('\t') for l in o.stdout.split('\n') if l.startswith('PAGE\t')]
        kids = [p[2] for p in page]
        if 'K3-01' in kids or 'K1-02' in kids or 'K1-01' in kids or 'K1-02_C1' not in kids or 'K1-05' not in kids:
            fails.append(f'page rows wrong: {kids}')
        st = {p[2]: p[3] for p in page}
        if st.get('K1-04') != 'REVIEW' or st.get('K1-05') != 'HYPOTHESIS' or st.get('K1-02_C1') != 'REFUTED':
            fails.append(f'page status wrong: {st}')
        lay = [p[1] for p in page]
        order = ['OBSERVE', 'MECHANISM', 'ARCHETYPE', 'GOOD', 'BAD', 'BACKGROUND']
        if lay != sorted(lay, key=order.index):
            fails.append(f'page not in layer order: {lay}')
        open(os.path.join(kd, 'KNOWLEDGE_V1.tsv'), 'w').write(open(k).read())
        if 'REFUSED' not in run(sd, 'loop_check.py', os.path.join(kd, 'KNOWLEDGE_V1.tsv'), '--knowledge').stderr:
            fails.append('loop_check took a file not named KNOWLEDGE_<SEAT>_V<n>.tsv')
        open(lone, 'w').write(open(k).read())
        if 'REFUSED' not in run(sd, 'loop_check.py', lone, '--knowledge').stderr:
            fails.append('loop_check took a table with no METRICS_V1 above it')
        if run(sd, 'loop_check.py', k, '--knowledge', '--mechanism', 'NOPE').returncode == 0:
            fails.append('a page of a mechanism with no rows passed')
        # loop_check refuses hand rows that add_row would refuse
        keep = open(k).read()
        last = keep.rstrip('\n').split('\n')[-1].split('\t')
        for name, idx, val in (('hand SUPPORTED from a note', None, None), ('hand row with no evidence', 7, 'none'), ('hand bad layer', 4, 'SIGNAL'),
                               ('hand dup kid', 0, 'K1-05'), ('hand unknown metric', 6, 'Z9.S99'), ('hand bad stamp', 1, 'today'), ('hand other seat', 2, 'LAB1')):
            b = list(last)
            b[0] = 'H1'
            if idx is None:
                b[11], b[8], b[9], b[7] = 'SUPPORTED', 'NOTE', '5', 'team/RESEARCH/rcpt/G3.tsv'
            else:
                b[idx] = val
            open(k, 'w').write(keep + '\t'.join(b) + '\n')
            if run(sd, 'loop_check.py', k, '--knowledge').returncode == 0:
                fails.append(f'{name} not caught')
        b = list(last)
        b[0], b[11], b[8], b[9], b[7] = 'H2', 'SUPPORTED', 'OUR_GRADE', '5', 'team/RESEARCH/rcpt/G3.tsv'
        open(k, 'w').write(keep + '\t'.join(b) + '\n')
        if run(sd, 'loop_check.py', k, '--knowledge').returncode != 0:
            fails.append('hand row that add_row would accept refused')
        os.rename(os.path.join(t, 'team', 'RESEARCH', 'rcpt', 'G3.tsv'), os.path.join(t, 'G3_moved.tsv'))
        o = run(sd, 'loop_check.py', k, '--knowledge')
        if o.returncode == 0 or 'evidence file' not in o.stdout:
            fails.append('SUPPORTED row whose receipt file is gone not caught')
        open(k, 'w').write(keep + 'SHORT\trow\n')
        if 'fields, want' not in run(sd, 'loop_check.py', k, '--knowledge').stdout:
            fails.append('short row not caught')
        open(k, 'w').write(keep.replace('curator_ref', 'curator', 1))
        if run(sd, 'loop_check.py', k, '--knowledge').returncode == 0:
            fails.append('wrong header not caught')
        open(k, 'w').write(keep)
    return fails


MUTANTS = [
    ('common.py', "if blank:\n        p.append", "if False:\n        p.append"),
    ('common.py', "if rec['layer'] not in K_LAYERS:", "if False:"),
    ('common.py', "if rec['evidence_kind'] not in K_EVIDENCE:", "if False:"),
    ('common.py', "if rec['status'] not in K_STATUSES:", "if False:"),
    ('common.py', "if rec['evidence_kind'] != 'OUR_GRADE':", "if False:"),
    ('common.py', "if not rec['waves'].isdigit():", "if False:"),
    ('common.py', "if not evidence_files(rec['evidence_ref'], root):", "if False:"),
    ('common.py', "if rec['evidence_kind'] == 'PAPER' and rec['status'] != 'HYPOTHESIS':", "if False:"),
    ('common.py', "if rec['evidence_ref'].strip().lower() in NO_WORDS:", "if False:"),
    ('common.py', "if not (rec[c].isdigit() or rec[c] == 'none'):", "if False:"),
    ('common.py', "bad = [c for c in rec['metric_codes'].split(',') if c.strip() not in codes]", "bad = []"),
    ('common.py', "if d.strip() not in kids]", "if False]"),
    ('common.py', "if rec['supersedes'] != 'none' and rec['supersedes'] not in kids:", "if False:"),
    ('common.py', "if os.path.isfile(os.path.join(d, 'team', 'LAB3', 'METRICS_V1.tsv')):", "if True:"),
    ('common.py', "if l.strip() and not l.startswith('#')]", "if l.strip()]"),
    ('common.py', "if r['supersedes'] != 'none':\n            later[r['supersedes']] = r['kid']", "if False:\n            later[r['supersedes']] = r['kid']"),
    ('common.py', "dead = {k for k in byid if byid[head(k)]['status'] in DEAD}", "dead = set()"),
    ('common.py', "if h in dead or h in review", "if h in dead"),
    ('common.py', "live = [r for r in rows if r['kid'] not in later]", "live = list(rows)"),
    ('common.py', "shown = {k: 'REVIEW' if k in review else byid[head(k)]['status'] for k in byid}", "shown = {k: byid[k]['status'] for k in byid}"),
    ('add_row.py', "if not root:\n            sys.exit(f'no team", "if False:\n            sys.exit(f'no team"),
    ('loop_check.py', "if not m or not os.path.isfile(path):", "if not os.path.isfile(path):"),
    ('loop_check.py', "if not root:\n        sys.exit(", "if False:\n        sys.exit("),
    ('add_row.py', "rec.setdefault('seat', m.group(1))", "rec.setdefault('seat', 'X')"),
    ('add_row.py', "rec.setdefault('curator_ref', 'none')", "pass"),
    ('add_row.py', "if rec['seat'] != m.group(1):", "if False:"),
    ('add_row.py', "if not m:\n            sys.exit('a KNOWLEDGE", "if False:\n            sys.exit('a KNOWLEDGE"),
    ('add_row.py', "probs = knowledge_problems(rec, kids, metric_codes(root), root)", "probs = []"),
    ('add_row.py', "if rec['id'] in {r[0] for r in body}:", "if False:"),
    ('add_row.py', "rec['id'] = rec['kid']", "rec['id'] = 'X'"),
    ('loop_check.py', "if r['kid'] in seen:", "if False:"),
    ('loop_check.py', "problems += [f'{r[\"kid\"]}: {x}' for x in knowledge_problems(r, seen, codes, root)]", "pass"),
    ('loop_check.py', "if r['seat'] != m.group(1):", "if False:"),
    ('loop_check.py', "if not STAMP.match(r['utc']):", "if False:"),
    ('loop_check.py', "if r['mechanism'] == a.mechanism]", "]"),
    ('loop_check.py', "key=lambda r: K_LAYERS_ORDER.index(r['layer'])", "key=lambda r: 0"),
    ('loop_check.py', "if not page:", "if False:"),
    ('loop_check.py', "got = rows(path, KNOWLEDGE_COLS, problems)", "got = rows(path, None, problems)"),
]


def main():
    f = tests(HERE)
    print('TESTS', 'PASS' if not f else f)
    survived = 0
    for s, old, new in MUTANTS:
        with tempfile.TemporaryDirectory() as t:
            for n in os.listdir(HERE):
                if n.endswith('.py'):
                    shutil.copyfile(os.path.join(HERE, n), os.path.join(t, n))  # copyfile: the install is read-only
            src = open(os.path.join(t, s)).read()
            assert src.count(old) == 1, (s, old)
            open(os.path.join(t, s), 'w').write(src.replace(old, new))
            if not tests(t):
                survived += 1
                print('SURVIVED', s, old)
    print(f'MUTANTS killed {len(MUTANTS) - survived} of {len(MUTANTS)}')
    sys.exit(1 if f or survived else 0)


if __name__ == '__main__':
    main()
