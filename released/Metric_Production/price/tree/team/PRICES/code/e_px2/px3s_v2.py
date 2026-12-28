"""PX3S v2 (E-PX2, BED, 16 Oct 2026; LAB_ARCH_V6 ed. 5 13.7 E-PX2, D2, D11; the owner 11:08 Berlin: 'start developing now').
= the frozen reader's 3 s bins (frozen_c21_28f40b9e1d8e8198 cusum/reader.py bins_3s, copied line for line below) + two columns:
hi, lo = the highest and lowest trade price inside the bin. Nothing else changes: the first six columns are the frozen reader's, bit for bit
(tests: test_px3s_v2.py, written first). Why hi and lo: D11 (MEASURED): 3 s closes say 'offer first' wrongly in 1.43% of pairs; 3 s bins with
hi and lo, a bin crossing both counted heat first: 0 wrong of 61,505.
File: header t_end, t_last_ms, px, n, buy_usd, sell_usd, hi, lo; floats written with repr() like the frozen writer; never over a file."""
import gzip


def bins_3s_v2(trades, t_from_s=None, t_to_s=None):
    """trades (t_ms, price, qty, is_buyer_maker), time ordered -> rows (t_end, t_last_ms, px, n, buy_usd, sell_usd, hi, lo), sorted by t_end;
    only rows with t_from_s < t_end <= t_to_s when given. A trade earlier than the open bin raises (never silently re-ordered)."""
    rows = []; k_cur = None; px = None; n = 0; bu = 0.0; se = 0.0; tl = None; hi = None; lo = None

    def flush():
        te = 3 * (k_cur + 1)
        if (t_from_s is None or te > t_from_s) and (t_to_s is None or te <= t_to_s):
            rows.append((te, tl, px, n, bu, se, hi, lo))
    for t_ms, p, q, ibm in trades:
        k = t_ms // 3000
        if k_cur is not None and k < k_cur:
            raise ValueError(f'trade at {t_ms} ms is before the open bin {k_cur}')
        if k != k_cur:
            if k_cur is not None:
                flush()
            k_cur, px, n, bu, se = k, p, 0, 0.0, 0.0
            hi = lo = p
        px = p; n += 1; tl = t_ms
        if p > hi: hi = p
        if p < lo: lo = p
        if ibm: se += p * q
        else: bu += p * q
    if k_cur is not None:
        flush()
    return rows


def write_px3s_v2(rows, path):
    """PX3S v2 file, never over a file (mode 'x'); the first six columns written exactly as the frozen write_px3s."""
    with open(path, 'x') as f:
        f.write('t_end\tt_last_ms\tpx\tn\tbuy_usd\tsell_usd\thi\tlo\n')
        for te, tl, px, n, bu, se, hi, lo in rows:
            f.write(f'{te}\t{tl}\t{px!r}\t{n}\t{bu!r}\t{se!r}\t{hi!r}\t{lo!r}\n')


def _lines(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        return f.read().split('\n')


def compare_v1(path_v2, path_v1):
    """-> (rows compared, rows that differ): each v2 line less its last two fields must equal the v1 line byte for byte; a different
    row count counts every missing or extra row as different. The header must be v1's + hi, lo."""
    a = _lines(path_v2); b = _lines(path_v1)
    if a[0] != b[0] + '\thi\tlo':
        raise ValueError(f'header: {a[0]!r} vs v1 {b[0]!r}')
    a = [x for x in a[1:] if x]; b = [x for x in b[1:] if x]
    bad = sum(1 for x, y in zip(a, b) if x.rsplit('\t', 2)[0] != y) + abs(len(a) - len(b))
    return min(len(a), len(b)), bad


def check_hi_lo(rows):
    """-> the rows where hi >= close >= lo fails (must be empty)"""
    return [r for r in rows if not (r[6] >= r[2] >= r[7])]
