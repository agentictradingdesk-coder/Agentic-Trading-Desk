#!/usr/bin/env python3
"""flowx_accept_v1.py (LAYERS, 21 Oct 2026; LAB1 RULING 20:37:20Z (a), 20:37:15Z (2)): a FLOWX day refused by its raw check is let through
ONLY when the refusal is wholly Tardis-missing trades, in LAB1's words:
  R1 every 'a ...', 'b ...', 'c ...' row has differ 0;
  R2 every other non-equal row is 'ed4 added not_in', 'ed4 added gap', 'ed4 unknown a' or 'ed4 unknown c' (no other kind of row may
     differ or name minutes);
  R2b (LAB1 20:55:25Z MUST) every minute end j < 1440 named in a coin's 'ed4 added not_in' / 'ed4 added gap' rows is among that coin's
     unknown minutes (a or c) OR one of its COMPARED minutes (LAB1 21:02:23Z: equal by R1, the value did not move; compared = not in
     the coin's unknown or lost minutes of check a, and the coin's a rows have year_missing 0 so every other minute was compared);
     an added minute neither unknown nor compared refuses; j = 1440 (the minute (23:59, 24:00], prod_FLOWX_v1 _minute_text line 1995) is the NEXT
     day's minute end 0 (D's check holds j 0..1439): it is named in the counts (next_day_minutes), never matched in D;
  R3 'hours a c' differs only in hours holding those minutes: each differing hour holds an unknown minute (a or c) of some coin, the hour
     being the minute end j // 60 (prod_FLOWX_v1 raw_checks line 2059, minute end j: 0 = 00:00 of D);
  R4 the refused text is the one the job wrote (its sha16 is what ACCEPT_RAW.json names; addon_day edit 31 checks it byte for byte).
Unknown minutes stay UNKNOWN in FLOWX (never filled); this tool only names the day in <tmp>/ACCEPT_RAW.json:
  {"<D>:FLOWX": {"sha16": <sha256[:16] of the refused RAWCHECK text>, "why": <the ruling, the counts>}}
the old file kept as a twin (.pre_LAYERS_<UTC>), the new one written through a temp file and one rename; an entry already there with
another sha16 is never changed (STOP, rc 2). Nothing else is written; nothing deleted.
  python3 -B flowx_accept_v1.py check <RAWCHECK.tsv>                       -> the verdict and counts (rc 0 accept, 3 refuse)
  python3 -B flowx_accept_v1.py accept --x1 <X1 root> --tmp <tmp_split> --day D   (reads <x1>/_failed/<D>/FLOWX/RAWCHECK_X1_<D>_FLOWX.tsv)"""
import argparse, datetime, hashlib, json, os, shutil, sys

ALLOWED = ('ed4 added not_in', 'ed4 added gap', 'ed4 unknown a', 'ed4 unknown c')
RULING = 'LAB1 20:37:20Z (a): refused wholly by Tardis-missing trades; the unknown minutes stay UNKNOWN'


def _int(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return 0


def _minutes(txt):
    out = []
    for p in (txt or '').replace('|', ',').split(','):
        p = p.split('=', 1)[0].strip()
        if p.lstrip('-').isdigit():
            out.append(int(p))
    return out


def verdict(text):
    """-> (ok, reasons, counts) for a FLOWX RAWCHECK text"""
    lines = [l.split('\t') for l in text.splitlines() if l]
    if not lines or lines[0][:5] != ['check', 'coin', 'compared', 'equal', 'differ']:
        return False, ['not a FLOWX RAWCHECK header'], {}
    bad, unk_hours, unk_n, hours_row = [], set(), 0, None
    unk_by, add_by, nxt = {}, {}, 0                      # R2b: coin -> unknown minutes; coin -> added minutes
    lost_a, amiss = {}, {}                               # R2b: coin -> check a's lost minutes; coin -> a rows' year_missing
    for r in lines[1:]:
        r = r + [''] * (10 - len(r))
        chk, coin, comp, eq, dif = r[0], r[1], _int(r[2]), _int(r[3]), _int(r[4])
        if chk == 'hours a c':
            hours_row = r; continue
        if chk.split(' ', 1)[0] == 'a':
            amiss[coin] = amiss.get(coin, 0) + _int(r[5])
        if chk.split(' ', 1)[0] in ('a', 'b', 'c'):
            if dif != 0:
                bad.append('R1 %s %s differ %d' % (chk, coin, dif))
            continue
        if chk in ALLOWED:
            if chk in ('ed4 unknown a', 'ed4 unknown c'):
                ms = _minutes(r[7]); unk_n += len(ms); unk_hours |= {m // 60 for m in ms}; unk_by.setdefault(coin, set()).update(ms)
                if chk == 'ed4 unknown a':
                    lost_a.setdefault(coin, set()).update(_minutes(r[8]))
            else:
                add_by.setdefault(coin, set()).update(_minutes(r[7]))
            continue
        if dif != 0 or comp != eq or r[7]:
            bad.append('R2 %s %s: a row of another kind differs' % (chk, coin))
    for coin in sorted(add_by):                          # R2b
        nxt += sum(1 for m in add_by[coin] if m >= 1440)
        compared = lambda m: m not in lost_a.get(coin, set()) and amiss.get(coin, 1) == 0   # LAB1 21:02:23Z
        out_ = sorted(m for m in add_by[coin] if m < 1440 and m not in unk_by.get(coin, set()) and not compared(m))
        if out_:
            bad.append('R2b %s added rows at minutes %s neither unknown nor compared' % (coin, out_[:8]))
    dh = []
    if hours_row is not None and _int(hours_row[4]) > 0:
        dh = sorted(_minutes(hours_row[7]))
        if len(dh) != _int(hours_row[4]):
            bad.append('R3 hours row names %d hours, differ %d' % (len(dh), _int(hours_row[4])))
        out = [h for h in dh if h not in unk_hours]
        if out:
            bad.append('R3 hours %s differ with no unknown minute' % out)
    return not bad, bad, dict(unknown_minutes=unk_n, hours_differ=dh, hours_with_unknown=sorted(unk_hours), next_day_minutes=nxt)


def sha16(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def accept(x1, tmp, D):
    rp = os.path.join(x1, '_failed', str(D), 'FLOWX', 'RAWCHECK_X1_%s_FLOWX.tsv' % D)
    text = open(rp, encoding='utf-8').read()
    ok, bad, n = verdict(text)
    if not ok:
        print('REFUSE %s FLOWX: %s' % (D, '; '.join(bad)[:600])); return 3
    h = sha16(text); key = '%s:FLOWX' % D
    p = os.path.join(tmp, 'ACCEPT_RAW.json')
    cur = json.load(open(p)) if os.path.isfile(p) else {}
    if key in cur:
        if cur[key].get('sha16') == h:
            print('KEPT %s FLOWX: already accepted, sha16 %s' % (D, h)); return 0
        print('STOP %s FLOWX: ACCEPT_RAW.json names sha16 %s, the refused text is %s: never changed' % (D, cur[key].get('sha16'), h)); return 2
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    if os.path.isfile(p):
        shutil.copy2(p, p + '.pre_LAYERS_' + stamp)
    cur[key] = {'sha16': h, 'why': '%s; unknown minutes %d; hours differ %s (each holds one); added rows at 24:00 (next day minute 0) %d; LAYERS flowx_accept_v1 %s'
                % (RULING, n['unknown_minutes'], n['hours_differ'], n['next_day_minutes'], stamp)}
    t = p + '.tmp_%d' % os.getpid()
    with open(t, 'x') as f:
        json.dump(cur, f, indent=1, sort_keys=True)
    os.replace(t, p)
    print('ACCEPT %s FLOWX: sha16 %s, unknown minutes %d, hours differ %s, at 24:00 %d' % (D, h, n['unknown_minutes'], n['hours_differ'], n['next_day_minutes'])); return 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=('check', 'accept')); ap.add_argument('path', nargs='?')
    ap.add_argument('--x1'); ap.add_argument('--tmp'); ap.add_argument('--day')
    a = ap.parse_args()
    if a.cmd == 'check':
        ok, bad, n = verdict(open(a.path, encoding='utf-8').read())
        print(('ACCEPT' if ok else 'REFUSE'), n, '; '.join(bad)[:600]); return 0 if ok else 3
    return accept(a.x1, a.tmp, a.day)


if __name__ == '__main__':
    sys.exit(main())
