#!/usr/bin/env python3
"""day_page_probe_v1.py (UI, 21 Oct 2026; kanban 6.2 steps 2 and 4): ask a UI2 page's API on the Mac and time it, the same way for
the old text Day page and the new lab_days Day page, so the two are measured on the same day and coin.

  --base     the server (default http://127.0.0.1:8762)
  --path     the API path (default /api/day/)
  --day, --coin, --extra 'k=v&k=v'   the query; --day PICK chooses the newest day of the page's own sealed list that is <= --max-day
             and whose lab_days folder holds the part --need-part (default BASE), so both pages can answer it
  --times N  N requests in a row: the first is the cold one for this process' cache state (said, never assumed), the rest warm
  --out DIR  writes <tag>_<day>_<coin>.json (the FIRST answer, as served) and appends one row a request to PROBE_TIMES.tsv:
             utc, tag, url, try, wall_s, server_ms (the payload's own _ms), bytes, mode, series (len of 'series'), card (its word)
Nothing is computed from the values; nothing is written anywhere but --out. READ-ONLY. PAPER F258."""
import argparse, json, os, sys, time, urllib.parse, urllib.request


def get(url, timeout):
    t0 = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as r:
        body = r.read()
    return time.perf_counter() - t0, body


def pick_day(base, path, coin, max_day, lab_days, need_part, timeout):
    wall, body = get('%s%s?%s' % (base, path, urllib.parse.urlencode({'coin': coin})), timeout)
    p = json.loads(body)
    days = (p.get('days') or {}).get('v') or []
    names = sorted({d['day'] if isinstance(d, dict) else str(d) for d in days})
    ok = [d for d in names if d <= max_day and os.path.isdir(os.path.join(lab_days, 'day=%s' % d, need_part))]
    print('PICK: the page lists %d sealed days (%s .. %s); %d of them <= %s hold lab_days %s; first answer %.2f s'
          % (len(names), names[0] if names else '-', names[-1] if names else '-', len(ok), max_day, need_part, wall), flush=True)
    if not ok:
        raise SystemExit('PICK: no day both pages can answer: refused')
    return ok[-1]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='http://127.0.0.1:8762')
    ap.add_argument('--path', default='/api/day/')
    ap.add_argument('--day', required=True)
    ap.add_argument('--coin', default='BTC')
    ap.add_argument('--extra', default='')
    ap.add_argument('--max-day', default='20260719')
    ap.add_argument('--lab-days', default='${HOME_DIR}/volat_store/lab_days')
    ap.add_argument('--need-part', default='BASE')
    ap.add_argument('--times', type=int, default=2)
    ap.add_argument('--timeout', type=float, default=600)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    day = a.day
    if day == 'PICK':
        day = pick_day(a.base, a.path, a.coin, a.max_day, a.lab_days, a.need_part, a.timeout)
    q = {'day': day, 'coin': a.coin}
    q.update(dict(urllib.parse.parse_qsl(a.extra)))
    url = '%s%s?%s' % (a.base, a.path, urllib.parse.urlencode(q))
    tsv = os.path.join(a.out, 'PROBE_TIMES.tsv')
    new = not os.path.exists(tsv)
    with open(tsv, 'a') as f:
        if new:
            f.write('utc\ttag\turl\ttry\twall_s\tserver_ms\tbytes\tmode\tseries\tcard\n')
        for k in range(a.times):
            wall, body = get(url, a.timeout)
            p = json.loads(body)
            if k == 0:
                jp = os.path.join(a.out, '%s_%s_%s.json' % (a.tag, day, a.coin))
                with open(jp + '.tmp', 'wb') as g:
                    g.write(body)
                os.replace(jp + '.tmp', jp)
            card = p.get('card') or {}
            row = [time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), a.tag, url, str(k + 1), '%.3f' % wall,
                   str(p.get('_ms', '')), str(len(body)), str(p.get('mode', '')), str(len(p.get('series') or [])),
                   str(card.get('word', '') if isinstance(card, dict) else '')]
            f.write('\t'.join(row) + '\n'); f.flush()
            print('PROBE %s try %d: %.3f s wall, server %s ms, %d bytes, mode %s, series %s, card %s'
                  % (a.tag, k + 1, wall, row[5], len(body), row[7], row[8], row[9] or '-'), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
