#!/usr/bin/env python3
"""rewrite_r1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): a job text of the chain's job maker, made to run this home's copies.
  map_text(text, tag, cx, have) -> text    every path of a copy this home holds, written by the dev tree's root (FXM or the old tree's),
                                            by $FX/ or ${FX}/, becomes cx/<rel> (cx = this install's tree, as the Mac sees it): a file
                                            this home holds, or the folder that directly holds one (a leaf code folder). A bare root is
                                            never mapped (FX names data and code at once), but the GDELT step's TP (it cd's there and
                                            runs only code by relative paths).
  left(text, cx) -> [(path, why)]           after mapping: every machine path still under a dev root that is not named data (DATA_OK),
                                            and every cx path that does not exist: [] means the text runs no dev code.
have(rel) -> 'file' | 'dir' | None: what this home's tree holds at rel (the home's VENDOR.tsv, or the tree itself)."""
import os, re

FXM = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
OLDM = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics'
ROOTS = (FXM, OLDM)
PCH = r'[A-Za-z0-9_./@=+-]'
RX = re.compile(r'(%s|%s|\$FX|\$\{FX\})/(%s+)' % (re.escape(FXM), re.escape(OLDM), PCH))
# the data the chain reads and writes under the dev trees (the owner 31 Oct 00:40 Berlin: big data stays outside; small files move later)
DATA_OK = ('hb/', 'team/LAYERS/notes/', 'team/LAYERS/receipts/', 'orch1_20260817/runner', 'knowledge/roster', 'team/FEED/stops/', '_feed_ssd/',
           'team/LAB3/METRICS_V1.tsv', 'testbed/value_audit/registers/', 'team/SRC/samples/')
DATA_RX = re.compile(r'^team/LAYERS/jobs/daily_v1/\d{8}/')   # the day's PCT and LAB texts the supervisor writes (the templates beside them are code)
ANY = re.compile(r'(${HOME_DIR}/dev/[^\s\'"`;|&<>(){}$]*)')
AS = re.compile(r'(?:^|[\s;])([A-Za-z_][A-Za-z0-9_]*)=([^\s;\'"`]+)')


def tree_have(tree):
    def have(rel):
        p = os.path.join(tree, rel)
        return 'file' if os.path.isfile(p) else ('dir' if os.path.isdir(p) and any(os.path.isfile(os.path.join(p, f)) for f in os.listdir(p)) else None)
    return have


def map_text(text, tag, cx, have):
    def one(m):
        rel = m.group(2).rstrip('.,:')
        tail = m.group(2)[len(rel):]
        h = have(rel)
        if h:
            return '%s/%s%s' % (cx, rel, tail)
        return m.group(0)
    t = RX.sub(one, text)
    if tag == 'gdelt':
        t = re.sub(r'(?m)^TP=%s;' % re.escape(FXM), 'TP=%s;' % cx, t)
    return t


def expand(s):
    env = {}
    for _ in range(4):
        for m in AS.finditer(s):
            v = m.group(2)
            for k, w in env.items():
                v = v.replace('${%s}' % k, w).replace('$%s/' % k, w + '/')
            if v.startswith('/'):
                env[m.group(1)] = v
        t = s
        for k in sorted(env, key=len, reverse=True):
            t = t.replace('${%s}/' % k, env[k] + '/').replace('$%s/' % k, env[k] + '/')
        if t == s:
            break
        s = t
    return s


def left(text, cx):
    out = []
    for m in ANY.finditer(expand(text)):
        p = m.group(1).rstrip('.,:')
        if p == cx or p.startswith(cx + '/'):                                      # this home's tree (checked below), even when the home sits in a dev tree
            continue
        for r in ROOTS:
            if p == r or p.startswith(r + '/'):
                rel = p[len(r) + 1:]
                if rel and not any(rel.startswith(d) for d in DATA_OK) and not DATA_RX.match(rel):
                    out.append((p, 'a dev path that is not named data'))
                break
    for m in re.finditer(r'(%s/[^\s\'"`;|&<>(){}$]*)' % re.escape(cx), text):
        p = m.group(1).rstrip('.,:')
        if not os.path.exists(p):
            out.append((p, 'a tree path that is not there'))
    return out
