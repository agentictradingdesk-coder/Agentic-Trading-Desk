"""test_mediumzone_v1.py (live_inputs V0_14_12, LIVE4 4 Dec 2026; the owner: Memory Used must not sit at 50 GB): every runner starts with
MallocMediumZone=0. Z1 live_inputs.sh exports it before any runner starts; Z2 a Python started under that setting holds no freed memory as
'reclaimable' (freeing 1.6 GB of 800 KB arrays: < 64 MB left; macOS's default medium zone keeps ~1 GB of it, counted as used). Fails on
V0_14_11 (Z1). USE: python3 -B test_mediumzone_v1.py <home dir>"""
import os, subprocess, sys
HOME = sys.argv[1]; fails = []
sh = open(os.path.join(HOME, 'live_inputs.sh')).read()
i = sh.find('export MallocMediumZone=0'); j = sh.find('case "$cmd" in\ncheck)')
if i < 0 or (j >= 0 and i > j): fails.append('Z1 live_inputs.sh does not export MallocMediumZone=0 before the runners')
code = r'''
import os, subprocess, numpy as np
xs = [np.ones(100_000) * i for i in range(2000)]; del xs
o = subprocess.run(['footprint', '-p', str(os.getpid())], capture_output=True, text=True).stdout
t = [l for l in o.splitlines() if l.strip().endswith('TOTAL')][-1].split(); v, u = float(t[4]), t[5]
print(v * {'B': 1 / 2**20, 'KB': 1 / 1024, 'MB': 1, 'GB': 1024}[u])'''
r = float(subprocess.run([sys.executable, '-c', code], env=dict(os.environ, MallocMediumZone='0'), capture_output=True, text=True).stdout.strip() or 9e9)
if r >= 64: fails.append('Z2 reclaimable %.0f MB under MallocMediumZone=0' % r)
print('MEDIUM ZONE TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
