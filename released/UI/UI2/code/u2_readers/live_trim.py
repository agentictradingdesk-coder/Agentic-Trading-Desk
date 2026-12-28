"""u2_readers/live_trim.py -- the nightly trim of the UI's own day copies (UI2 V2.47, UI seat, 27 Nov 2026; the owner via the coordinator 27 Nov
).

Two trims, each run once a day by the history keeper (code/u2_livehist.py), only the live server's keeper (see live_keeper_only):
1. trim_hist_old(hist, today, keep_days): <hist>/_old/day=<D> is deleted when D is keep_days or more days before today. The Live chart never
   reads _old (it reads <hist>/day=<picked day> only), so nothing it shows is lost. A day folder holding anything other than store folders
   with <COIN>.bin, codes.tsv, words.tsv, state.json is NOT deleted (logged SKIP_UNKNOWN): no review, draft or note is ever removed here.
2. trim_cache(cache, sealed, today, keep_days): a cache day <cache>/<D> keep_days or more days before today, whose sealed copy
   <sealed>/day=<D> exists, goes as follows, kind by kind (KINDS): a kind folder is deleted only when its sealed store holds files
   (px -> PRICE with its index.json, a1 -> A1, a1band -> BAND_LIVE, flow -> FLOW_LIVE, ind -> IND_LIVE); everything else (ml.bin, the
   market step rows that have no sealed copy, a kind whose sealed store is missing, any unknown file) MOVES to <cache>/_kept/<D>/ (rename,
   never over an existing file), so nothing without a sealed copy is lost. The day folder then holds nothing and is removed, so the Live
   page's day picker (u2_livechart.days_held: 8-digit folders) lists only the days still in the cache; the Day tab reads the sealed day.
   A day with no sealed copy is not touched (logged NO_SEALED).
Today and yesterday are never touched whatever keep_days says (keep_days below 2 is raised to 2). Nothing here follows a link."""
import datetime
import os
import shutil

MIN_KEEP = 2
KINDS = {'px': ('PRICE', 'index.json'), 'a1': ('A1', None), 'a1band': ('BAND_LIVE', None), 'flow': ('FLOW_LIVE', None), 'ind': ('IND_LIVE', None)}
HIST_FILES = ('codes.tsv', 'words.tsv', 'state.json')


def _age(today, d):
    t = datetime.date(int(today[:4]), int(today[4:6]), int(today[6:8]))
    return (t - datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))).days


def _size(p):
    if os.path.islink(p):
        return 0
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs if not os.path.islink(os.path.join(r, f)))


def _is_day(n, prefix):
    s = n[len(prefix):]
    return n.startswith(prefix) and len(s) == 8 and s.isdigit()


def _hist_day_ok(p):
    """only store folders of keeper files inside: True; anything else (a note, a link, a nested folder): False"""
    for st in os.listdir(p):
        sp = os.path.join(p, st)
        if os.path.islink(sp) or not os.path.isdir(sp):
            return False
        for f in os.listdir(sp):
            fp = os.path.join(sp, f)
            if os.path.islink(fp) or not os.path.isfile(fp) or not (f.endswith('.bin') or f in HIST_FILES):
                return False
    return True


def trim_hist_old(hist, today, keep_days):
    """-> [(day, bytes, 'DELETED' | 'SKIP_UNKNOWN')] for each _old day keep_days or more before today"""
    keep_days = max(MIN_KEEP, int(keep_days)); old = os.path.join(hist, '_old'); out = []
    if not os.path.isdir(old) or os.path.islink(old):
        return out
    for n in sorted(os.listdir(old)):
        p = os.path.join(old, n)
        if not _is_day(n, 'day=') or os.path.islink(p) or not os.path.isdir(p) or _age(today, n[4:]) < keep_days:
            continue
        if not _hist_day_ok(p):
            out.append((n[4:], 0, 'SKIP_UNKNOWN')); continue
        size = _size(p)
        shutil.rmtree(p)
        out.append((n[4:], size, 'DELETED'))
    return out


def sealed_has(sealed_day, kind):
    store, need = KINDS[kind]
    sp = os.path.join(sealed_day, store)
    if os.path.islink(sp) or not os.path.isdir(sp):
        return False
    if need:
        return os.path.isfile(os.path.join(sp, need))
    return any(True for _, _, fs in os.walk(sp) for _f in fs)


def trim_cache(cache, sealed, today, keep_days):
    """-> [(day, bytes deleted, [names moved to _kept], 'TRIMMED' | 'NO_SEALED' | 'KEPT_CLASH')] for each cache day keep_days or more before today"""
    keep_days = max(MIN_KEEP, int(keep_days)); out = []
    if not cache or not sealed or not os.path.isdir(cache) or not os.path.isdir(sealed):
        return out
    for n in sorted(os.listdir(cache)):
        p = os.path.join(cache, n)
        if not (len(n) == 8 and n.isdigit()) or os.path.islink(p) or not os.path.isdir(p) or _age(today, n) < keep_days:
            continue
        sd = os.path.join(sealed, 'day=' + n)
        if not os.path.isdir(sd):
            out.append((n, 0, [], 'NO_SEALED')); continue
        kept_dir = os.path.join(cache, '_kept', n); deleted = 0; moved = []; clash = False
        for e in sorted(os.listdir(p)):
            ep = os.path.join(p, e)
            if e in KINDS and not os.path.islink(ep) and os.path.isdir(ep) and sealed_has(sd, e):
                deleted += _size(ep); shutil.rmtree(ep)
                continue
            dst = os.path.join(kept_dir, e)
            if os.path.lexists(dst):
                clash = True; continue
            os.makedirs(kept_dir, exist_ok=True)
            os.rename(ep, dst); moved.append(e)
        if clash:
            out.append((n, deleted, moved, 'KEPT_CLASH')); continue
        os.rmdir(p)
        out.append((n, deleted, moved, 'TRIMMED'))
    return out


def live_keeper_only(environ=None):
    """the trims run only in the keeper of the server that uses its settings file's own Live cache (the live 8762): a smoke or gate server
    points U2_LIVE_CACHE at its own folder or a clone, and its keeper must never delete. -> (keep_days or None, why)"""
    import json
    env = os.environ if environ is None else environ
    kd = env.get('U2_TRIM_KEEP_DAYS', '')
    if not kd:
        return None, 'U2_TRIM_KEEP_DAYS not set: no trim'
    try:
        kd = int(kd)
    except ValueError:
        return None, 'U2_TRIM_KEEP_DAYS not a whole number: no trim'
    sf = env.get('U2_SETTINGS_FILE') or env.get('U2_SETTINGS') or ''
    try:
        own = (json.load(open(sf)).get('paths') or {}).get('U2_LIVE_CACHE', '')
    except (OSError, ValueError):
        return None, 'settings file unreadable: no trim'
    cache = env.get('U2_LIVE_CACHE', '')
    if not own or not cache or os.path.realpath(own) != os.path.realpath(cache):
        return None, 'not the live cache (%s): no trim' % cache
    return max(MIN_KEEP, kd), 'live keeper'
