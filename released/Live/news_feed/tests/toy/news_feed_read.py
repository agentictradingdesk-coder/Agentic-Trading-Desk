"""TOY reader of news_feed (TEST1): only to prove the tests."""
import glob, os
import news_feed as NF

M = NF.M


def day(root, D):
    p = os.path.join(root, 'sealed', 'day=%d' % D, 'items.csv')
    with open(p, encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        return [dict(zip(hdr, ln.rstrip('\n').split('\t'))) for ln in f]


def follow(root, since_us=0):
    rows = []
    for p in sorted(glob.glob(os.path.join(root, 'live', 'day=*', 'seg_*.jsonl'))):
        try:
            rs = NF._seg_rows(p)
        except (ValueError, KeyError):
            if M == 'adopt_torn':
                import json
                for ln in open(p, encoding='utf-8'):
                    try:
                        r = json.loads(ln)
                    except ValueError:
                        continue
                    if int(r.get('known_at_utc', 0)) > since_us:
                        rows.append(r)
                continue
            os.makedirs(os.path.join(root, 'aside'), exist_ok=True)
            os.rename(p, os.path.join(root, 'aside', os.path.basename(os.path.dirname(p)) + '_' + os.path.basename(p)))
            continue
        rows += [r for r in rs if int(r['known_at_utc']) > since_us]
    return sorted(rows, key=lambda r: (int(r['known_at_utc']), r['item_id']))
