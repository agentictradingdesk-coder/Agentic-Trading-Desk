"""feed_v16_nodelane (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 d033fe8e s5.6, B03; O5 answered ae08c4df; F2 yes; 26 Oct 2026).

The CHECK half of the HL node-file lane. The download half is LIVE4's existing daily tool (team/LIVE4/tools/hl_node_sync:
hl_node_sync_v1.py e7857780 + hl_download_v4.sh, aws s3 sync, requester pays, gate-aware), reused unchanged; it has never been installed.
For day D this reads each hour file <dest>/<kind>/<D>/<H>.lz4 of both kinds (decoded with lz4 -dc, streamed, never whole in memory),
takes block_number of every line, and runs feed_v16_nodecheck.node_hour_check per hour with the real edges: hour 0 against hour 23 of D-1,
hour 23 against hour 0 of D+1 (so hour 23 of D can be GOOD only once D+1 hour 0 exists). An hour whose previous spine hour is
absent stays NOT_TERMINAL (its first block is unproven) and becomes UNFILLABLE at the deadline, never GOOD. Writes DAY_CHECK_<D>.json (per hour: status,
reason, rows and first/last height per kind, sha16 per file) with an atomic rename into out_dir, never next to the source files.
A line without block_number is node_corrupt for that hour. No threshold on 'last block near the hour end' is used, ever."""
import calendar, hashlib, json, os, re, subprocess, time
import feed_v16_nodecheck as N

SPINE, OTHER = 'node_fills_by_block', 'misc_events_by_block'
LZ4 = os.environ.get('LZ4_BIN', '/opt/homebrew/bin/lz4')
_BN = re.compile(rb'"block_number"\s*:\s*(\d+)')


def heights_from_lines(lines):
    """-> (heights in file order, corrupt line count). Empty lines are skipped."""
    out = []; bad = 0
    for l in lines:
        if not l.strip(): continue
        m = _BN.search(l)
        if m is None: bad += 1; continue
        out.append(int(m.group(1)))
    return out, bad


def sha16_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''): h.update(b)
    return h.hexdigest()[:16]


def read_hour(dest, kind, day, h, decoder=None):
    """-> None when the file is missing, else {'heights', 'bad', 'sha16'}. decoder(path) -> iterable of lines (tests inject one)."""
    p = os.path.join(dest, kind, day, '%d.lz4' % h)
    if not os.path.isfile(p): return None
    if decoder is None:
        pr = subprocess.Popen([LZ4, '-dc', p], stdout=subprocess.PIPE)
        try: hs, bad = heights_from_lines(pr.stdout)
        finally: pr.stdout.close(); rc = pr.wait()
        if rc != 0: bad += 1
    else:
        hs, bad = heights_from_lines(decoder(p))
    return {'heights': hs, 'bad': bad, 'sha16': sha16_file(p)}


def _day(d, k):
    """YYYYMMDD shifted by k days, in UTC only (calendar.timegm: the Mac's local zone and its DST never enter; 26 Oct bug, SCOUT run)."""
    return time.strftime('%Y%m%d', time.gmtime(calendar.timegm(time.strptime(d, '%Y%m%d')) + k * 86400))


def check_day(dest, day, out_dir, decoder=None):
    """-> {hour: (status, reason)}; writes DAY_CHECK_<day>.json. day = YYYYMMDD."""
    cache = {}
    def get(kind, d, h):
        k = (kind, d, h)
        if k not in cache: cache[k] = read_hour(dest, kind, d, h, decoder)
        return cache[k]
    res = {}; detail = {}
    for h in range(24):
        sp = get(SPINE, day, h); ot = get(OTHER, day, h)
        pd, ph = (day, h - 1) if h > 0 else (_day(day, -1), 23)
        prev = get(SPINE, pd, ph)
        prev_last = None if prev is None or not prev['heights'] else prev['heights'][-1]
        nd, nh = (day, h + 1) if h < 23 else (_day(day, 1), 0)
        nxt = get(SPINE, nd, nh)
        if sp is None and nxt is None:
            st = ('NOT_TERMINAL', 'hour file not there yet')
        elif (sp and sp['bad']) or (ot and ot['bad']):
            st = ('NOT_GOOD', 'node_corrupt')
        elif sp is None:
            st = ('NOT_GOOD', 'node_missing')
        elif prev is None or prev_last is None:
            st = ('NOT_TERMINAL', 'previous hour not there: the first block of H is unproven')
        else:
            st = N.node_hour_check(sp['heights'], None if ot is None else ot['heights'], prev_last,
                                   None if nxt is None or not nxt['heights'] else nxt['heights'][0], nxt is not None)
        res[h] = st
        detail[str(h)] = {'status': st[0], 'reason': st[1],
                          'spine': None if sp is None else {'rows': len(sp['heights']), 'first': sp['heights'][0] if sp['heights'] else None,
                                                            'last': sp['heights'][-1] if sp['heights'] else None, 'sha16': sp['sha16']},
                          'other': None if ot is None else {'rows': len(ot['heights']), 'first': ot['heights'][0] if ot['heights'] else None,
                                                            'last': ot['heights'][-1] if ot['heights'] else None, 'sha16': ot['sha16']}}
        for k in list(cache):                                    # keep memory to about three hours of heights
            if k[1] == day and k[2] < h - 1: del cache[k]
    doc = {'day': day, 'spine': SPINE, 'other': OTHER, 'checked_at_ns': time.time_ns(),
           'good_hours': sum(1 for v in res.values() if v[0] == 'GOOD'), 'hours': detail}
    p = os.path.join(out_dir, 'DAY_CHECK_%s.json' % day); tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(doc, f, sort_keys=True, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    return res
