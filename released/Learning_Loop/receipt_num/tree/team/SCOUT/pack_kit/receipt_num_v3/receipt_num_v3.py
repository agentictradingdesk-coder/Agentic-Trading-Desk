#!/usr/bin/env python3
"""receipt_num_v3.py (SCO-A151 for SCOUT, 6 Nov 2026; PLAYGROUND, TEST, NOT REVIEWED; built test first, tests/test_receipt_num_v3.py):
receipt_num_v2.py b0c2770f57addc2b plus three fixes, nothing else. Faults H3 and H4 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106
(REPORT e479f0baf773abce), and one found while testing them:
  H3 DUP_HEADER: on the v2 TSV path (any v2 filter, or count_ge) a header that names one column twice is refused before any filter or
     melt (v2 melted waves_2509 twice and counted the first cell twice), and so is a melted long header that names one column twice
     (a <name>_<S> column whose <name> is suffix or the prefix word). check refuses such a line too, so a v2 line sealed on a duplicate
     header now fails check.
  H4 exact count_ge: the threshold and every cell are compared as exact decimals (Decimal of their text), never as floats, so
     9007199254740993 is not rounded down. The refusals of v2 are kept: BAD_VALUE (a threshold that is not a finite number as a float)
     and NOT_NUMBER (a cell that is not), so the range accepted is exactly v2's.
  count_ge on a .jsonl input crashed in v2 (TypeError, rc 1); v3 refuses it FILTER_FORMAT, as v2's text says (count_ge reads TSV only).
v2 text follows.
receipt_num_v2.py (SCO-A137 for SCOUT, 6 Nov 2026; PLAYGROUND, TEST, NOT REVIEWED; built test first, tests/test_receipt_num_v2.py;
made by make_receipt_num_v2.py from receipt_num_v1.py 039ae4e810bc9939, gap GV15-04): v1 plus, for TSV inputs only, the kit output
shapes: --skip-comment (drop every line starting with #, as COUNT_V1.tsv, SUMMARY.tsv and REAL_V1.tsv carry), --drop-row V (drop the
data rows whose first field is V, e.g. COUNT_V1.tsv ALL; refuses NO_DROP when none is), --where C=V (keep rows with C equal to V,
repeatable, before a melt), --melt-prefix P (wide by month to long: one row per suffix S of the P<S> columns, columns suffix, P without
its trailing _, and every <name> with a <name>_<S> column; NO_MELT when no column has P), --long-where C=V (after the melt), and op
count_ge (--column, --value a number: the rows whose number is at least V; BAD_VALUE otherwise). Filters are kept in the operation
field, so check recomputes them; check also accepts a receipt_num_v1 line (its seal) unchanged. FILTER_FORMAT: a filter on JSONL.
v1 docstring follows. receipt_num_v1.py (SCO-A96 for SCOUT, 6 Nov 2026; PLAYGROUND, TEST, NOT REVIEWED; built test first, test_receipt_num_v1.py).
A number enters a receipt only through this tool: it computes a named number from a named input file and appends one line.
  python3 -B receipt_num_v1.py add --receipt R --name N --op OP --input F [--column C] [--value V] [--format tsv|jsonl]
  python3 -B receipt_num_v1.py check --receipt R
OP: count_rows | count_eq (--column, --value) | sum | mean | min | max (--column). Format from the extension (.tsv, .jsonl)
or --format. TSV: first line is the header, tab separated, no quoting; one trailing CR per line is dropped; a blank line or,
for a column op, a row with a different number of fields refuses. JSONL: one JSON object per line; count_eq matches a
string equal to V or a non-string whose JSON text equals V (so --value 5 matches 5 and "5"); a missing key is not counted
by count_eq and refuses for sum, mean, min, max; numbers must be JSON numbers (true/false refuse). Non-finite numbers refuse.
Receipt: TSV, header name value operation input input_sha16 utc seal; utc from date -u; seal = sha16 of the line's other
fields with the tool tag, so a hand-typed or hand-edited line fails check. add appends under a lock and refuses a name
already in the receipt. check rereads every line and fails a line whose seal, input sha16 or recomputed value differs.
rc: add 0 written, 3 refused (REFUSED <WORD>: why), 2 usage; check 0 PASS, 3 FAIL. Writes only the receipt."""
import argparse, fcntl, hashlib, json, math, os, re, subprocess, sys
from decimal import Decimal, InvalidOperation

TAG = 'receipt_num_v3'
TAGS = ('receipt_num_v3', 'receipt_num_v2', 'receipt_num_v1')   # check accepts a v2 or v1 line by its own seal
NEWKEYS = ('skip_comment', 'drop_row', 'where', 'melt_prefix', 'long_where')
HEADER = ['name', 'value', 'operation', 'input', 'input_sha16', 'utc', 'seal']
OPS = ('count_rows', 'count_eq', 'count_ge', 'sum', 'mean', 'min', 'max')
NAME_RX = re.compile(r'[A-Za-z0-9_.:-]{1,80}')
INT_RX = re.compile(r'-?[0-9]+')


class Refused(Exception):
    def __init__(self, word, why):
        Exception.__init__(self, '%s: %s' % (word, why))
        self.word, self.why = word, why


class Usage(Exception):
    pass


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def seal(fields, tag=TAG):
    return sha16_bytes((tag + '|' + '\t'.join(fields)).encode('utf-8'))


def utc_now():
    return subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], stdout=subprocess.PIPE, universal_newlines=True,
                          check=True).stdout.strip()


def fmt(x):
    if isinstance(x, int):
        return str(x)
    return '%.12g' % x


def split_lines(text):
    L = text.split('\n')
    if L and L[-1] == '':
        L.pop()
    return [l[:-1] if l.endswith('\r') else l for l in L]


def tsv_number(cell, n):
    s = cell.strip()
    if INT_RX.fullmatch(s):
        return int(s)
    try:
        x = float(s)
    except ValueError:
        raise Refused('NOT_NUMBER', 'line %d: %r is not a number' % (n, cell))
    if not math.isfinite(x):
        raise Refused('NOT_NUMBER', 'line %d: %r is not a finite number' % (n, cell))
    return x


def exact_number(cell, n):
    """v3: a cell as an exact Decimal; v2's NOT_NUMBER refusals first (tsv_number), so the accepted range is v2's"""
    tsv_number(cell, n)
    try:
        return Decimal(cell.strip())
    except InvalidOperation:
        raise Refused('NOT_NUMBER', 'line %d: %r is not an exact decimal number' % (n, cell))


def dups(head):
    return sorted(set(h for h in head if head.count(h) > 1))


def json_number(row, col, n):
    if col not in row:
        raise Refused('NOT_NUMBER', 'line %d: no key %r' % (n, col))
    x = row[col]
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise Refused('NOT_NUMBER', 'line %d: %r is not a JSON number' % (n, x))
    if isinstance(x, float) and not math.isfinite(x):
        raise Refused('NOT_NUMBER', 'line %d: %r is not a finite number' % (n, x))
    return x


def filt(head, data, pairs, stage):
    for c, v in pairs:
        if c not in head:
            raise Refused('BAD_WHERE', '%s column %r is not in the header (%s)' % (stage, c, ', '.join(head)))
        i = head.index(c)
        data = [x for x in data if x[i] == v]
    return data


def tsv_v2(L, spec, op, col, value):
    """the v2 TSV path: comment lines, a dropped row, where, melt, long where, then the op"""
    if spec.get('skip_comment'):
        L = [l for l in L if not l.startswith('#')]
    if not L:
        raise Refused('NO_HEADER', 'empty file: a TSV needs a header line')
    head, data = L[0].split('\t'), []
    if dups(head):
        raise Refused('DUP_HEADER', 'the header names %s more than once: the source columns are ambiguous' % ', '.join(repr(h) for h in dups(head)))
    for n, l in enumerate(L[1:], 2):
        if l == '':
            raise Refused('BAD_ROW', 'data line %d is blank' % n)
        x = l.split('\t')
        if len(x) != len(head):
            raise Refused('BAD_ROW', 'data line %d has %d fields, the header %d' % (n, len(x), len(head)))
        data.append(x)
    if 'drop_row' in spec:
        k = len(data)
        data = [x for x in data if x[0] != spec['drop_row']]
        if len(data) == k:
            raise Refused('NO_DROP', 'no data row starts with %r' % spec['drop_row'])
    data = filt(head, data, spec.get('where', []), '--where')
    if 'melt_prefix' in spec:
        P = spec['melt_prefix']
        sufs = [h[len(P):] for h in head if h.startswith(P) and len(h) > len(P)]
        if not sufs:
            raise Refused('NO_MELT', 'no header column starts with %r (%s)' % (P, ', '.join(head)))
        others = []
        for h in head:
            if h.startswith(P):
                continue
            for s in sufs:
                if h.endswith('_' + s) and h[:-len(s) - 1] and h[:-len(s) - 1] not in others:
                    others.append(h[:-len(s) - 1])
        lh = ['suffix', P[:-1] if P.endswith('_') else P] + others
        if dups(lh):
            raise Refused('DUP_HEADER', 'the melted header names %s more than once (%s)' % (', '.join(repr(h) for h in dups(lh)), ', '.join(lh)))
        ld = []
        for x in data:
            for s in sufs:
                ld.append([s, x[head.index(P + s)]] + [x[head.index(nm + '_' + s)] if (nm + '_' + s) in head else '' for nm in others])
        head, data = lh, filt(lh, ld, spec.get('long_where', []), '--long-where')
    if op == 'count_rows':
        return len(data), None
    if head.count(col) > 1:
        raise Refused('DUP_COLUMN', 'column %r appears %d times in the header' % (col, head.count(col)))
    if col not in head:
        raise Refused('NO_COLUMN', 'no column %r in the header (%s)' % (col, ', '.join(head)))
    i = head.index(col)
    cells = [(n, x[i]) for n, x in enumerate(data, 2)]
    if op == 'count_eq':
        return len(cells), sum(1 for n, c in cells if c == value)
    if op == 'count_ge':
        thr = Decimal(value.strip())
        return len(cells), sum(1 for n, c in cells if exact_number(c, n) >= thr)
    nums = [tsv_number(c, n) for n, c in cells]
    return len(cells), nums


def column_values(text, form, op, col, value, spec=None):
    """(rows, matches or numbers) from the input text"""
    L = split_lines(text)
    if form == 'tsv' and spec is not None and (op == 'count_ge' or any(k in spec for k in NEWKEYS)):
        return tsv_v2(L, spec, op, col, value)
    if form == 'tsv':
        if not L:
            raise Refused('NO_HEADER', 'empty file: a TSV needs a header line')
        head = L[0].split('\t')
        for n, l in enumerate(L[1:], 2):
            if l == '':
                raise Refused('BAD_ROW', 'line %d is blank' % n)
        if op == 'count_rows':
            return len(L) - 1, None
        if head.count(col) > 1:
            raise Refused('DUP_COLUMN', 'column %r appears %d times in the header' % (col, head.count(col)))
        if col not in head:
            raise Refused('NO_COLUMN', 'no column %r in the header (%s)' % (col, ', '.join(head)))
        i, cells = head.index(col), []
        for n, l in enumerate(L[1:], 2):
            x = l.split('\t')
            if len(x) != len(head):
                raise Refused('BAD_ROW', 'line %d has %d fields, the header %d' % (n, len(x), len(head)))
            cells.append((n, x[i]))
        if op == 'count_eq':
            return len(cells), sum(1 for n, c in cells if c == value)
        return len(cells), [tsv_number(c, n) for n, c in cells]
    rows = []
    for n, l in enumerate(L, 1):
        try:
            obj = json.loads(l) if l.strip() else None
        except ValueError:
            obj = None
        if not isinstance(obj, dict):
            raise Refused('BAD_ROW', 'line %d is not one JSON object' % n)
        rows.append((n, obj))
    if op == 'count_rows':
        return len(rows), None
    if op == 'count_eq':
        return len(rows), sum(1 for n, r in rows if col in r and (
            r[col] == value if isinstance(r[col], str) else json.dumps(r[col]) == value))
    return len(rows), [json_number(r, col, n) for n, r in rows]


def compute(spec, data):
    op = spec['op']
    rows, got = column_values(data.decode('utf-8', errors='replace'), spec['format'], op, spec.get('column'), spec.get('value'), spec)
    if op == 'count_rows':
        return fmt(rows)
    if op in ('count_eq', 'count_ge'):
        return fmt(got)
    if op == 'sum':
        return fmt(sum(got))
    if not got:
        raise Refused('EMPTY', '%s of no rows' % op)
    if op == 'mean':
        return fmt(sum(got) / len(got))
    return fmt(min(got) if op == 'min' else max(got))


def spec_of(a):
    if a.op not in OPS:
        raise Usage('--op is one of %s, not %r' % (' '.join(OPS), a.op))
    if a.op == 'count_rows' and (a.column is not None or a.value is not None):
        raise Usage('count_rows takes no --column or --value')
    if a.op != 'count_rows' and a.column is None:
        raise Usage('%s needs --column' % a.op)
    if (a.op in ('count_eq', 'count_ge')) != (a.value is not None):
        raise Usage('--value goes with count_eq and count_ge only, and they need it')
    if a.long_where and not a.melt_prefix:
        raise Usage('--long-where needs --melt-prefix')
    form = a.format or ('tsv' if a.input.endswith('.tsv') else 'jsonl' if a.input.endswith('.jsonl') else None)
    if form not in ('tsv', 'jsonl'):
        raise Refused('BAD_FORMAT', '%s: not .tsv or .jsonl; pass --format tsv or --format jsonl' % a.input)
    spec = {'op': a.op, 'format': form}
    if a.column is not None:
        spec['column'] = a.column
    if a.value is not None:
        spec['value'] = a.value
    if a.op == 'count_ge':
        try:
            ok = math.isfinite(float(a.value)) and Decimal(a.value.strip()).is_finite()
        except (ValueError, InvalidOperation):
            ok = False
        if not ok:
            raise Refused('BAD_VALUE', 'count_ge --value %r is not a finite number' % a.value)
    def pairs(ws, flag):
        out = []
        for w in ws or []:
            c, eq, v = w.partition('=')
            if not eq or not c:
                raise Refused('BAD_WHERE', '%s %r is not C=V' % (flag, w))
            out.append([c, v])
        return out
    if a.skip_comment:
        spec['skip_comment'] = True
    if a.drop_row is not None:
        spec['drop_row'] = a.drop_row
    if a.where:
        spec['where'] = pairs(a.where, '--where')
    if a.melt_prefix is not None:
        spec['melt_prefix'] = a.melt_prefix
    if a.long_where:
        spec['long_where'] = pairs(a.long_where, '--long-where')
    if form != 'tsv' and a.op == 'count_ge':
        raise Refused('FILTER_FORMAT', 'count_ge reads TSV only (v2 crashed on JSONL)')
    if form != 'tsv' and any(k in spec for k in NEWKEYS):
        raise Refused('FILTER_FORMAT', '--skip-comment, --drop-row, --where, --melt-prefix and --long-where read TSV only')
    return spec


def read_receipt(path):
    with open(path, encoding='utf-8') as f:
        L = split_lines(f.read())
    if not L or L[0].split('\t') != HEADER:
        raise Refused('BAD_RECEIPT', '%s: header is not %s' % (path, ' '.join(HEADER)))
    return L[1:]


def cmd_add(a):
    if not NAME_RX.fullmatch(a.name or ''):
        raise Refused('BAD_NAME', '%r: 1 to 80 of A-Z a-z 0-9 _ . : -' % a.name)
    spec = spec_of(a)
    inp = os.path.normpath(os.path.abspath(a.input))
    if '\t' in inp or '\n' in inp:
        raise Refused('BAD_INPUT', 'a tab or newline in the input path')
    if not os.path.isfile(inp):
        raise Refused('NO_INPUT', 'no file %s' % inp)
    with open(inp, 'rb') as f:
        data = f.read()
    value = compute(spec, data)
    rec = os.path.normpath(os.path.abspath(a.receipt))
    if os.path.exists(rec):
        read_receipt(rec)
    fd = os.open(rec, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    with os.fdopen(fd, 'a', encoding='utf-8') as out:
        fcntl.flock(out.fileno(), fcntl.LOCK_EX)
        with open(rec, encoding='utf-8') as f:
            have = f.read()
        if have:
            names = [l.split('\t')[0] for l in read_receipt(rec)]
            if a.name in names:
                raise Refused('DUP_NAME', '%s already names a line in %s' % (a.name, rec))
        fields = [a.name, value, json.dumps(spec, separators=(',', ':'), sort_keys=False), inp, sha16_bytes(data), utc_now()]
        line = '\t'.join(fields + [seal(fields)]) + '\n'
        out.write(('' if have else '\t'.join(HEADER) + '\n') + line)
    print('RECEIPT LINE %s = %s (%s) %s %s %s -> %s' % (a.name, value, fields[2], inp, fields[4], fields[5], rec))
    return 0


def check_line(l, seen):
    x = l.split('\t')
    if len(x) != len(HEADER):
        raise Refused('BAD_LINE', '%d fields, not %d' % (len(x), len(HEADER)))
    name, value, op, inp, sha, utc, sl = x
    if name in seen:
        raise Refused('DUP_NAME', 'name already on an earlier line')
    seen.add(name)
    if sl not in [seal(x[:6], tg) for tg in TAGS]:
        raise Refused('NOT_FROM_TOOL', 'seal does not match the line: typed or edited by hand')
    try:
        spec = json.loads(op)
    except ValueError:
        raise Refused('BAD_LINE', 'operation is not JSON')
    if not os.path.isfile(inp):
        raise Refused('NO_INPUT', 'no file %s' % inp)
    with open(inp, 'rb') as f:
        data = f.read()
    if sha16_bytes(data) != sha:
        raise Refused('SHA_CHANGED', 'input %s sha16 now %s, receipt %s' % (inp, sha16_bytes(data), sha))
    now = compute(spec, data)
    if now != value:
        raise Refused('VALUE', 'receipt %s, recomputed %s' % (value, now))
    return name, value


def cmd_check(a):
    rec = os.path.normpath(os.path.abspath(a.receipt))
    if not os.path.isfile(rec):
        print('RECEIPT CHECK FAIL NO_RECEIPT %s' % rec)
        return 3
    try:
        L = read_receipt(rec)
    except Refused as e:
        print('RECEIPT CHECK FAIL %s %s' % (e.word, e.why))
        return 3
    if not L:
        print('RECEIPT CHECK FAIL EMPTY %s has no lines' % rec)
        return 3
    bad, seen = 0, set()
    for n, l in enumerate(L, 2):
        try:
            name, value = check_line(l, seen)
            print('OK %s %s' % (name, value))
        except Refused as e:
            bad += 1
            nm = l.split('\t')[0]
            print('FAIL %s %s: %s' % (nm if e.word not in ('BAD_LINE',) else 'line %d' % n, e.word, e.why))
        except (OSError, ValueError, KeyError, TypeError) as e:
            bad += 1
            print('FAIL line %d ERROR: %s' % (n, e))
    if bad:
        print('RECEIPT CHECK FAIL %d of %d lines %s' % (bad, len(L), rec))
        return 3
    print('RECEIPT CHECK PASS %d lines %s' % (len(L), rec))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog='receipt_num_v3.py')
    sub = ap.add_subparsers(dest='cmd')
    p = sub.add_parser('add')
    p.add_argument('--receipt', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--op', required=True)
    p.add_argument('--input', required=True)
    p.add_argument('--column')
    p.add_argument('--value')
    p.add_argument('--format')
    p.add_argument('--skip-comment', action='store_true')
    p.add_argument('--drop-row')
    p.add_argument('--where', action='append')
    p.add_argument('--melt-prefix')
    p.add_argument('--long-where', action='append')
    c = sub.add_parser('check')
    c.add_argument('--receipt', required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'add':
            return cmd_add(a)
        if a.cmd == 'check':
            return cmd_check(a)
        raise Usage('add or check')
    except Usage as e:
        print('RECEIPT_NUM USAGE: %s' % e)
        return 2
    except Refused as e:
        print('REFUSED %s: %s' % (e.word, e.why))
        return 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
