#!/usr/bin/env python3
"""ll_rss_log_v1.py (LIVE4 V72, 3 Nov 2026; the owner: about 13 GB for the whole live layer, stable across the day): every 300 s, the memory of each live process and the Mac's, one line each into <out>/rss_<D>.tsv. python3 -B ll_rss_log_v1.py <out> <minutes>"""
import os, subprocess, sys, threading, time
out, minutes = sys.argv[1], float(sys.argv[2]); os.makedirs(out, exist_ok=True); end = time.time() + minutes * 60
NAMES = {'ll_inputs_run': 'main', 'll_coin_run': 'coin', 'll_flush_run': 'flush', 'll_ctxm_run': 'ctxm', 'livelayer_v1_shadow': 'live_layer', 'feed_v2_main': 'recorder'}   # first match only: main's command line names feed_v2 code too (3 Nov 07:54Z it was counted twice, ctxm not at all)
while time.time() < end:
    t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); rows = []; tot = 0
    for l in subprocess.run(['ps', 'ax', '-o', 'pid=,command='], capture_output=True, text=True).stdout.splitlines():
        a = l.strip().split(None, 1)   # memory = footprint (as Activity Monitor), not rss: macOS compresses pages, so rss fell from 6.7 to 1.8 GB in 10 min with nothing freed (3 Nov 08:02Z)
        for k, n in NAMES.items():
            if len(a) > 1 and k in a[1] and 'grep' not in a[1]:
                fp = subprocess.run(['footprint', '-p', a[0]], capture_output=True, text=True).stdout; i = fp.find('Footprint: '); gb = float(fp[i + 11:].split()[0]) / 1024 if i >= 0 else float('nan'); rows.append((n, gb)); tot += gb if n != 'recorder' else 0
                break
    vm = subprocess.run(['vm_stat'], capture_output=True, text=True).stdout; free = next((int(x.split()[-1].rstrip('.')) for x in vm.splitlines() if x.startswith('Pages free')), 0) * 16384 / 2**30
    sw = subprocess.run(['sysctl', '-n', 'vm.swapusage'], capture_output=True, text=True).stdout.split('used = ')[1].split()[0]
    with open(os.path.join(out, 'mem_%s.tsv' % t[:10].replace('-', '')), 'a') as f:
        for n, gb in rows:
            f.write('%s\t%s\t%.2f\n' % (t, n, gb))
        f.write('%s\tlive_total\t%.2f\n%s\tmac_free\t%.2f\n%s\tswap_used\t%s\n' % (t, tot, t, free, t, sw))
    threading.Event().wait(300)
