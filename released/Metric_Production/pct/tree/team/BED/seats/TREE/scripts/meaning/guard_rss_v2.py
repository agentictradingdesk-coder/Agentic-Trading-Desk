"""TREE (job law, 4,096 MB): run one command, poll its RSS (and its children's) every 0.05 s with ps (v2: J25785 BOOKX BTC reached 4,190 MB between 0.2 s polls), kill it at the cap.
USE: python3 guard_rss_v1.py <cap_mb> -- <command ...>   exit: the command's rc, or 137 when the guard killed it. Prints PEAK_MB."""
import os, signal, subprocess, sys, time
cap = float(sys.argv[1]); cmd = sys.argv[sys.argv.index('--') + 1:]
p = subprocess.Popen(cmd, start_new_session=True)
peak = 0.0; killed = False


def tree_rss_mb(pid):
    try:
        out = subprocess.run(['ps', '-A', '-o', 'pid=,ppid=,rss='], capture_output=True, text=True).stdout.split('\n')
    except Exception:
        return 0.0
    kids, rss = {}, {}
    for l in out:
        f = l.split()
        if len(f) == 3:
            a, b, r = int(f[0]), int(f[1]), int(f[2]); kids.setdefault(b, []).append(a); rss[a] = r
    tot, st = 0, [pid]
    while st:
        x = st.pop(); tot += rss.get(x, 0); st += kids.get(x, [])
    return tot / 1024.0


while p.poll() is None:
    m = tree_rss_mb(p.pid); peak = max(peak, m)
    if m > cap:
        killed = True
        os.killpg(p.pid, signal.SIGKILL)
        break
    time.sleep(0.05)
rc = p.wait()
print('PEAK_MB %.0f%s' % (peak, ' KILLED_AT_CAP %.0f' % cap if killed else ''), flush=True)
sys.exit(137 if killed else rc)
