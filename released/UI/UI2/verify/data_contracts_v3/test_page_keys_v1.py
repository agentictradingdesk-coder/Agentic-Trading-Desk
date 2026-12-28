#!/usr/bin/env python3
"""test_page_keys_v1.py (UI2 V2.31, UI seat, 1 Nov 2026; STRATEGY review of the intel contract, finding 1: the contract missed 29 keys
the page reads through lists and helpers). Every upper-case token the market page's script quotes ('X' or "X") or reads after a dot
(.X), comments left out, must be a key of contracts/intel_days_v3.json (the last part of a required path) or a row of
contracts/PAGE_TOKENS_NOT_DATA_V1.tsv. So a key the page starts to read cannot slip past the contract.
USE: python3 -B test_page_keys_v1.py <home>      exit 0 = PASS
P1 the served page's tokens are all known      P2 the allow-list has no dead row (a token the page no longer has)
P3 teeth: the page with one planted der(c,'NEW_KEY_P3') fails P1"""
import json
import os
import re
import sys

TOK = (re.compile(r"['\"]([A-Z][A-Z0-9_]{2,})['\"]"), re.compile(r"\.([A-Z][A-Z0-9_]{2,})\b"))


def tokens(html):
    js = html[html.index('<script'):]
    js = re.sub(r'/\*.*?\*/', '', js, flags=re.S)
    js = re.sub(r'(?m)^\s*//.*$', '', js)
    return set(m for p in TOK for m in p.findall(js))


def known(home):
    c = json.load(open(os.path.join(home, 'contracts', 'intel_days_v3.json')))
    keys = set(r.split('.')[-1] for j in c['json'] for r in j.get('require', []))
    allow = {}
    for ln in open(os.path.join(home, 'contracts', 'PAGE_TOKENS_NOT_DATA_V1.tsv')):
        if ln.startswith('#') or ln.startswith('token\t') or not ln.strip():
            continue
        f = ln.rstrip('\n').split('\t')
        allow[f[0]] = f[1]
    return keys, allow


def main():
    home = os.path.abspath(sys.argv[1])
    page = open(os.path.join(home, 'static', 'intel_v10.html'), encoding='utf-8').read()
    keys, allow = known(home)
    t = tokens(page)
    unknown = sorted(t - keys - set(allow))
    dead = sorted(set(allow) - t)
    both = sorted(set(allow) & keys)
    res = [('P1 every token the page reads is a contract key or named (%d tokens, %d keys, %d named)' % (len(t), len(t & keys), len(t & set(allow))), not unknown, 'unknown: %s' % unknown),
           ('P2 no dead or double row in the list', not dead and not both, 'dead %s, also keys %s' % (dead, both))]
    planted = page.replace('</script>', "\nvar p3=der(c,'NEW_KEY_P3');\n</script>", 1)
    res.append(('P3 teeth: a planted new key fails', 'NEW_KEY_P3' in (tokens(planted) - keys - set(allow)), ''))
    ok = True
    for name, good, why in res:
        print('%s %s%s' % ('PASS' if good else 'FAIL', name, '' if good else ': ' + why))
        ok = ok and good
    print('PAGE KEYS %s: %d of %d' % ('PASS' if ok else 'FAIL', sum(1 for x in res if x[1]), len(res)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
