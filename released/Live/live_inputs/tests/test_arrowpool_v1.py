"""test_arrowpool_v1.py (live_inputs V0_14_13, LIVE4 4 Dec 2026; the owner: RAM of live processes must be stable): every runner starts with
ARROW_DEFAULT_MEMORY_POOL=system. Measured 12:29Z on V0_14_12: main held 654 MB 'reclaimable' in pyarrow's own mimalloc pool (footprint names
it IOAccelerator). P1 live_inputs.sh exports it before any runner starts; P2 a Python started under that setting, after writing and reading
parquet 5 times (5 M rows), holds < 32 MB IOAccelerator (mimalloc, the default, keeps ~150 MB). Fails on V0_14_12 (P1).
USE: python3 -B test_arrowpool_v1.py <home dir>"""
import os, subprocess, sys
HOME = sys.argv[1]; fails = []
sh = open(os.path.join(HOME, 'live_inputs.sh')).read()
i = sh.find('export ARROW_DEFAULT_MEMORY_POOL=system'); j = sh.find('case "$cmd" in\ncheck)')
if i < 0 or (j >= 0 and i > j): fails.append('P1 live_inputs.sh does not export ARROW_DEFAULT_MEMORY_POOL=system before the runners')
code = r'''
import os, io, subprocess, numpy as np, pyarrow as pa, pyarrow.parquet as pq
assert pa.default_memory_pool().backend_name == 'system', pa.default_memory_pool().backend_name
for k in range(5):
    t = pa.table({'a': np.random.rand(5_000_000), 'b': np.arange(5_000_000)}); b = io.BytesIO(); pq.write_table(t, b, compression='zstd')
    t2 = pq.read_table(io.BytesIO(b.getvalue())); del t, t2, b
o = subprocess.run(['footprint', '-p', str(os.getpid())], capture_output=True, text=True).stdout
mb = 0.0
for l in o.splitlines():
    if l.strip().endswith('IOAccelerator'):
        x = l.split(); mb += sum(float(x[k]) * {'B': 1 / 2**20, 'KB': 1 / 1024, 'MB': 1, 'GB': 1024}[x[k + 1]] for k in (0, 2, 4))
print(mb)'''
p = subprocess.run([sys.executable, '-c', code], env=dict(os.environ, ARROW_DEFAULT_MEMORY_POOL='system'), capture_output=True, text=True)
r = float(p.stdout.strip() or 9e9)
if r >= 32: fails.append('P2 IOAccelerator %.0f MB under the system pool %s' % (r, p.stderr[-200:]))
print('ARROW POOL TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
