#!/usr/bin/env python3
"""yrows_v1.py (LAYERS, 20 Oct 2026, PAPER F258; kanban 6.3, LAB1 07:40:04Z (a): ONE adapter 'year rows -> lab3.write' for the text
days 10 Mar to 19 Jul AND the year build from 20 Jul, the same code). A layer 0 day D, as group texts (a SEALED text day folder: the year's
l0b/<D>; or the year build's group texts handed in memory: MemDay), and its day before D-1, go to THE ONE WRITER
lab3.write.write_part(root, D, 'BASE', codes, coins, catalog=...) as the CLOCK codes of part BASE.
EDITION 8b: a day with no row for the next day's first hour writes an EMPTY TAIL part (0 codes), never a refusal (Y30c).
EDITION 8 (kanban Y2; ARCH 14 rev 22, 22a, signed 14:42 Berlin): write_day(..., part='BASE.<G>') writes one layer 0 group as its own part
(only defaults to [G]; a part name other than BASE or BASE.<GROUP> refused); write_tail(src, D, G, ...) writes part TAIL.<G> of D (the rows
D+1's first hour needs, Block.tail at D+1 00:00, every code the writer writes, as ROWS codes TAIL.<G>.<name>); TailDay(root, D, G) reads
it back as D+1's day before (units Y29, Y30: BASE.<G> by TailDay = BASE.<G> by the text, byte for byte, the same sources).

THE ROWS: every line of every group of D, parsed by EDGE1's l0bin_v1.to_binary (pinned sha16 L0BIN_SHA16: the code that made l0bin_y52
from these same texts); each group PROVEN before anything is written, as l0bin proves it: the text re-made from the parse equals the text
byte for byte, and equals its producer manifest's text_sha16 when one is named. One refusal refuses the day: nothing is written. Per
(code = <G>.<name>, coin) the ROWS of the writer's contract (lab3.rows' columns): day (D-1 or D), as_of_us, known_at_us (None when empty),
value_kind (l0bin's: 0 EMPTY, 1 FLOAT, 2 WHOLE, 3 WORD, 4 OTHER), value_bits (the float64's bits as an int; NaN's bits where the text is
not a number), value_txt (the text of a WORD or OTHER value, else None), empty_reason ('' when none), stale (None when empty); in file
order, D-1's rows first.
THE D-1 TAIL (exact, tested against the whole D-1): C1 reads D-1's rows only for the step ends t in [D 00:00, 01:00) and answers with the
last row in key order (as_of, known_at, value text, reason text, day, position) among the rows with max(as_of, known_at) <= t. So of D-1's
rows of a (code, coin) only these can ever answer: the last in key order among those with max(as_of, known_at) <= D 00:00, and every row
with D 00:00 < max(as_of, known_at) < D 01:00. Those are handed, in file order; the others never answer and are not handed (counted).
Rows with an empty as_of or known_at are never kept by C1 (lab3.write.cells) and are not handed from D-1. D-1 rows of a coin not in the
day's coins, or of a code D lacks, cannot be written into D's part: not handed, counted and named.
A refusal in pass 2 (a text changed after pass 1 proved it: impossible for a sealed day or MemDay, named all the same) comes inside the
writer: its BASE.tmp_<UTC> folder stays, named in the refusal (never a part; lab3.days skips it).
THE CODES: every name of D's groups is a code; the catalog (METRICS: store, clock, exact_k, scope; unit 'word' = a WORD code) gives each
its step and its value kind. Handed: the stores the writer writes (lab3.write.WRITES: CLOCK and ROWS since 6.12b; CLOCK only before).
A ROWS code (step 'event': the 21 events, Y3) gets D's own rows only, never a D-1 tail (LAB2 08:21:14Z item 2: the reader reads D-1's
own part for 00:00 to 00:59); its D-1 rows are counted (prev_rows_of_rows_codes). Named, not handed: any other store (TABLE:
WAITING_KIND), and codes the catalog lacks (NOT_IN_CATALOG; strict=True refuses the day instead).
SOURCES AND SEAL (ARCH 14.3: the index keeps the sources' sha16 and SEAL): sources = {<day>/<G>.tsv: the sha16 of that group's TEXT}
for every group read (D and D-1), one identity whatever the source (a text folder: the text read; memory: the text handed; an l0bin
day: its manifest's text_sha16, the text it was made and re-made from); seal = D's SEAL_<D>.tsv text from a text folder, else None. TABLE_GROUPS (FIFTHS: a whole-day table, ARCH 5.1) are
not parsed for this part (named). A D coin not in the day's coins refuses the day (named): rows are never dropped.
MEMORY: codes are a lazy mapping in sorted order (the writer walks them sorted, so group by group): one group's parsed D rows at a time,
one (code, coin)'s ROWS lists at a time; the D-1 tails of all groups (small) stay. Pass 1 proves every group and keeps only the keys and
each D-1 tail; pass 2 parses each D group once more (its sha16 must equal pass 1's) as the writer asks for its codes.
SOURCES (one code path): TextDay (a sealed text folder), MemDay (the year build's texts in memory), BinDay (an l0bin_v1 day:
l0bin_y52 for 10 Sep to 9 Mar, whose text folders are gone, job 26993).
USE: python3 -B yrows_v1.py <text or l0bin root> <D> <out root> auto <METRICS> [--bin] [--prev-bin ROOT] [--first-day] [--strict] [--receipt FILE]
  (<root>/<D>/ and <root>/<D-1>/, or with --bin <root>/day=<D>/ and day=<D-1>/; coins: auto only = lab3.parts.part_coins of D's
  rows; --groups A2,C1: a CHECK run on part of a day, named in the receipt, never a day's real part; --prev-bin ROOT: D-1 from the l0bin
  day ROOT/day=<D-1> when D-1's text is gone, as 9 Mar for 10 Mar: same rows, sources by the same text sha16)
EXIT 0 written; 3 not sealed or no group; 4 refused (named); 2 usage."""
import collections.abc
import datetime
import hashlib
import importlib.util
import json
import os
import re
import sys
import time

import numpy as np

L0BIN_SHA16 = '03b4f29ffbc81ed1'      # team/BED/seats/EDGE1/proposals/l0bin/l0bin_v1.py (EDGE1 06:15:55Z: reuse as is)
L0BIN = os.environ.get('YROWS_L0BIN', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/BED/seats/EDGE1/proposals/l0bin/l0bin_v1.py')
CHUNK_BYTES = 1 << 23                 # a group's text in line pieces of about 8 MB (edition 7: memory). Measured (cloud, 2.1 M rows, 129 MB
BLOCK_BYTES = 1 << 23                 # of text): whole 1,926 MB peak; 64 MB pieces 1,242 MB; 8 MB 582 MB and faster (3.3 s vs 3.8 s)
TABLE_GROUPS = ('FIFTHS',)            # whole-day tables (ARCH 5.1; lab3 build_day TABLE_GROUPS): never part BASE
PART = 'BASE'                         # the part's name, set here only (ARCH 14.3 rev 21b S9: BIN is the prices kind)
PART_RE = re.compile(r'BASE(\.[A-Z0-9_]+)?')   # rev 22: BASE (a day written whole, to 19 Jul) or BASE.<G> (a layer 0 group, from 20 Jul)
TAIL = 'TAIL'                         # rev 22a: TAIL.<G> of D = D's rows D+1's first hour needs (Block.tail), ROWS codes TAIL.<G>.<name>
US = 1_000_000
HOUR = 3600 * US
COLS = ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')


class Refused(Exception):
    pass


_L0 = None


def l0bin(path=None):
    global _L0
    if _L0 is None:
        p = path or L0BIN
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        if h != L0BIN_SHA16:
            raise Refused('%s is %s, not the pinned l0bin_v1 %s' % (p, h, L0BIN_SHA16))
        sp = importlib.util.spec_from_file_location('_l0bin_for_yrows', p)
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        _L0 = m
    return _L0


def day_us(D):
    return int(datetime.datetime.strptime(str(D), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def prev_day(D):
    return (datetime.datetime.strptime(str(D), '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')


class TextDay:
    """a SEALED layer 0 text day folder: <G>.tsv.gz a group, SEAL_<D>.tsv, parts/<G>.manifest.tsv (producer text_sha16)"""
    def __init__(self, day_dir):
        self.dir = day_dir; self.name = os.path.basename(os.path.normpath(day_dir))

    def check(self):
        if not os.path.exists(os.path.join(self.dir, 'SEAL_%s.tsv' % self.name)):
            raise Refused('%s is not sealed (no SEAL_%s.tsv)' % (self.dir, self.name))

    def all_groups(self):
        return sorted(f[:-7] for f in os.listdir(self.dir) if f.endswith('.tsv.gz'))

    def raw(self, g):
        return l0bin().unzip(os.path.join(self.dir, g + '.tsv.gz'))

    def blocks(self, g):
        """the text streamed in BLOCK_BYTES blocks (the unzip l0bin_v1 uses: zlib_ng when installed, else gzip)"""
        try:
            from zlib_ng import gzip_ng as gz
        except ImportError:
            import gzip as gz
        with gz.open(os.path.join(self.dir, g + '.tsv.gz'), 'rb') as f:
            while True:
                c = f.read(BLOCK_BYTES)
                if not c:
                    break
                yield c

    def producer_sha(self, g):
        return l0bin().producer_sha(self.dir, g)

    def text_sha16(self, g, sh):
        return sh

    def seal_text(self):
        with open(os.path.join(self.dir, 'SEAL_%s.tsv' % self.name), encoding='utf-8') as f:
            return f.read()


class MemDay:
    """the year build's group texts in memory, {G: text bytes} (layer 0's writer rules; no producer manifest: the proof is the re-make)"""
    def __init__(self, name, texts):
        self.name = str(name); self.texts = texts

    def check(self):
        pass

    def all_groups(self):
        return sorted(self.texts)

    def raw(self, g):
        return self.texts[g]

    def blocks(self, g):
        t = self.raw(g)
        for i in range(0, len(t), BLOCK_BYTES):
            yield t[i:i + BLOCK_BYTES]

    def producer_sha(self, g):
        return ''

    def text_sha16(self, g, sh):
        return sh

    def seal_text(self):
        return None


class BinDay:
    """an l0bin_v1 day, <bin root>/day=<D>/<G>.parquet + MANIFEST_L0BIN.tsv: EDGE1's binary of a sealed text day, each group re-made
    byte for byte when it was made (l0bin_y52: 10 Sep to 9 Mar, whose text folders are gone: job 26993). Proof here: the manifest names
    the group with remade_equal yes, the file's sha16 is its parquet_sha16, its rows are the manifest's rows."""
    def __init__(self, day_dir):
        self.dir = day_dir; self.name = os.path.basename(os.path.normpath(day_dir)).replace('day=', ''); self._man = None

    def man(self):
        if self._man is None:
            rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(self.dir, 'MANIFEST_L0BIN.tsv')) if l.strip() and not l.startswith('#')]
            self._man = {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}
        return self._man

    def check(self):
        if not os.path.exists(os.path.join(self.dir, 'MANIFEST_L0BIN.tsv')):
            raise Refused('%s has no MANIFEST_L0BIN.tsv (not a converted l0bin day)' % self.dir)

    def all_groups(self):
        return sorted(self.man())

    def text_sha16(self, g, sh):
        return self.man()[g]['text_sha16']                              # the text this Parquet was made and re-made from

    def seal_text(self):
        return None

    def load(self, g, want_sha=None):
        import pyarrow.parquet as pq
        where = '%s %s' % (self.name, g)
        m = self.man().get(g); p = os.path.join(self.dir, g + '.parquet')
        if m is None or not os.path.exists(p):
            raise Refused('%s: not in the manifest or no Parquet' % where)
        sh = l0bin().file_sha16(p)
        if want_sha is not None and sh != want_sha:
            raise Refused('%s: the Parquet changed between the passes (%s, proved %s)' % (where, sh, want_sha))
        if want_sha is None and (m.get('remade_equal') != 'yes' or sh != m.get('parquet_sha16')):
            raise Refused('%s: the manifest says remade_equal %r, parquet_sha16 %s; the file is %s' % (where, m.get('remade_equal'), m.get('parquet_sha16'), sh))
        b = pq.read_table(p, use_threads=False)
        if want_sha is None and str(b.num_rows) != m.get('rows'):
            raise Refused('%s: %d rows, the manifest says %s' % (where, b.num_rows, m.get('rows')))
        return b, sh


class TailDay:
    """the day before as part TAIL.<G> of lab_days (ARCH 14 rev 22a; kanban Y2): the rows of that day its next day's first hour needs, written
    by write_tail through lab3.write as ROWS codes TAIL.<G>.<name>, read back through lab3.days as an l0bin-typed table of group G. Every
    field the tail rule and the writer use comes back as it went in: as_of, known_at, value_kind, the value's bits (NaN for no number, as
    the text path's), the text of WORD and OTHER values, the reason text, stale 1 or 0 (reason_text reads stale == 1 only)."""
    def __init__(self, root, day, group):
        self.root, self.name, self.group = root, str(day), group
        self.part = '%s.%s' % (TAIL, group); self.dir = os.path.join(root, 'day=%s' % self.name, self.part)

    def _ix(self):
        p = os.path.join(self.dir, 'index.json')
        if not os.path.isfile(p):
            raise Refused('%s %s: no part %s in %s (the day before is read from its TAIL part, ARCH 14 rev 22a): refused, nothing written'
                          % (self.name, self.group, self.part, self.root))
        return p

    def check(self):
        self._ix()

    def all_groups(self):
        return [self.group]

    def seal_text(self):
        return None

    def producer_sha(self, g):
        return ''

    def text_sha16(self, g, sh):
        """the text sha16 the tail was cut from (write_tail's sources), so BASE.<G>'s sources are the text path's"""
        ix = json.load(open(self._ix()))
        k = '%s/%s.tsv' % (self.name, g)
        if k not in ix.get('sources', {}):
            raise Refused('%s: its index names no source %s' % (self.dir, k))
        return ix['sources'][k]

    def load(self, g, want_sha=None):
        import pyarrow as pa
        from lab3 import days as DY
        if g != self.group:
            raise Refused('%s holds group %s, not %s' % (self.part, self.group, g))
        p = self._ix(); sh = DY.sha16_file(p)
        if want_sha is not None and sh != want_sha:
            raise Refused('%s: the TAIL part changed between the passes (%s, proved %s)' % (self.dir, sh, want_sha))
        rd = DY.Days(self.root, 'build'); ix = rd.index(self.name, self.part)
        pre = self.part + '.'
        col = {k: [] for k in ('name', 'coin', 'as_of_us', 'value_kind', 'bits', 'value_txt', 'known_at_us', 'stale', 'empty_reason')}
        for code in sorted(ix['readings']):
            if not code.startswith(pre):
                raise Refused('%s: code %s is not %s<name>' % (self.dir, code, pre))
            name = code[len(pre):]
            for coin, r in rd.rows(code, self.name, ix['coins']).items():
                if not r:
                    continue
                n = len(r['day'])
                col['name'] += [name] * n; col['coin'] += [coin] * n
                col['as_of_us'] += r['as_of_us']; col['known_at_us'] += r['known_at_us']; col['value_kind'] += r['value_kind']
                col['bits'] += [0x7FF8000000000000 if b is None else b for b in r['value_bits']]
                col['value_txt'] += r['value_txt']; col['stale'] += r['stale']; col['empty_reason'] += r['empty_reason']
        f = np.array(col['bits'], np.uint64).view('<f8') if col['bits'] else np.zeros(0, '<f8')
        b = pa.table({'name': pa.array(col['name'], pa.string()).dictionary_encode(), 'coin': pa.array(col['coin'], pa.string()).dictionary_encode(),
                      'as_of_us': pa.array(col['as_of_us'], pa.int64()), 'value_kind': pa.array(col['value_kind'], pa.int8()),
                      'value_f64': pa.array(f, pa.float64()), 'value_txt': pa.array(col['value_txt'], pa.string()),
                      'known_at_us': pa.array(col['known_at_us'], pa.int64()), 'stale': pa.array(col['stale'], pa.int8()),
                      'empty_reason': pa.array(col['empty_reason'], pa.string()).dictionary_encode(),
                      'flags': pa.array([''] * len(col['name']), pa.string()).dictionary_encode()})
        return b, sh


def line_pieces(blocks, size):
    """bytes blocks of one text, in order -> its pieces, each ending at the first line end at or after `size` bytes (a line is never cut),
    the last one what is left (it may lack its newline). The pieces joined are the text, byte for byte."""
    carry = b''
    for blk in blocks:
        if not blk:
            continue
        data = carry + blk if carry else blk
        pos = 0
        while len(data) - pos >= size:
            cut = data.find(b'\n', pos + size - 1)
            if cut < 0:
                break
            yield data[pos:cut + 1]
            pos = cut + 1
        carry = data[pos:]
    if carry:
        yield carry


def _head_end(t):
    """the index just after the 2nd line end (the banner and the header lines), or -1"""
    i = t.find(b'\n')
    j = t.find(b'\n', i + 1) if i >= 0 else -1
    return j + 1 if j >= 0 else -1


def _piece(L, raw, where, prove):
    try:
        b, banner = L.to_binary(raw)
    except L.Refused as e:
        raise Refused('%s: %s' % (where, e))
    except Exception as e:                                              # a text that does not parse as layer 0's
        raise Refused('%s: does not parse (%s: %s)' % (where, type(e).__name__, str(e)[:200]))
    if prove and L.remake(banner, b) != raw:
        raise Refused('%s: the text re-made from the parse differs from the text' % where)
    return b


def parse(src, g, want_sha=None, stats=None):
    """-> (typed table, sha16 of the text). Pass 1 (want_sha None): the proof (producer sha, re-made byte for byte). Pass 2: the text
    must be the one pass 1 proved (same sha16). A BinDay proves by its manifest (BinDay.load).
    MEMORY (edition 7; job 27329: a whole group at once peaked 5,680 MB for 5.9 M rows): the text is streamed (src.blocks) and cut into
    line pieces of about CHUNK_BYTES; each piece, with the banner and header lines in front, is parsed and re-made byte for byte by
    the pinned l0bin_v1 as it is; the sha16 runs over the whole text. Every piece equal to its re-make = the whole text equal to its
    re-make (the pieces joined are the text). The sha16 runs over the bytes parsed, and bytes parsed must equal bytes read, else Refused
    (LAB4 10:03:12Z: a piece lost was refused by nothing). The pieces' tables are joined into one (dictionaries unified). stats: {<day>/<G>: pieces}."""
    if hasattr(src, 'load'):
        return src.load(g, want_sha)
    import pyarrow as pa
    L = l0bin()
    where = '%s %s' % (src.name, g)
    h = hashlib.sha256(); nread = [0]; nparsed = 0                    # the sha16 runs over the bytes PARSED (LAB4 10:03:12Z)

    def counted(it):
        for blk in it:
            nread[0] += len(blk)
            yield blk
    head, pending, tabs = None, b'', []
    for piece in line_pieces(counted(src.blocks(g)), CHUNK_BYTES):
        if head is None:
            pending += piece
            j = _head_end(pending)
            if j < 0:
                continue
            head, raw, pending = pending[:j], pending, None
            h.update(raw); nparsed += len(raw)
        else:
            raw = head + piece; h.update(piece); nparsed += len(piece)
        tabs.append(_piece(L, raw, where, want_sha is None)); del raw
    if head is None:                                                    # no header line end in the whole text: parsed as it is
        h.update(pending); nparsed += len(pending)
        tabs.append(_piece(L, pending, where, want_sha is None))
    if nparsed != nread[0]:
        raise Refused('%s: %d bytes parsed, %d bytes read (a piece lost between the read and the parse)' % (where, nparsed, nread[0]))
    sh = h.hexdigest()[:16]
    if want_sha is not None and sh != want_sha:
        raise Refused('%s: the text changed between the passes (%s, proved %s)' % (where, sh, want_sha))
    if want_sha is None:
        psha = src.producer_sha(g)
        if psha and psha != sh:
            raise Refused('%s: the text read is %s, its producer manifest says %s' % (where, sh, psha))
    if stats is not None:
        stats['%s/%s' % (src.name, g)] = len(tabs)
    b = tabs[0] if len(tabs) == 1 else pa.concat_tables(tabs).unify_dictionaries()
    return b, sh


def _dict(col, what):
    """a dictionary column -> (int32 ids, the texts); the pinned l0bin_v1 reads strings never null (strings_can_be_null=False)"""
    import pyarrow as pa
    import pyarrow.compute as pc
    a = col.combine_chunks() if hasattr(col, 'combine_chunks') else col
    if not pa.types.is_dictionary(a.type):
        a = pc.dictionary_encode(a)
    if a.null_count:
        raise Refused('%d empty %s ids (the pinned reader never gives one)' % (a.null_count, what))
    return a.indices.to_numpy(zero_copy_only=False).astype(np.int32, copy=False), a.dictionary.to_pylist()


def _ints(col, dt):
    a = col.combine_chunks() if hasattr(col, 'combine_chunks') else col
    ok = a.is_valid().to_numpy(zero_copy_only=False) if a.null_count else None
    return a.fill_null(0).to_numpy(zero_copy_only=False).astype(dt, copy=False), ok


class Block:
    """one group-day's typed table as numpy columns, indexed by (name, coin) -> its row positions in file order.
    Block(hold, day): hold is a one-item list holding the parsed table; it is emptied and each table column is dropped as soon as it is
    copied out, so the table is gone before the sort (memory: job 20260670, C1 peaked 1,917 MB with the table alive beside the Block).
    Per row it keeps 8 B as_of, 8 B known_at, 8 B value bits, 1 B kind, 4 B reason id, 1 B stale, 4 B order + the value texts."""
    def __init__(self, hold, day):
        self.day = int(day)
        if hold is None:                                                # Block.take builds its own
            return
        b = hold.pop(); assert not hold, 'Block(hold): a one-item list'
        self.n = b.num_rows
        cols = {c: b.column(c) for c in b.column_names}; del b          # the table released; its columns go one by one below
        ni, self.names = _dict(cols.pop('name'), 'name'); ci, self.coins = _dict(cols.pop('coin'), 'coin')
        self.asof, self.asof_ok = _ints(cols.pop('as_of_us'), np.int64)
        self.known, self.known_ok = _ints(cols.pop('known_at_us'), np.int64)
        self.kind = cols.pop('value_kind').combine_chunks().to_numpy(zero_copy_only=False).astype(np.int8, copy=False)
        f = cols.pop('value_f64').combine_chunks()
        self.bits = np.ascontiguousarray(f.fill_null(float('nan')).to_numpy(zero_copy_only=False), '<f8').view('<u8'); del f
        self.txt = cols.pop('value_txt').combine_chunks()
        self.ri, self.reasons = _dict(cols.pop('empty_reason'), 'empty_reason')
        self.stale, self.stale_ok = _ints(cols.pop('stale'), np.int8)   # int8 in the pinned schema (l0bin_v1 line 83)
        del cols
        key = ni.astype(np.int64) * max(len(self.coins), 1) + ci; del ni, ci
        self.order = np.argsort(key, kind='stable').astype(np.int32)    # by name, coin, file row (stable: ties keep file order)
        self._index(key[self.order] if self.n else key); del key

    def _index(self, sk):
        """where = {(name, coin): (start, end) in order}; sk = the sorted key name id * len(coins) + coin id"""
        self.where = {}
        if self.n:
            cut = np.flatnonzero(sk[1:] != sk[:-1]) + 1
            starts = np.concatenate([[0], cut]); ends = np.concatenate([cut, [self.n]])
            nc = max(len(self.coins), 1)
            self.where = {(self.names[int(sk[s]) // nc], self.coins[int(sk[s]) % nc]): (int(s), int(e))
                          for s, e in zip(starts.tolist(), ends.tolist())}

    def take(self, ix):
        """a Block of the rows ix only (ascending file positions), cut from this Block's own arrays (the D-1 tail: no table kept)"""
        ix = np.asarray(ix, np.int64)
        t = Block(None, self.day); t.n = len(ix); t.names, t.coins, t.reasons = self.names, self.coins, self.reasons
        for a in ('asof', 'asof_ok', 'known', 'known_ok', 'kind', 'bits', 'ri', 'stale', 'stale_ok'):
            v = getattr(self, a); setattr(t, a, None if v is None else v[ix])
        t.txt = self.txt.take(ix)
        new = np.full(self.n, -1, np.int32); new[ix] = np.arange(len(ix), dtype=np.int32)
        order, t.where, at = [], {}, 0
        for k, (s, e) in self.where.items():                            # file order kept inside each (name, coin)
            m = new[self.order[s:e]]; m = m[m >= 0]
            if len(m):
                order.append(m); t.where[k] = (at, at + len(m)); at += len(m)
        t.order = np.concatenate(order).astype(np.int32) if order else np.zeros(0, np.int32)
        return t

    def keys(self):
        return self.where.keys()

    def ix(self, name, coin):
        se = self.where.get((name, coin))
        return None if se is None else self.order[se[0]:se[1]]

    def rows(self, ix, out):
        if ix is None or not len(ix):
            return
        def nul(v, ok):
            return v[ix].tolist() if ok is None else [x if o else None for x, o in zip(v[ix].tolist(), ok[ix].tolist())]
        out['day'].extend([self.day] * len(ix))
        out['as_of_us'].extend(nul(self.asof, self.asof_ok))
        out['known_at_us'].extend(nul(self.known, self.known_ok))
        out['value_kind'].extend(self.kind[ix].tolist())
        out['value_bits'].extend(self.bits[ix].tolist())
        out['value_txt'].extend(self.txt.take(ix).to_pylist())
        out['empty_reason'].extend([self.reasons[i] for i in self.ri[ix].tolist()])
        out['stale'].extend(nul(self.stale, self.stale_ok))

    def tail(self, d0, AS):
        """{(name, coin): positions} of the D-1 rows that can answer a step end in [d0, d0 + 1 h) under C1 (see the docstring); AS =
        lab3.asof (value_text, reason_text: the writer's own key texts)"""
        out = {}
        valid = np.ones(self.n, bool)
        if self.asof_ok is not None:
            valid &= self.asof_ok
        if self.known_ok is not None:
            valid &= self.known_ok
        te = np.maximum(self.asof, self.known)
        for key, (s, e) in self.where.items():
            ix = self.order[s:e]
            v = valid[ix]; t = te[ix]
            late = ix[v & (t > d0) & (t < d0 + HOUR)]
            ear = ix[v & (t <= d0)]
            keep = list(late.tolist())
            if len(ear):
                a = self.asof[ear]; k = self.known[ear]
                top = (a == a.max())
                kt = k[top].max()
                cand = ear[top & (k == kt)]
                if len(cand) == 1:
                    keep.append(int(cand[0]))
                else:                                                   # a tie of (as_of, known_at): the texts, then the position
                    def kk(i):
                        st = None if (self.stale_ok is not None and not self.stale_ok[i]) else int(self.stale[i])
                        return (AS.value_text(int(self.kind[i]), int(self.bits[i]), self.txt[int(i)].as_py()),
                                AS.reason_text(self.reasons[self.ri[i]], st), int(i))
                    keep.append(int(max(cand.tolist(), key=kk)))
            if keep:
                out[key] = np.array(sorted(keep), np.int64)
        return out


class DayCodes(collections.abc.Mapping):
    """the handed codes of day D, lazily: {code: {'step', 'kind', 'rows': CodeCoins}}; one D group parsed at a time"""
    def __init__(self, dsrc, shas, D, P, specs, keys, tails):
        self.dsrc, self.shas, self.D, self.P, self.specs = dsrc, shas, D, P, specs
        self.keys_ = keys                                   # {code: frozenset of coins}
        self.tails = tails                                  # {group: (Block of D-1's tail rows, {(name, coin): positions})}
        self.cur = None; self.block = None; self.loads = collections.Counter(); self.last = None; self.built = 0

    def __iter__(self):
        return iter(sorted(self.keys_))

    def __len__(self):
        return len(self.keys_)

    def __getitem__(self, code):
        if code not in self.keys_:
            raise KeyError(code)
        s = self.specs[code]
        return {'step': s['clock'], 'kind': s['value'], 'rows': CodeCoins(self, code)}

    def group_block(self, g):
        if self.cur != g:
            self.block = None; self.cur = None; self.last = None             # the old group released first
            self.block = Block([parse(self.dsrc, g, self.shas[g])[0]], self.D)   # the list holds the only reference
            self.cur = g; self.loads[g] += 1
        return self.block

    def rows(self, code, coin):
        if self.last is not None and self.last[0] == (code, coin):
            return self.last[1]
        g, name = code.split('.', 1)
        out = {c: [] for c in COLS}
        t = self.tails.get(g)
        if t is not None:
            t[0].rows(t[1].get((name, coin)), out)                          # D-1's tail first (file order), then D
        blk = self.group_block(g)
        blk.rows(blk.ix(name, coin), out)
        self.last = ((code, coin), out); self.built += 1
        return out


class CodeCoins(collections.abc.Mapping):
    def __init__(self, dc, code):
        self.dc, self.code = dc, code

    def __iter__(self):
        return iter(sorted(self.dc.keys_[self.code]))

    def __len__(self):
        return len(self.dc.keys_[self.code])

    def __getitem__(self, coin):
        if coin not in self.dc.keys_[self.code]:
            raise KeyError(coin)
        return self.dc.rows(self.code, coin)


def read_catalog(path, writer):
    """the writer's catalog (load_catalog: kind = store, clock, exact_k, scope) + value: WORD when METRICS' unit is 'word', else NUMBER"""
    import csv
    cat = writer.load_catalog(path)
    csv.field_size_limit(10 ** 9)
    with open(path, newline='') as f:
        rows = csv.reader((l for l in f if not l.startswith('#')), delimiter='\t')
        h = next(rows)
        if 'unit' not in h:
            raise Refused('%s lacks the column unit (WORD codes: unit word)' % path)
        ic, iu = h.index('code'), h.index('unit')
        for r in rows:
            if len(r) > max(ic, iu) and r[ic] in cat:
                cat[r[ic]]['value'] = 'WORD' if r[iu].strip() == 'word' else 'NUMBER'
    for c in cat.values():
        c.setdefault('value', 'NUMBER')
    return cat


def plan_day(dsrc, psrc, D, coins, catalog, AS, strict=False, tail=True, only=None, kinds=('CLOCK',)):
    """pass 1: every group of D (and D-1) proven; -> (keys, shas, tails, notes); raises Refused (nothing written). tail=False hands
    every kept D-1 row (the units' oracle for the tail); only = a list of groups (a CHECK run on part of a day, named in the receipt);
    kinds = the catalog stores handed (the writer's WRITES); ROWS codes get no D-1 rows. coins None: the day's coins by lab3.parts.part_coins
    (the roster of D's rows, MARKET last for a market code: LAB1 09:10:04Z), in notes['day_coins']. A code with rows on D-1 and none on D
    is WRITTEN for D from D-1's rows (LAB1 09:12:07Z; named in prev_only_codes). A whole GROUP on one of the two days only refuses the
    day by name before anything is parsed (LAB1 09:34:26Z: a missing D-1 is STOPPED unless team/LAB3's first-days list names it, and a
    first day waits lab3.write's NO_PREV_DAY; one rule with 6.20 v3: nothing left out)"""
    P = prev_day(D); d0 = day_us(D)
    dsrc.check()
    if psrc is not None:
        psrc.check()
    groups = [g for g in dsrc.all_groups() if g not in TABLE_GROUPS and (only is None or g in only)]
    skipped = [g for g in dsrc.all_groups() if g in TABLE_GROUPS]
    if not groups:
        raise Refused('%s holds no group' % dsrc.name)
    if psrc is not None:                                                    # the two days hold the same groups, or the day is refused
        pg = set(g for g in psrc.all_groups() if g not in TABLE_GROUPS and (only is None or g in only))
        d_only, p_only = sorted(set(groups) - pg), sorted(pg - set(groups))
        if d_only or p_only:
            raise Refused('groups on one day only (never left out, never a guessed first hour): on %s only %s; on the day before only %s; '
                          'a first day comes from team/LAB3\'s first-days list and lab3.write\'s NO_PREV_DAY (LAB1 09:34:26Z)' % (D, d_only, p_only))
    cset = set(coins) if coins is not None else None
    keys, shas, tails = {}, {}, {}; allc = set()
    notes = {'groups_only': sorted(only) if only is not None else None, 'table_groups_not_parsed': skipped, 'not_in_catalog': [], 'waiting_kind': [], 'prev_only_codes': [],
             'prev_rows_read': 0, 'prev_rows_handed': 0, 'prev_coin_rows_not_in_day': 0, 'prev_rows_of_rows_codes': 0,
             'd_rows': 0, 'sources': {}, 'pieces': {}}
    outside = collections.defaultdict(set)
    for g in groups:
        b, shas[g] = parse(dsrc, g, stats=notes['pieces'])
        notes['sources']['%s/%s.tsv' % (D, g)] = dsrc.text_sha16(g, shas[g])
        hold = [b]; del b; blk = Block(hold, D)
        notes['d_rows'] += blk.n
        for name, coin in blk.keys():
            code = '%s.%s' % (g, name)
            keys.setdefault(code, set()).add(coin); allc.add(coin)
            if cset is not None and coin not in cset:
                outside[code].add(coin)
        del blk
    d_codes = set(keys)
    nic = sorted(c for c in keys if c not in catalog)
    wait = sorted(c for c in keys if c in catalog and catalog[c].get('kind') not in kinds)
    notes['not_in_catalog'] = nic; notes['waiting_kind'] = wait
    if nic and strict:
        raise Refused('%d codes of %s the catalog lacks (strict): %s' % (len(nic), D, ', '.join(nic[:8])))
    for c in nic + wait:
        keys.pop(c, None)
    bad = sorted('%s:%s' % (c, ','.join(sorted(outside[c])[:3])) for c in keys if outside.get(c))
    if bad:
        raise Refused('rows of coins not in the day\'s coins (never dropped): %s' % '; '.join(bad[:8]))
    if cset is None:
        cset = (allc - {'MARKET'}) | {'MARKET'}                             # the day's roster; MARKET placed by part_coins
    if psrc is not None:
        pgroups = [g for g in psrc.all_groups() if g not in TABLE_GROUPS and (only is None or g in only)]
        for g in pgroups:
            b, psh = parse(psrc, g, stats=notes['pieces'])
            notes['sources']['%s/%s.tsv' % (P, g)] = psrc.text_sha16(g, psh)
            hold = [b]; del b; pb = Block(hold, P)
            notes['prev_rows_read'] += pb.n
            if tail:
                tl = pb.tail(d0, AS)
            else:
                ok = np.ones(pb.n, bool)
                for m in (pb.asof_ok, pb.known_ok):
                    if m is not None:
                        ok &= m
                tl = {k: pb.ix(*k)[ok[pb.ix(*k)]] for k in pb.keys()}
                tl = {k: v for k, v in tl.items() if len(v)}
            keep = {}
            for (name, coin), ix in tl.items():
                code = '%s.%s' % (g, name)
                if code not in keys:
                    if code in d_codes:                                         # named above (NOT_IN_CATALOG, WAITING_KIND)
                        continue
                    if code not in catalog:                                     # a D-1-only code the catalog lacks
                        if strict:
                            raise Refused('%s: a code of D-1 the catalog lacks (strict)' % code)
                        notes['not_in_catalog'] = sorted(set(notes['not_in_catalog']) | {code}); continue
                    if catalog[code].get('kind') not in kinds:
                        notes['waiting_kind'] = sorted(set(notes['waiting_kind']) | {code}); continue
                    keys[code] = set(); notes['prev_only_codes'].append(code)  # rows on D-1, none on D: WRITTEN for D (LAB1 09:12:07Z)
                if catalog[code].get('kind') == 'ROWS':                        # D's own rows only: D-1's part answers 00:00 to 00:59
                    notes['prev_rows_of_rows_codes'] += len(ix); continue
                if coin not in cset:
                    notes['prev_coin_rows_not_in_day'] += len(ix); continue
                keep[(name, coin)] = ix
            if keep:
                allix = np.unique(np.concatenate(list(keep.values())))
                sb = pb.take(allix)                                             # the tail rows only, in file order, indexed by key
                tails[g] = (sb, {k: sb.ix(*k) for k in keep})                   # = keep[k] in sb's positions (each row has one key)
                for (name, coin), ix in keep.items():
                    keys['%s.%s' % (g, name)].add(coin)
                notes['prev_rows_handed'] += len(allix)
            del pb
        notes['prev_only_codes'] = sorted(set(notes['prev_only_codes']))
    if coins is None:
        from lab3 import parts as PT                                        # one rule, one place (rule 32; LAB2's lab3.parts)
        coins = PT.part_coins(sorted(allc), [catalog[c].get('scope', 'coin') for c in keys])
    notes['day_coins'] = list(coins)
    return {c: frozenset(v) for c, v in keys.items()}, shas, tails, notes


def write_day(dsrc, psrc, D, out_root, coins, catalog, writer=None, AS=None, strict=False, tail=True, only=None, say=print, part=PART):
    """D (+ its D-1 tail) -> part BASE (or BASE.<G>: ARCH 14 rev 22) of lab_days through the one writer; -> receipt dict; raises Refused
    (nothing written). coins None: lab3.parts.part_coins of the rows handed; a BASE.<G> part equal to BASE's codes needs BASE's coins (the
    day's roster + MARKET) from its caller. part BASE.<G> holds group G only: only defaults to [G], another only is refused."""
    if not isinstance(part, str) or not PART_RE.fullmatch(part):
        raise Refused('part %r: BASE or BASE.<GROUP> (ARCH 14 rev 22)' % (part,))
    if part != PART:
        G = part[len(PART) + 1:]
        if only is None:
            only = [G]
        elif list(only) != [G]:
            raise Refused('part %s holds group %s only; groups %s asked' % (part, G, list(only)))
    if writer is None:
        from lab3 import write as writer
    if AS is None:
        AS = writer.AS
    D = str(D); t0 = time.time()
    kinds = tuple(getattr(writer, 'WRITES', ('CLOCK',)))
    keys, shas, tails, notes = plan_day(dsrc, psrc, D, coins, catalog, AS, strict=strict, tail=tail, only=only, kinds=kinds)
    coins = notes['day_coins']
    seal = dsrc.seal_text()
    t1 = time.time()
    dc = DayCodes(dsrc, shas, D, prev_day(D), catalog, keys, tails)
    try:
        writer.check_catalog(dc, catalog)
    except ValueError as e:
        raise Refused(str(e)[:600])
    try:
        ix = writer.write_part(out_root, int(D), part, dc, coins, catalog=catalog, sources=notes['sources'], seal=seal)
    except Refused as e:                                                # pass 2 found a text changed: the writer's tmp stays, named
        dd = os.path.join(out_root, 'day=%s' % D)
        left = sorted(f for f in os.listdir(dd) if f.startswith(part + '.tmp_')) if os.path.isdir(dd) else []
        raise Refused('%s; the writer\'s unfinished %s stays (never a part: readers skip .tmp_ names)' % (e, ', '.join(left) or 'nothing'))
    by_kind = dict(collections.Counter(catalog[c]['kind'] for c in keys))
    rc = dict(notes, day=D, codes_handed=len(keys), codes_by_kind=by_kind, seal_chars=len(seal or ''), coins=len(coins), group_loads=dict(dc.loads), rows_lists_built=dc.built,
              index_codes=len(ix.get('readings', {})), pass1_s=round(t1 - t0, 2), write_s=round(time.time() - t1, 2),
              l0bin_sha16=L0BIN_SHA16, part=part)
    say('YROWS %s: %d codes written to part %s (%s; %d coins); %d WAITING_KIND; %d NOT_IN_CATALOG; %d D-1-only codes (written); D rows %d, D-1 rows %d '
        'read, %d handed (the tail); %.1f s + %.1f s' % (D, len(keys), part, ', '.join('%s %d' % kv for kv in sorted(by_kind.items())), len(coins),
                                                        len(notes['waiting_kind']), len(notes['not_in_catalog']),
                                                        len(notes['prev_only_codes']), notes['d_rows'], notes['prev_rows_read'],
                                                        notes['prev_rows_handed'], rc['pass1_s'], rc['write_s']))
    return rc


def next_day(D):
    import datetime
    return (datetime.datetime.strptime(str(D), '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d')


def write_tail(src, D, G, catalog, out_root, writer=None, AS=None):
    """part TAIL.<G> of D (ARCH 14 rev 22a): the rows of group G on D that D+1's first hour needs, by Block.tail at D+1 00:00 (the last
    row with max(as_of, known_at) <= D+1 00:00, and every row known in (D+1 00:00, D+1 01:00)), for every code the writer writes (CLOCK and
    ROWS: a ROWS code's tail rows are never handed to D+1, but they make a code with rows on D only exist on D+1, written with no rows, as
    the text path does: Y30, G2.E02); ROWS codes TAIL.<G>.<name>, each with its base code's value kind, scope and exact_k;
    coins by lab3.parts.part_coins (MARKET last for a market scope); sources = {D/G.tsv: the text sha16}. Read back by TailDay. -> index"""
    if writer is None:
        from lab3 import write as writer
    if AS is None:
        AS = writer.AS
    from lab3 import parts as PT
    D = str(D); src.check()
    if G not in src.all_groups():
        raise Refused('%s: no group %s' % (src.name, G))
    b, sh = parse(src, G); hold = [b]; del b
    blk = Block(hold, D)
    tl = blk.tail(day_us(next_day(D)), AS)
    kinds = tuple(getattr(writer, 'WRITES', ('CLOCK',)))
    codes, tcat, coins = {}, {}, set()
    for (name, coin), ix in sorted(tl.items()):
        base = '%s.%s' % (G, name)
        if base not in catalog or catalog[base].get('kind') not in kinds:
            continue
        code = '%s.%s.%s' % (TAIL, G, name)
        c = codes.setdefault(code, {'step': 'event', 'kind': catalog[base].get('value', 'NUMBER'), 'rows': {}})
        r = {k: [] for k in COLS}; blk.rows(ix, r); c['rows'][coin] = r; coins.add(coin)
        tcat[code] = {'kind': 'ROWS', 'clock': 'event', 'exact_k': catalog[base].get('exact_k'), 'scope': catalog[base].get('scope', 'coin'),
                      'value': catalog[base].get('value', 'NUMBER')}
    # no row for the next day's first hour: an EMPTY TAIL part (0 codes, named by its index), never a refusal: the text path then hands
    # no tail either, and a member must not fail on a quiet day (edition 8b, Y30c)
    cl = PT.part_coins(sorted(coins), [tcat[c]['scope'] for c in sorted(tcat)]) if codes else []
    return writer.write_part(out_root, int(D), '%s.%s' % (TAIL, G), codes, cl, catalog=tcat,
                             sources={'%s/%s.tsv' % (D, G): src.text_sha16(G, sh)})


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('text_root'); ap.add_argument('day'); ap.add_argument('out_root'); ap.add_argument('coins'); ap.add_argument('metrics')
    ap.add_argument('--first-day', action='store_true'); ap.add_argument('--strict', action='store_true'); ap.add_argument('--receipt')
    ap.add_argument('--bin', action='store_true'); ap.add_argument('--groups', help='CHECK runs only: A2,C1 (named in the receipt)')
    ap.add_argument('--prev-bin', help='an l0bin root holding day=<D-1>: D-1 read from it (10 Mar: 9 Mar\'s text is gone, l0bin_y52 holds it)')
    a = ap.parse_args(argv)
    if a.first_day:
        print('USAGE: --first-day is refused: a first day comes only from team/LAB3\'s first-days list, written with lab3.write\'s NO_PREV_DAY (LAB1 09:34:26Z)', flush=True)
        return 2
    if a.coins != 'auto':
        print('USAGE: coins must be auto: a day\'s coins come from lab3.parts.part_coins only (LAB1 09:10:04Z, rule 32)', flush=True)
        return 2
    from lab3 import write as W
    try:
        cat = read_catalog(a.metrics, W)
        S, fmt = (BinDay, 'day=%s') if a.bin else (TextDay, '%s')
        dsrc = S(os.path.join(a.text_root, fmt % a.day))
        psrc = None if a.first_day else (BinDay(os.path.join(a.prev_bin, 'day=%s' % prev_day(a.day))) if a.prev_bin
                                         else S(os.path.join(a.text_root, fmt % prev_day(a.day))))
        if psrc is not None and not os.path.isdir(psrc.dir):
            raise Refused('%s missing (the day before, read for 00:00 to 00:59): give --first-day only for the first day' % psrc.dir)
        only = a.groups.split(',') if a.groups else None
        rc = write_day(dsrc, psrc, a.day, a.out_root, None, cat, writer=W, strict=a.strict, only=only)
    except Refused as e:
        print('REFUSED %s: %s' % (a.day, e), flush=True)
        return 3 if ('not sealed' in str(e) or 'no group' in str(e)) else 4
    rc['catalog'] = a.metrics; rc['catalog_sha16'] = l0bin().file_sha16(a.metrics)   # the METRICS revision read (LAB4 09:11:25Z note b)
    if a.receipt:
        with open(a.receipt, 'x') as f:
            json.dump(rc, f, sort_keys=True, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
