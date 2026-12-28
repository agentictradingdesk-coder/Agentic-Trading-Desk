"""gk_l2_inputs.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L2, the gatekeeper): what the gatekeeper reads: the last rows of a health
file, the gate's own first line, its machine samples and this Mac's load and CPU idle. read_last is V4's feed_rows (the one tail reader:
V3's tail_rows and feed2_rows read the same way, 2 MB and 8 MB back); read_gate (V3), read_machine, cpu_idle, machine_sample (V4),
moved verbatim."""
import json
import os
import subprocess


def read_last(path, n, max_bytes):
    """the last n parseable JSON rows of a jsonl file, oldest first (a torn last line skipped); V4's feed_rows"""
    with open(path, 'rb') as f:
        size = os.path.getsize(path); f.seek(max(0, size - max_bytes)); lines = f.read().split(b'\n')
    out = []
    for l in reversed(lines):
        try:
            out.append(json.loads(l))
        except ValueError:
            continue
        if len(out) >= n:
            break
    return out[::-1]


def read_gate(gate):
    try:
        with open(gate) as f: first = f.readline().strip().upper()
        return first if first in ('RUN', 'PAUSE') else 'PAUSE'
    except OSError:
        return 'PAUSE'


def cpu_idle():
    """this Mac's CPU idle pct from iostat's second 1 s sample (the first is since boot); None when unreadable (never guessed)"""
    try:
        out = subprocess.run(['iostat', '-c', '2', '-w', '1'], capture_output=True, text=True, timeout=10).stdout.splitlines()
        head = [l for l in out if ' id' in l or l.strip().endswith('15m')]
        cols = head[-1].split(); vals = out[-1].split()
        return float(vals[len(vals) - len(cols) + cols.index('id')])
    except Exception:
        return None


def machine_sample(now):
    return dict(t=int(now), load1=float(os.getloadavg()[0]), idle_pct=cpu_idle())


def read_machine(path, n):
    if not os.path.exists(path):
        return []
    rows = []
    for l in open(path):
        f = l.rstrip('\n').split('\t')
        if len(f) == 3 and f[0].isdigit():
            rows.append(dict(t=int(f[0]), load1=float(f[1]), idle_pct=None if f[2] == '' else float(f[2])))
    return rows[-n:]
