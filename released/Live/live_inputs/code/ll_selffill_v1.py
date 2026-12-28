"""ll_selffill_v1.py (live_inputs V0_14_1, LIVE4 27 Nov 2026; the owner: no gaps live, a restart fills its own missed minutes, today).
last_published(out, D): the newest as_of (us) of this runner's own export rows of day D (export_HH.tsv, newest hour first, read from the end):
the runner starts its loop at the minute after it, so every minute missed while down is ticked by the runner's own tick lines (rows known
late: known_at = the fill time), within the day (a stop across midnight fills from 00:00 of the new day only when that day has rows)."""
import glob, os


def last_published(out, D):
    for p in sorted(glob.glob(os.path.join(out, 'day=%s' % D, 'export_[0-9][0-9].tsv')), reverse=True):
        sz = os.path.getsize(p)
        with open(p, 'rb') as f:
            back = 1 << 20
            while True:
                f.seek(max(0, sz - back)); b = f.read()
                best = None
                for ln in b.split(b'\n')[1 if sz > back else 0:]:
                    x = ln.split(b'\t')
                    if len(x) > 3 and x[2].isdigit():
                        a = int(x[2]); best = a if best is None or a > best else best
                if best is not None or back >= sz: break
                back *= 4
        if best is not None: return best
    return None
