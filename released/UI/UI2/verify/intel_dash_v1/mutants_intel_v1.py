#!/usr/bin/env python3
"""mutants_intel_v1.py -- UI 27 Oct 2026: each mutant must make the unit tests FAIL. Run: python3 -B mutants_intel_v1.py <code dir> <static dir>"""
import os, shutil, subprocess, sys, tempfile
CODE, STATIC = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))
PY = [("if sha != rec.get('intel_sha16'):", "if False:"),
      ("if st not in INTEL_GOOD:", "if False:"),
      ("for m in (INTEL_DAY_RE.match(n) for n in names) if m and os.path.isdir(os.path.join(root, m.group(0)))),\n                  reverse=True)",
       "for m in (INTEL_DAY_RE.match(n) for n in names) if m and os.path.isdir(os.path.join(root, m.group(0)))),\n                  reverse=False)"),
      ("if not isinstance(data, dict) or str(data.get('day')) != d:", "if not isinstance(data, dict):"),
      ("INTEL_DAY_RE = re.compile(r'^day=(\\d{8})$')", "INTEL_DAY_RE = re.compile(r'^day=(\\d{7,9})')"),
      ("key = (fp, fs.st_mtime_ns, fs.st_size, rs.st_mtime_ns)", "key = (fp,)"),
      ("        hist.reverse()", "        pass"),
      ("    if INTEL_VERSION and rec.get('version') != INTEL_VERSION:", "    if False:"),
      ("            out['derived'] = {k: v for k, v in d.items() if v is None or isinstance(v, scalar)}", "            pass"),
      ("            elif plain and (v is None or isinstance(v, scalar)):", "            elif False:"),
      ("        if len(hist) >= INTEL_HISTORY_DAYS:", "        if len(hist) >= INTEL_HISTORY_DAYS + 1:"),
      ("            if newest is None:\n                skipped.append", "            if True:\n                skipped.append")]
JS = [("var HIGH = ['top', '95 to 99%', '99 to 99.9%']", "var HIGH = ['top', '90 to 95%', '99 to 99.9%']"),
      ("LOW = ['bottom', '0.1 to 1%', '1 to 5%']", "LOW = ['bottom', '0.1 to 1%', '5 to 10%']"),
      ("if (isMinus(w)) return starts(w, HIGH) ? 'low' : '';", "if (isMinus(w)) return starts(w, HIGH) ? 'high' : '';"),
      ("return long ? 'below zero, ' + core + ' of its own below-zero values' : 'below zero · ' + core;", "return w;"),
      ("if (y == null) { pen = false; return; }", "if (y == null) { return; }"),
      ("return num(v) ? (hi === lo ? 0.5 : (v - lo) / (hi - lo)) : null;", "return num(v) ? (hi === lo ? 0.5 : (v - lo) / (hi - lo)) : 0;"),
      ("return (r && REASONS[r]) || 'Unavailable';", "return (r && REASONS[r]) || '';"),
      ("return nx === ny ? 0 : nx ? 1 : -1;", "return nx === ny ? 0 : nx ? -1 : 1;"),
      ("var s = Math.abs(v * 100).toFixed(4);", "var s = Math.abs(v).toFixed(4);"),
      ("return { text: t == null ? reasonWord(c.reason || (c.value == null ? 'NO_VALUE' : null)) : t,", "return { text: t == null ? '0' : t,"),
      ("if (a >= 1e6) return s + '$' + (a / 1e6).toFixed(1) + 'M';", "if (a >= 1e6) return s + '$' + (a / 1e6).toFixed(0) + 'M';")]
def run(kind, src, old, new):
    d = tempfile.mkdtemp(); f = os.path.join(d, os.path.basename(src)); s = open(src).read()
    assert s.count(old) == 1, 'mutant site not found once: ' + old[:50]
    open(f, 'w').write(s.replace(old, new))
    cmd = [sys.executable, '-B', os.path.join(HERE, 'test_intel_reader_v1.py'), f] if kind == 'py' else ['node', os.path.join(HERE, 'test_intel_fmt_v1.js'), f]
    r = subprocess.run(cmd, capture_output=True, text=True); shutil.rmtree(d); return r.returncode != 0
k = 0; tot = 0
for o, n in PY: tot += 1; ok = run('py', os.path.join(CODE, 'u2_faces', 'dashboard.py'), o, n); k += ok; print('KILLED' if ok else 'SURVIVED', 'py', o[:60].replace('\n', ' '))
for o, n in JS: tot += 1; ok = run('js', os.path.join(STATIC, 'dashboard.js'), o, n); k += ok; print('KILLED' if ok else 'SURVIVED', 'js', o[:60])
print('MUTANTS %d/%d killed' % (k, tot)); sys.exit(0 if k == tot else 1)
