#!/usr/bin/env python3
"""opening_picks_v1.py (UI, 21 Oct 2026; kanban 6.2, LAB1 ruling 12:12:14Z Q3: "opening picks: the old default picks mapped to their new
codes (old_names), the first 2 of a unit only where none existed: features stay").

THE QUESTION: which codes does the Day tab open with when the address names none? Today's rule (V1.50 RIDER 2, the contract
dayops1_20260821/out/UI_NUMBERS_INTERFACE_V1.md, its '- ON OPENING' line): "each of LIQ_USD, FLOW_USD, OI_USD, FUNDING, PCT_RET, BPS and
SHARE shows the first two names of the catalogue's order for the coin picked" (u2_read l0b_day_defaults: rows of that scale_group in the
catalogue's order, a name holding '.' or with variant_of skipped, the first n the coin's view holds).
HOW: read the rider line (groups, n) and the old catalogue's order ONCE, here, and write every candidate of each group in that order with
its METRICS code (<producer>.<name>, checked in METRICS) to a TSV the Day tab reads; the page never opens the old catalogue. The page takes
the first n candidates of a group the day holds for the coin; a group with none takes the first n METRICS codes of the group's FALLBACK
unit (the unit most of its candidates carry) that the day holds.
OUTPUT TSV columns: kind (PICK | FALLBACK | N), group, rank, old_id, code, unit, short; a '#' line names every input with its sha16.
Run: python3 -B opening_picks_v1.py --contract <UI_NUMBERS_INTERFACE_V1.md> --old-cat <L0B_METRIC_CATALOGUE_V3.tsv> --metrics <METRICS_V1.tsv> --out DAYTAB_OPENING_PICKS_V1.tsv"""
import argparse, collections, csv, hashlib, io, os, re, sys

WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def tsv(p):
    csv.field_size_limit(10 ** 9)
    with open(p, newline='') as f:
        return list(csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'))


def rider(contract):
    with open(contract) as f:
        for i, ln in enumerate(f, 1):
            if ln.startswith('- ON OPENING'):
                m = re.search(r'each of (.+?) shows the first (\w+) names', ln)
                if not m or m.group(2).lower() not in WORDNUM:
                    raise SystemExit('the ON OPENING line %d does not read as "each of <groups> shows the first <n> names": refused' % i)
                return [g.strip() for g in re.split(r',| and ', m.group(1)) if g.strip()], WORDNUM[m.group(2).lower()], i
    raise SystemExit('%s holds no "- ON OPENING" line: refused' % contract)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--contract', required=True)
    ap.add_argument('--old-cat', required=True)
    ap.add_argument('--metrics', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    groups, n, line = rider(a.contract)
    old = tsv(a.old_cat)
    met = {r['code']: r for r in tsv(a.metrics)}
    rows = []
    for g in groups:
        k, units = 0, collections.Counter()
        for r in old:
            if (r.get('scale_group') or '') != g or '.' in r['name'] or r.get('variant_of'):
                continue
            code = '%s.%s' % (r['producer'], r['name'])
            m = met.get(code)
            if m is None:
                rows.append(['PICK', g, str(k + 1), '%s:%s' % (r['producer'], r['name']), '-', '-', 'NOT_IN_METRICS'])
            else:
                rows.append(['PICK', g, str(k + 1), '%s:%s' % (r['producer'], r['name']), code, m['unit'], m['short']])
                units[m['unit']] += 1
            k += 1
        if not units:
            raise SystemExit('group %s: no candidate maps to a METRICS code: refused (no fallback unit can be named)' % g)
        rows.append(['FALLBACK', g, '-', '-', '-', units.most_common(1)[0][0], 'the unit most of its %d candidates carry' % sum(units.values())])
    rows.append(['N', '-', '-', '-', '-', '-', str(n)])
    buf = io.StringIO()
    buf.write('# DAYTAB_OPENING_PICKS (opening_picks_v1.py %s): RIDER 2 line %d of %s %s (groups %s, n %d); old catalogue %s %s; METRICS %s %s\n'
              % (sha16(os.path.abspath(__file__)), line, os.path.basename(a.contract), sha16(a.contract), ', '.join(groups), n,
                 os.path.basename(a.old_cat), sha16(a.old_cat), os.path.basename(a.metrics), sha16(a.metrics)))
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['kind', 'group', 'rank', 'old_id', 'code', 'unit', 'short'])
    w.writerows(rows)
    data = buf.getvalue().encode()
    with open(a.out + '.tmp', 'wb') as f:
        f.write(data)
    os.replace(a.out + '.tmp', a.out)
    miss = sum(1 for r in rows if r[0] == 'PICK' and r[4] == '-')
    print('OPENING PICKS %s %s: %d groups, %d candidates (%d not in METRICS), n %d' % (
        a.out, hashlib.sha256(data).hexdigest()[:16], len(groups), sum(1 for r in rows if r[0] == 'PICK'), miss, n), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
