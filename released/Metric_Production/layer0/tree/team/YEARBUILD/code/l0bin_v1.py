"""OWNER: EDGE1. l0bin_v1.py: one SEALED layer 0 day, from gzip text to binary (Parquet, zstd 1), properly and fast (the owner 06:42 to
06:49 Berlin 17 Oct; tests test_l0bin_v1.py LB1 to LB7, written first; speed and format chosen by jobs 13770, 13771).
SAME ROWS: every line of every <G>.tsv.gz, in its order (name, coin, as_of_us), every timing (5 s, fire second, minute end). Nothing
selected, nothing recomputed. Columns: name, coin (dictionary), as_of_us (int64), value_kind (int8: 0 EMPTY, 1 FLOAT, 2 WHOLE,
3 WORD, 4 OTHER), value_f64 (float64: every number, NaN otherwise), value_txt (the text of a WORD or of a number written another way,
so nothing is lost), known_at_us (int64, null when empty), stale (int8), empty_reason, flags (dictionary).
PROOF, every group: the text is re-made from the binary alone (layer 0's writer rules) and must equal the file's text byte for byte;
the file's text must equal its producer manifest's text_sha16 when the manifest names one. One refusal refuses the whole day: nothing
of it is written. Written in <out>/_tmp_<D>_<pid>/ and renamed to <out>/day=<D>/ in one step; a day already there is never touched.
USE: python3 -B l0bin_v1.py <layer 0 day dir> <out root> [workers 3]
EXIT 0 converted; 3 not sealed, already converted, or no group; 4 a header, a sha or a proof refused (named)"""
import concurrent.futures as CF
import gzip
import hashlib
import os
import sys
import time

HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']
KIND = {'EMPTY': 0, 'FLOAT': 1, 'WHOLE': 2, 'WORD': 3, 'OTHER': 4}
MANIFEST_COLS = ['group', 'rows', 'text_bytes', 'text_sha16', 'producer_text_sha16', 'remade_equal', 'parquet_bytes', 'parquet_sha16',
                 'kinds', 'banner', 'seconds']


class Refused(Exception):
    pass


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def file_sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()[:16]


def unzip(p):
    try:
        from zlib_ng import gzip_ng
        with gzip_ng.open(p, 'rb') as f:
            return f.read()
    except ImportError:
        with gzip.open(p, 'rb') as f:
            return f.read()


def type_values(s):
    """LB1: s a polars String series -> (kind int8, value float64, text polars String with nulls)"""
    import numpy as np
    import polars as pl
    f = s.cast(pl.Float64, strict=False)
    empty = s == ''
    num = f.is_not_null() & ~empty
    whole = num & (f.cast(pl.Int64, strict=False).cast(pl.String) == s).fill_null(False)
    flt = num & ~whole & (f.cast(pl.String) == s).fill_null(False)
    other = num & ~whole & ~flt
    word = ~num & ~empty
    k = np.zeros(len(s), np.int8)
    for m, code in ((flt, 'FLOAT'), (whole, 'WHOLE'), (word, 'WORD'), (other, 'OTHER')):
        k[m.to_numpy()] = KIND[code]
    keep = (word | other)
    txt = pl.select(pl.when(keep).then(s).otherwise(pl.lit(None, pl.String))).to_series()
    return k, f.fill_null(float('nan')).to_numpy(), txt


def to_binary(raw):
    """raw text bytes of one group-day -> (typed Arrow table, banner); LB3: the header must be layer 0's"""
    import polars as pl
    import pyarrow as pa
    import pyarrow.compute as pcm
    import pyarrow.csv as pc
    i = raw.index(b'\n')
    banner = raw[:i].decode()
    j = raw.index(b'\n', i + 1) if raw.count(b'\n') > 1 else len(raw)
    head = raw[i + 1:j].decode().split('\t')
    if head != HEADER:
        raise Refused('header %s, not %s' % (head, HEADER))
    types = dict((k, pa.string()) for k in HEADER)
    types.update(as_of_us=pa.int64(), known_at_us=pa.int64(), stale=pa.int8())
    tab = pc.read_csv(pa.BufferReader(raw), pc.ReadOptions(skip_rows=1, use_threads=True, block_size=1 << 26),
                      pc.ParseOptions(delimiter='\t', quote_char=False, double_quote=False, newlines_in_values=False),
                      pc.ConvertOptions(column_types=types, null_values=[''], strings_can_be_null=False, include_columns=HEADER))
    k, f, txt = type_values(pl.from_arrow(tab.column('value').combine_chunks()))
    b = pa.table({'name': pcm.dictionary_encode(tab.column('name')), 'coin': pcm.dictionary_encode(tab.column('coin')),
                  'as_of_us': tab.column('as_of_us'), 'value_kind': pa.array(k), 'value_f64': pa.array(f),
                  'value_txt': txt.to_arrow().cast(pa.string()), 'known_at_us': tab.column('known_at_us'), 'stale': tab.column('stale'),
                  'empty_reason': pcm.dictionary_encode(tab.column('empty_reason')), 'flags': pcm.dictionary_encode(tab.column('flags'))})
    return b, banner


def remake(banner, b):
    """LB2, LB4: the text from the binary alone, by layer 0's writer rules"""
    import polars as pl
    df = pl.from_arrow(b)
    if df.height == 0:
        return (banner + '\n' + '\t'.join(HEADER) + '\n').encode()
    s = lambda c: pl.col(c).cast(pl.String)
    v = (pl.when(pl.col('value_kind') == KIND['EMPTY']).then(pl.lit(''))
         .when(pl.col('value_kind') == KIND['FLOAT']).then(pl.col('value_f64').cast(pl.String))
         .when(pl.col('value_kind') == KIND['WHOLE']).then(pl.col('value_f64').cast(pl.Int64).cast(pl.String))
         .otherwise(pl.col('value_txt')))
    line = pl.concat_str([s('name'), s('coin'), s('as_of_us').fill_null(''), v, s('known_at_us').fill_null(''), s('stale'),
                          s('empty_reason'), s('flags')], separator='\t')
    body = df.select(line.str.join('\n')).item()
    return (banner + '\n' + '\t'.join(HEADER) + '\n' + body + '\n').encode()


def producer_sha(day, g):
    p = os.path.join(day, 'parts', '%s.manifest.tsv' % g)
    if not os.path.exists(p):
        return ''
    rows = [ln.rstrip('\n').split('\t') for ln in open(p) if ln.strip() and not ln.startswith('#')]
    return dict(zip(rows[0], rows[-1])).get('text_sha16', '') if len(rows) > 1 else ''


def convert_group(args):
    """one group: unzip, type, prove, write into tmp; returns its manifest row or raises Refused"""
    day, g, tmp = args
    import pyarrow.parquet as pq
    t0 = time.perf_counter()
    raw = unzip(os.path.join(day, g + '.tsv.gz'))
    tsha = sha16(raw)
    psha = producer_sha(day, g)
    if psha and psha != tsha:
        raise Refused('%s: the text read is %s, its producer manifest says %s' % (g, tsha, psha))
    b, banner = to_binary(raw)
    if remake(banner, b) != raw:
        raise Refused('%s: the text re-made from the binary differs from the file' % g)
    p = os.path.join(tmp, g + '.parquet')
    pq.write_table(b, p, compression='zstd', compression_level=1, row_group_size=1 << 20)
    import numpy as np
    k = b.column('value_kind').to_numpy()
    kinds = ','.join('%s=%d' % (n, int((k == c).sum())) for n, c in KIND.items())
    return [g, b.num_rows, len(raw), tsha, psha or 'NONE', 'yes', os.path.getsize(p), file_sha16(p), kinds, banner.replace('\t', ' '),
            round(time.perf_counter() - t0, 2)]


def convert_day(day, out, workers=3, say=print):
    D = os.path.basename(os.path.normpath(day))
    final = os.path.join(out, 'day=%s' % D)
    if not os.path.exists(os.path.join(day, 'SEAL_%s.tsv' % D)):
        say('REFUSED %s: not sealed (no SEAL_%s.tsv)' % (D, D))
        return 3
    if os.path.exists(final):
        say('ALREADY %s: %s is there, never written over' % (D, final))
        return 3
    groups = sorted((f[:-7] for f in os.listdir(day) if f.endswith('.tsv.gz')),
                    key=lambda g: -os.path.getsize(os.path.join(day, g + '.tsv.gz')))
    if not groups:
        say('REFUSED %s: no group file' % D)
        return 3
    tmp = os.path.join(out, '_tmp_%s_%d' % (D, os.getpid()))
    os.makedirs(tmp)
    t0 = time.perf_counter()
    rows, bad = [], []
    jobs = [(day, g, tmp) for g in groups]
    if workers <= 1:
        results = []
        for j in jobs:
            try:
                results.append(convert_group(j))
            except Refused as e:
                bad.append(str(e))
    else:
        results = []
        with CF.ProcessPoolExecutor(workers) as ex:
            futs = {ex.submit(convert_group, j): j[1] for j in jobs}
            for fu in CF.as_completed(futs):
                try:
                    results.append(fu.result())
                except Refused as e:
                    bad.append(str(e))
    if bad:
        for x in bad:
            say('REFUSED %s | %s' % (D, x))
        aside = tmp + '_REFUSED'
        os.rename(tmp, aside)
        say('NOT WRITTEN %s: %d group(s) refused; the partial work moved aside to %s' % (D, len(bad), aside))
        return 4
    rows = sorted(results)
    with open(os.path.join(tmp, 'MANIFEST_L0BIN.tsv'), 'w') as fh:
        fh.write('# MANIFEST_L0BIN (l0bin_v1.py %s): layer 0 day %s from %s, every group re-made byte for byte\n' % (
            file_sha16(os.path.abspath(__file__)), D, day))
        fh.write('\t'.join(MANIFEST_COLS) + '\n')
        for r in rows:
            fh.write('\t'.join(str(x) for x in r) + '\n')
    os.makedirs(out, exist_ok=True)
    os.rename(tmp, final)
    say('DAY %s converted: %d groups, %d rows, text %.0f MB, parquet %.0f MB, every group re-made byte for byte, %.1f s' % (
        D, len(rows), sum(r[1] for r in rows), sum(r[2] for r in rows) / 1e6, sum(r[6] for r in rows) / 1e6, time.perf_counter() - t0))
    return 0


def main(a):
    return convert_day(a[0], a[1], int(a[2]) if len(a) > 2 else 3)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
