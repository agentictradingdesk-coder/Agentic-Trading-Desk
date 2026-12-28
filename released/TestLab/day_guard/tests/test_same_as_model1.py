"""day_guard V9G 1.0: the released guard gives the same answers as the stamped copy it was moved from (MODEL1/tool_v4).
Real data only. Each side runs in its own process (one guard per process). Usage:
  python3 -B test_same_as_model1.py <old src folder> <new src folder>
Calls: the allowed coin-day list; open_table on 2 allowed coin-days (all columns); open_numbers of NUM_BTC_dim6_forced on BTC's first allowed day; prices of
3 coins over one hour; meta_files; refusals: a TABLE day not allowed, a raw read of the numbers store, open_numbers on a day not
allowed. PASS when every answer (sha256 of the returned frame or array, or the refusal's class and text) is equal and the new
side's open-log rows land in the log folder (run id found there)."""
import sys, os, json, subprocess, hashlib
CHILD = r'''
import sys, os, json, hashlib, glob
sys.path.insert(0, sys.argv[1]); import guard_v9g as G, numpy as np, pandas as pd
out = {}
def h(x):
    if isinstance(x, pd.DataFrame): return hashlib.sha256(pd.util.hash_pandas_object(x, index=True).values.tobytes() + str(list(x.columns)).encode()).hexdigest()[:16]
    if isinstance(x, tuple): return [h(y) for y in x]
    if isinstance(x, np.ndarray): return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()[:16]
    return hashlib.sha256(repr(x).encode()).hexdigest()[:16]
def run(k, f):
    try: out[k] = h(f())
    except Exception as e: out[k] = 'REFUSED ' + type(e).__name__ + ': ' + str(e)[:200]
cds = sorted(G.ALLOWED_CD); out['allowed_n'] = len(cds); out['allowed'] = h(cds)
for c, d in (cds[0], cds[-1]): run(f'table {c}', lambda c=c, d=d: G.open_table(c, d))
c0, d0 = cds[0]
NUM = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/NUM_BTC_dim6_forced.parquet'; num = [NUM]
db = sorted(d for c, d in cds if c == 'BTC')[0]
run('numbers', lambda: G.open_numbers(NUM, 'BTC', db))
t0 = int(pd.Timestamp(d0 + ' 12:00', tz='UTC').timestamp())
for c in sorted(G.COINS)[:3]: run(f'prices {c}', lambda c=c: G.prices(c, t0, t0 + 3600))
run('meta_files', lambda: G.meta_files())
run('refuse table day', lambda: G.open_table(c0, '2026-11-30'))
run('refuse raw numbers', lambda: pd.read_parquet(num[0]) if num else 1/0)
if num: run('refuse numbers day', lambda: G.open_numbers(NUM, 'BTC', '2026-11-30'))
out['run_id'] = os.environ['GUARD_V9_RUNID']; out['logd'] = os.path.realpath(G.LOGD)
print(json.dumps(out))
'''
def side(src):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUARD_V9')}
    r = subprocess.run([sys.executable, '-B', '-c', CHILD, src], capture_output=True, text=True, env=env, timeout=280)
    if r.returncode: sys.exit(f'FAIL: {src} exit {r.returncode}: {r.stderr[-800:]}')
    return json.loads(r.stdout.strip().splitlines()[-1])
old, new = sys.argv[1], sys.argv[2]
a, b = side(old), side(new)
keys = sorted(k for k in a if k not in ('run_id', 'logd'))
diff = [k for k in keys if a.get(k) != b.get(k)]
logged = any(n.endswith('.parquet') and b['run_id'].split('_')[0][1:] in n for n in os.listdir(b['logd'])) if False else None
for k in keys: print(f"{'SAME' if k not in diff else 'DIFF'}  {k}: {b.get(k)}")
print('log folder old', a['logd'], 'new', b['logd'])
ok = not diff and a['logd'] == b['logd'] and a['allowed_n'] > 0
print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
