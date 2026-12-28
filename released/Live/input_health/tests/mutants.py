"""Mutants of health_core.py: each must make test_health_core.py or test_review_m1_m7.py fail (ARCHITECTURE.md 12.3). Runs in a temp copy; the home is untouched.
The copy is made with copyfile (no mode copy), so it runs from a read-only install too (T2A, 6 Nov 2026: copytree copied mode 400 and every mutant write failed)."""
import os, shutil, subprocess, sys, tempfile
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(HOME, 'code', 'health_core.py')).read()
MUTANTS = [
    ('carried counts as fresh', "elif word == 'CARRIED':", "elif False:"),
    ('carry refreshes age', "self.hist_t.append(avail); self.hist_run.append(self.run)", "self.hist_t.append(max(avail, now)); self.hist_run.append(self.run)"),
    ('no recovery after a hole', "self.run = 1                                # first", "self.run = 99                               # first"),
    ('VALID when health silent', "bad.append('HEALTH_SILENT')", "pass"),
    ('limit off by one', "if age <= r.max_stale_s:", "if age < r.max_stale_s:"),
    ('state from a later arrival', "i = bisect.bisect_right(self.hist_t, now) - 1", "i = len(self.hist_t) - 1"),
    ('lookahead', "k = bisect.bisect_right(p, (now, float('inf')))", "k = len(p)"),
    ('older event makes fresher', "if self.last_event is not None and ev <= self.last_event:", "if False:"),
    ('hole not recorded', "self.holes.append((self.last_avail + self.row.max_stale_s, avail))", "pass"),
    ('silent refusal', "self.log_lines.append('%.6f\\tVERDICT", "(lambda *a: None)('%.6f\\tVERDICT"),
    ('future sample applied', "if event_ts > avail_ts + FUTURE_TOL_S:", "if False:"),
    ('upstream ignored', "if RANK[uw] > RANK[w]:", "if False:"),
    ('revision from a later arrival', "got = [r for a, r in t.revs.get(float(event_ts), ()) if a <= now]", "got = [r for a, r in t.revs.get(float(event_ts), ())]"),
    ('snapshot never expires', "if age > max_age_s:", "if False:"),
    ('upstream cause dropped', "'(%s)' % cause if cause else ''", "''"),
]
TESTS = ['test_health_core.py', 'test_review_m1_m7.py']
bad = 0
for name, old, new in MUTANTS:
    if SRC.count(old) != 1:
        print('MUTANT NOT APPLIED', name); bad += 1; continue
    d = tempfile.mkdtemp(dir=os.environ.get('IH_TMP'))
    shutil.copytree(HOME, os.path.join(d, 'h'), ignore=shutil.ignore_patterns('.twins', '__pycache__', '*.pre_*'), copy_function=shutil.copyfile)   # copyfile: a read-only install (files 400) gives a writable copy (T2A)
    open(os.path.join(d, 'h', 'code', 'health_core.py'), 'w').write(SRC.replace(old, new))
    rc = [subprocess.run([sys.executable, '-B', os.path.join(d, 'h', 'tests', t)], capture_output=True, text=True).returncode for t in TESTS]
    print('KILLED  ' if any(rc) else 'SURVIVED', name); bad += (not any(rc))
print('MUTANTS %d/%d killed' % (len(MUTANTS) - bad, len(MUTANTS)))
sys.exit(1 if bad else 0)
