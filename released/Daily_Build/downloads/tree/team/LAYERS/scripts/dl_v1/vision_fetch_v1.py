#!/usr/bin/env python3
"""vision_fetch_v1.py (LAYERS, 20 Oct 2026, PAPER F258, kanban 6.5; the owner 08:43 Berlin: YES for the downloads 20 Jul to 19 Oct, 08:56: on
SEAGATE8). Binance's public DAILY files of USD-M futures from data.binance.vision, for the coin-days a NEED list names (job 147312's
NEED_G.tsv for aggTrades, NEED_M.tsv for metrics):
  <base>/data/futures/um/daily/<kind>/<SYM>/<SYM>-<kind>-<YYYY-MM-DD>.zip and its .CHECKSUM ('<sha256>  <name>')
  -> <out>/<SYM>-<kind>-<YYYY-MM-DD>.zip (+ .CHECKSUM): the names the readers take (prod_reader_agg_trades_v2 daily_path; POSX metrics).
RULES (as metrics_um_fetch_v2, ARCH): a zip already in <out> is SKIPPED (never written over); else the CHECKSUM first, then the zip into
<name>.part_vf (opened 'xb'), its sha256 checked against the CHECKSUM, then renamed into place; a mismatch keeps the bytes as
<name>.bad_vf_<utc>, nothing placed; HTTP 404 is MISSING (not published or not listed), named; any other failure is ERROR, named.
One record row a file (kind, symbol, day, url, http, bytes, sha256, path, utc, note) in --record (opened 'x'), flushed row by row.
Transfers go through curl (CURL_HOME's .curlrc sets the rate limit); VF_FAKE_DIR=<dir> serves URLs from <dir>/<url path> (the units).
The symbol is read from the NEED row's path (its basename <SYM>-<kind>-<D>.zip), never rebuilt from the coin.
v1.1 (EDGE1 07:43:22Z, PASS WITH 2): (1) a blocked host (403, 429, ...) refuses every later request too: after STREAK (5) failures in a
row that are not 404 the job ends, named (a STOP record row), rc 7 (as the Seller pull); a placed, skipped or MISSING file resets the count.
(2) a 0-byte file at the target is named before any fetch (EMPTY, left as is, nothing asked for it).
Usage: vision_fetch_v1.py --need NEED.tsv --kind aggTrades|metrics --out DIR --record FILE [--days YYYYMMDD:YYYYMMDD] [--base URL]
Exit 0 every file placed, skipped or MISSING; 3 a mismatch, an EMPTY target or an error left (the rest done); 7 stopped by the streak;
2 a usage fault."""
import argparse, csv, datetime, hashlib, os, re, shutil, subprocess, sys

BASE = 'https://data.binance.vision'
KINDS = ('aggTrades', 'metrics')
STREAK = 5
NAME = re.compile(r'^([A-Z0-9]+)-(aggTrades|metrics)-(\d{4})-(\d{2})-(\d{2})\.zip$')


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def get(url, dest=None):
    """(http code, bytes or None): to dest (a new file) when given, else the body"""
    fake = os.environ.get('VF_FAKE_DIR')
    if fake:
        p = os.path.join(fake, url.split('://', 1)[-1].split('/', 1)[-1])
        if not os.path.isfile(p):
            return 404, None
        b = open(p, 'rb').read()
        if dest:
            with open(dest, 'xb') as f:
                f.write(b)
            return 200, None
        return 200, b
    if dest:
        with open(dest, 'xb'):
            pass
        r = subprocess.run(['curl', '-sS', '-L', '--max-time', '600', '-o', dest, '-w', '%{http_code}', url], capture_output=True, text=True)
        try:
            return int(r.stdout.strip() or 0), None
        except ValueError:
            return 0, None
    r = subprocess.run(['curl', '-sS', '-L', '--max-time', '120', '-w', '\n%{http_code}', url], capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    try:
        return int(code.strip() or 0), body
    except ValueError:
        return 0, None


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def wanted(need, kind, days):
    """sorted unique [(D, SYM)] of the NEED rows inside days"""
    out = set()
    for r in csv.DictReader((l for l in open(need) if not l.startswith('#')), delimiter='\t'):
        m = NAME.match(os.path.basename(r.get('path') or ''))
        if not m:
            raise SystemExit('USAGE a NEED row whose path is not <SYM>-<kind>-<YYYY-MM-DD>.zip: %r' % (r.get('path'),))
        sym, k, D = m.group(1), m.group(2), m.group(3) + m.group(4) + m.group(5)
        if k != kind or D != r.get('day'):
            raise SystemExit('USAGE row kind %s day %s does not match --kind %s or its day column %s' % (k, D, kind, r.get('day')))
        if days and not (days[0] <= D <= days[1]):
            continue
        out.add((D, sym))
    return sorted(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--need', required=True); ap.add_argument('--kind', required=True, choices=KINDS)
    ap.add_argument('--out', required=True); ap.add_argument('--record', required=True)
    ap.add_argument('--days', default=''); ap.add_argument('--base', default=BASE)
    a = ap.parse_args(argv)
    days = None
    if a.days:
        x = a.days.split(':')
        if len(x) != 2 or not all(len(s) == 8 and s.isdigit() for s in x) or x[1] < x[0]:
            print('USAGE --days YYYYMMDD:YYYYMMDD'); return 2
        days = (x[0], x[1])
    try:
        W = wanted(a.need, a.kind, days)
    except SystemExit as e:
        print(e); return 2
    if os.path.exists(a.record):
        print('USAGE the record %s exists (never written over)' % a.record); return 2
    os.makedirs(a.out, exist_ok=True)
    rec = open(a.record, 'x')
    rec.write('kind\tsymbol\tday\turl\thttp\tbytes\tsha256\tpath\tutc\tnote\n'); rec.flush()
    n = collections_counter()
    bad = 0; streak = 0; stopped = False
    for D, sym in W:
        if streak >= STREAK:
            stopped = True
            rec.write('\t'.join(str(v) for v in (a.kind, sym, D, '', '', 0, '', '', utc(), 'STOP: %d failures in a row that are not 404 (a blocked host?): the rest not asked; rerun later' % streak)) + '\n'); rec.flush()
            break
        name = '%s-%s-%s-%s-%s.zip' % (sym, a.kind, D[:4], D[4:6], D[6:])
        url = '%s/data/futures/um/daily/%s/%s/%s' % (a.base.rstrip('/'), a.kind, sym, name)
        dst = os.path.join(a.out, name)
        row = lambda http, nb, sh, path, note: (rec.write('\t'.join(str(v) for v in (a.kind, sym, D, url, http, nb, sh, path, utc(), note)) + '\n'), rec.flush())
        if os.path.exists(dst) and os.path.getsize(dst) > 0:
            n['SKIP'] += 1; streak = 0; row('EXISTS', os.path.getsize(dst), '', dst, 'skipped: the file exists'); continue
        if os.path.exists(dst):
            n['EMPTY'] += 1; bad += 1; row('EXISTS', 0, '', dst, 'EMPTY: a 0-byte file at the target: left as is, nothing asked (set it aside by hand, then rerun)'); continue
        code, body = get(url + '.CHECKSUM')
        if code == 404:
            n['MISSING'] += 1; streak = 0; row(404, 0, '', '', 'MISSING: no CHECKSUM (not published or not listed)'); continue
        if code != 200 or not body:
            n['ERROR'] += 1; bad += 1; streak += 1; row(code, 0, '', '', 'ERROR: the CHECKSUM did not come'); continue
        want = body.decode('ascii', 'replace').split()[0].lower() if body.split() else ''
        if not re.fullmatch(r'[0-9a-f]{64}', want):
            n['ERROR'] += 1; bad += 1; row(code, 0, '', '', 'ERROR: the CHECKSUM is not a sha256'); continue
        part = dst + '.part_vf'
        if os.path.exists(part):
            os.rename(part, part + '.old_' + utc().replace(':', ''))
        code, _ = get(url, part)
        if code == 404:
            os.path.exists(part) and os.rename(part, part + '.http404'); n['MISSING'] += 1; streak = 0; row(404, 0, '', '', 'MISSING: the zip (its CHECKSUM was there)'); continue
        if code != 200:
            os.path.exists(part) and os.rename(part, part + '.http%d' % code); n['ERROR'] += 1; bad += 1; streak += 1; row(code, 0, '', '', 'ERROR: the zip did not come'); continue
        got = sha256(part)
        if got != want:
            badp = dst + '.bad_vf_' + utc().replace(':', '')
            os.rename(part, badp); n['BAD'] += 1; bad += 1
            row(code, os.path.getsize(badp), got, badp, 'MISMATCH: sha256 %s, CHECKSUM %s; kept aside, nothing placed' % (got, want)); continue
        if os.path.exists(dst):
            os.rename(part, part + '.raced'); n['ERROR'] += 1; bad += 1; row(code, 0, got, '', 'ERROR: the target appeared meanwhile; nothing written over'); continue
        os.rename(part, dst)
        ck = dst + '.CHECKSUM'
        if not os.path.exists(ck):
            with open(ck, 'xb') as f:
                f.write(body)
        n['OK'] += 1; streak = 0; row(code, os.path.getsize(dst), got, dst, 'placed')
    rec.close()
    if not stopped and streak >= STREAK and len(W):
        stopped = True                                    # the last files made the streak: named all the same
        rec = open(a.record, 'a'); rec.write('\t'.join(str(v) for v in (a.kind, '', '', '', '', 0, '', '', utc(), 'STOP: %d failures in a row that are not 404 at the end' % streak)) + '\n'); rec.close()
    print('VISION %s: %d asked, OK %d, SKIP %d, MISSING %d, EMPTY %d, BAD %d, ERROR %d%s' % (a.kind, len(W), n['OK'], n['SKIP'], n['MISSING'], n['EMPTY'], n['BAD'], n['ERROR'],
          '; STOPPED after %d failures in a row that are not 404 (a blocked host?): rerun later' % streak if stopped else ''), flush=True)
    return 7 if stopped else 3 if bad else 0


def collections_counter():
    import collections
    return collections.Counter()


if __name__ == '__main__':
    sys.exit(main())
