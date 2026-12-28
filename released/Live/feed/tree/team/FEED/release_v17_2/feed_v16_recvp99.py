"""feed_v16_recvp99 (team/FEED, FEED V1_7 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_7 s5.4, B07, B09, R2-01): exact mergeable
receive-delay histograms and the hourly RECV_P99 file.
THE STATISTIC [V1.7 B07]: recv_delay_wall = recv_wall_ns - event time (wall clock on both sides; a clock step moves it: +2 s turns 500
into 2,500 ms, -2 s turns 500 into -1,500 ms). Each recorder EPOCH (one process run) keeps one RecvHist per stream per RECEIPT hour;
bins: NEG (d < 0), one bin per whole ms [k, k+1) for k = 0..59999, OVF (d >= 60000 ms). Parts add bin by bin.
p99_ms = upper edge of the bin holding rank ceil(0.99 n). It is a CENSORED percentile: exact to 1 ms only when that bin is in range;
when it is NEG the answer is 0 with censored=LOW, when OVF it is 60000 with censored=HIGH (the true value may be anywhere below or
above). neg_rows and ovf_rows are published with it.
COVERAGE [V1.7 B07]: every epoch alive in receipt hour H writes RECV_EPOCH_<H>.<process>.<epoch>.start when it starts or the hour
begins, and RECV_HIST_<H>.<process>.<epoch>.bin when the hour ends or it stops cleanly (a part with zero rows is still written). The
population is complete only when every started epoch has its part. If one is missing (a crash), every stream of H is published with
complete=N and an EMPTY p99_ms, so the build uses w_cap; a missing part is never read as a zero-count part.
IDENTITY [V1.7 B09, kit row 4]: identity_fn() (code sha16, settings sha16) is frozen when the publication starts and checked again
just before the .ok; if it changed, nothing is published (IdentityChanged).
The .ok holds committed_at_ns, the availability time; the TSV's written_at never counts. Stdlib only."""
import array, hashlib, os, struct

NBINS = 60002                      # 0 = NEG, 1 + k = [k, k+1) ms, 60001 = OVF
MS = 10**6
MAGIC = b'RHIST1\n'


class RecvHist(object):
    __slots__ = ('c',)

    def __init__(self, counts=None):
        self.c = array.array('Q', counts if counts is not None else bytes(8 * NBINS))
        if len(self.c) != NBINS:
            raise ValueError('bad histogram size')

    def add(self, recv_wall_ns, event_ns):
        d = recv_wall_ns - event_ns
        if d < 0:
            i = 0
        else:
            k = d // MS
            i = 1 + k if k < 60000 else NBINS - 1
        self.c[i] += 1

    def merge(self, other):
        a, b = self.c, other.c
        for i in range(NBINS):
            if b[i]:
                a[i] += b[i]
        return self

    @property
    def rows(self):
        return sum(self.c)

    def p99_ms(self):
        n = self.rows
        if n == 0:
            return None
        rank = -(-99 * n // 100)               # ceil(0.99 n), integer arithmetic
        cum = 0
        for i in range(NBINS):
            cum += self.c[i]
            if cum >= rank:
                if i == 0:
                    return 0
                if i == NBINS - 1:
                    return 60000
                return i                          # bin 1 + k has upper edge k + 1 = i
        raise AssertionError('unreachable')

    def censored(self):
        """'' when the p99 rank bin is in range, 'LOW' when it is the NEG bin, 'HIGH' when it is the OVF bin; None when empty."""
        n = self.rows
        if n == 0:
            return None
        rank = -(-99 * n // 100)
        if self.c[0] >= rank:
            return 'LOW'
        if n - self.c[NBINS - 1] < rank:
            return 'HIGH'
        return ''

    def to_bytes(self):
        body = self.c.tobytes() if struct.pack('=H', 1) == struct.pack('<H', 1) else _swap(self.c).tobytes()
        return MAGIC + body

    @classmethod
    def from_bytes(cls, b):
        if not b.startswith(MAGIC) or len(b) != len(MAGIC) + 8 * NBINS:
            raise ValueError('not a RecvHist part')
        a = array.array('Q'); a.frombytes(b[len(MAGIC):])
        if struct.pack('=H', 1) != struct.pack('<H', 1):
            a.byteswap()
        return cls(a)


def _swap(a):
    b = array.array('Q', a); b.byteswap(); return b


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def _atomic_write(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    os.rename(tmp, path)


class IdentityChanged(Exception):
    pass


def write_epoch_start(dirpath, hour, process, epoch):
    p = os.path.join(dirpath, 'RECV_EPOCH_%s.%s.%s.start' % (hour, process, epoch))
    if not os.path.exists(p):
        _atomic_write(p, b'')
    return p


def write_part(dirpath, hour, process, hists, epoch=None):
    """RECV_HIST_<H>.<process>[.<epoch>].bin: per stream one RecvHist (zero streams allowed: a complete empty contribution).
    Returns (path, sha16)."""
    streams = sorted(hists)
    head = ''.join('%s\n' % s for s in streams).encode()
    data = struct.pack('<I', len(head)) + head + b''.join(hists[s].to_bytes() for s in streams)
    p = os.path.join(dirpath, 'RECV_HIST_%s.%s%s.bin' % (hour, process, '' if epoch is None else '.' + str(epoch)))
    _atomic_write(p, data)
    return p, sha16(data)


def contributions(dirpath, hour):
    """-> (expected [(process, epoch)], parts {(process, epoch): path}) of receipt hour H, from the start files and the parts."""
    exp = []; parts = {}
    for n in sorted(os.listdir(dirpath)):
        if n.startswith('RECV_EPOCH_%s.' % hour) and n.endswith('.start'):
            proc, ep = n[len('RECV_EPOCH_%s.' % hour):-len('.start')].rsplit('.', 1); exp.append((proc, ep))
        elif n.startswith('RECV_HIST_%s.' % hour) and n.endswith('.bin'):
            rest = n[len('RECV_HIST_%s.' % hour):-len('.bin')]
            if '.' in rest:
                proc, ep = rest.rsplit('.', 1); parts[(proc, ep)] = os.path.join(dirpath, n)
    return exp, parts


def read_part(path):
    with open(path, 'rb') as f:
        data = f.read()
    (n,) = struct.unpack('<I', data[:4])
    streams = data[4:4 + n].decode().split('\n')[:-1]
    size = len(MAGIC) + 8 * NBINS
    body = data[4 + n:]
    if len(body) != size * len(streams):
        raise ValueError('torn part ' + path)
    return {s: RecvHist.from_bytes(body[i * size:(i + 1) * size]) for i, s in enumerate(streams)}, sha16(data)


def write_recv_p99(dirpath, hour, part_paths, all_streams, code_sha16, clock_ns, expected=None, identity_fn=None):
    """merge parts, write RECV_P99_<H>.tsv (stream, p99_ms, rows, neg_rows, ovf_rows, censored, complete, written_at), read it back,
    then the .ok with committed_at_ns taken just before the atomic rename. expected: [(process, epoch)] that must all have a part in
    part_paths ({(process, epoch): path}); None = the given list is the whole population (V1.6 callers). A missing contribution makes
    every row complete=N with an empty p99_ms. A stream with no rows gets rows 0 and an empty p99_ms. clock_ns() -> wall ns."""
    ident = identity_fn() if identity_fn is not None else None
    if isinstance(part_paths, dict):
        missing = sorted('%s.%s' % k for k in (expected or []) if k not in part_paths)
        paths = [part_paths[k] for k in sorted(part_paths)]
    else:
        missing = []; paths = list(part_paths)
    complete = not missing
    merged = {s: RecvHist() for s in all_streams}
    part_shas = []
    for p in sorted(paths):
        hs, sh = read_part(p)
        part_shas.append('%s:%s' % (os.path.basename(p), sh))
        for s, h in hs.items():
            merged.setdefault(s, RecvHist()).merge(h)
    written_at = clock_ns()
    lines = ['stream\tp99_ms\trows\tneg_rows\tovf_rows\tcensored\tcomplete\twritten_at']
    for s in sorted(merged):
        h = merged[s]; p99 = h.p99_ms() if complete else None
        lines.append('%s\t%s\t%d\t%d\t%d\t%s\t%s\t%d' % (s, '' if p99 is None else p99, h.rows, h.c[0], h.c[NBINS - 1],
                                                     (h.censored() or '') if complete else '', 'Y' if complete else 'N', written_at))
    tsv = ('\n'.join(lines) + '\n').encode()
    tp = os.path.join(dirpath, 'RECV_P99_%s.tsv' % hour)
    _atomic_write(tp, tsv)
    with open(tp, 'rb') as f:
        if f.read() != tsv:
            raise IOError('RECV_P99 read-back differs')
    now_ident = identity_fn() if identity_fn is not None else None
    if now_ident != ident:
        os.remove(tp)
        raise IdentityChanged('identity changed between admission and commit: %r -> %r' % (ident, now_ident))
    committed = clock_ns()
    ok = ('sha16\t%s\nparts\t%s\nexpected\t%s\nmissing\t%s\ncode_sha16\t%s\nidentity\t%s\ncommitted_at_ns\t%d\n' % (
        sha16(tsv), ','.join(part_shas), ','.join('%s.%s' % k for k in (expected or [])), ','.join(missing), code_sha16,
        '' if ident is None else ident, committed)).encode()
    _atomic_write(os.path.join(dirpath, 'RECV_P99_%s.ok' % hour), ok)
    return tp, committed


def read_recv_p99(dirpath, hour):
    """-> (committed_at_ns, {stream: (p99_ms or None, rows)}) or None when missing or invalid (the build then uses w_cap)."""
    tp = os.path.join(dirpath, 'RECV_P99_%s.tsv' % hour); okp = tp[:-4] + '.ok'
    if not (os.path.isfile(tp) and os.path.isfile(okp)):
        return None
    kv = dict(l.split('\t', 1) for l in open(okp).read().split('\n') if l)
    with open(tp, 'rb') as f:
        raw = f.read()
    if kv.get('sha16') != sha16(raw):
        return None
    out = {}
    for l in raw.decode().split('\n')[1:]:
        if l:
            f = l.split('\t')
            out[f[0]] = (int(f[1]) if f[1] else None, int(f[2]))   # p99 None (empty) when incomplete or no rows: the build uses w_cap
    return int(kv['committed_at_ns']), out


def recv_p99_complete(dirpath, hour):
    """True when RECV_P99_<H>.ok exists and lists no missing contribution."""
    okp = os.path.join(dirpath, 'RECV_P99_%s.ok' % hour)
    if not os.path.isfile(okp):
        return False
    kv = dict(l.split('\t', 1) for l in open(okp).read().split('\n') if l)
    return kv.get('missing', '') == ''


def usable_for_step(committed_at_ns, step_end_ns):
    """the per-step rule of the build's wait_for (shared contracts V1_5 item 1): the file counts for a step only if committed by its end."""
    return committed_at_ns is not None and committed_at_ns <= step_end_ns
