#!/usr/bin/env python3
"""period_resolve.py -- THE ONE PERIOD RESOLVER (SEAT_CANON_V1 §15: one canonical tool per thing).

WALKBUILD1 20260808 (F2491 / addendum F2537). Every prewalk builder that needs to know WHICH DAYS
it is building, and WHICH ERA those days belong to, resolves both HERE and nowhere else.

WHY THIS EXISTS. `rawbook1_20260807/code/rb_build.py:27` and its era copy
`prodcopy2_20260808/code/rb_build_era.py:32` wrote a hard-coded `'era': 'WK1'` into the FILE
ENVELOPE of whatever period they built, so a December store built today was born labelled WK1.
The defect is not the literal; the defect is that a builder was ABLE to keep going without
resolving its own era. A builder that cannot resolve its own era REFUSES here -- it never falls
back to a literal, and there is no default day set anywhere in this module.

THE DECLARED HOME OF THE ERAS. `tools/week_dag.json::eras` -- the judge-landed registry, one
entry per era with its explicit day list and its authority string. If
`knowledge/PERIOD_REGISTER_V1.md` ever lands (PERIODREG1), it takes precedence and this module
reads it first; until then the DAG's `eras` block is the home and that is printed in every
resolution so no consumer has to guess which one answered.

NO TIMESTAMPS, NO RANDOMNESS, NO NETWORK, NO WRITES. Import has zero side effects.
"""
import json, os, re

DAY_RE = re.compile(r'^\d{8}$')

# ---------------------------------------------------------------- THE NAMED STOP VOCABULARY
STOPS = {
    'STOP_DAYS_MISSING':      '--days is required and was not given',
    'STOP_DAYS_MALFORMED':    'a --days token is not a YYYYMMDD calendar day',
    'STOP_DAYS_DUPLICATE':    '--days names the same day more than once',
    'STOP_ERA_HOME_MISSING':  'the era registry could not be read',
    'STOP_ERA_UNRESOLVABLE':  'a day in --days belongs to no declared era',
    'STOP_ERA_MIXED':         '--days spans more than one era (SEAT_CANON_V1 §6: eras never pooled)',
    'STOP_ERA_DISAGREEMENT':  '--era disagrees with the era the days resolve to',
    'STOP_ERA_UNDECLARED':    '--era names an era the registry does not declare',
    'STOP_OUT_ESCAPE':        'a write path resolves outside --out',
    'STOP_NO_RAW_INPUT':      'a required raw input for a day is absent',
    'STOP_UNDECLARED_SELECTOR': 'an undeclared environment selector is set',
    'STOP_SCOPE_UNDECLARED':  'the era is not declared in the producer receipt scope',
    'STOP_PARTIAL_ERA':       '--days is a strict subset of the era and a column is era-scoped',
    'STOP_NO_OUT_LEVER':      'the producer has no caller-controlled write path (F2349)',
    'STOP_NO_DAY_LEVER':      'the producer cannot be told which days to build',
    'STOP_NO_WRITER':         'the required substrate has no producer anywhere in the tree',
}


def stop(code, detail):
    """The ONLY refusal shape in this program's builders. Never a bare assert: -O erases those."""
    if code not in STOPS:
        raise SystemExit('STOP STOP_UNKNOWN_CODE: %r is not in period_resolve.STOPS' % (code,))
    raise SystemExit('STOP %s: %s -- %s' % (code, STOPS[code], detail))


def forensics_root(start):
    """G07: resolve the root by SEARCH for the folder fingerprint, never a hardcoded path."""
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, 'FLAGS.md')) and \
           os.path.exists(os.path.join(d, 'knowledge', 'SEAT_CANON_V1.md')):
            return d
        nd = os.path.dirname(d)
        if nd == d:
            stop('STOP_ERA_HOME_MISSING',
                 'forensics root not found by search upward from %s (G07)' % start)
        d = nd


def _valid_day(s):
    if not DAY_RE.match(s):
        return False
    y, m, dd = int(s[:4]), int(s[4:6]), int(s[6:])
    if not (2000 <= y <= 2099 and 1 <= m <= 12 and 1 <= dd <= 31):
        return False
    import calendar
    return dd <= calendar.monthrange(y, m)[1]


def load_eras(root):
    """Returns (eras_dict, home_string). PERIOD_REGISTER_V1 wins if it exists; else week_dag."""
    pr = os.path.join(root, 'knowledge', 'PERIOD_REGISTER_V1.json')
    if os.path.exists(pr):
        try:
            d = json.load(open(pr))
        except Exception as e:
            stop('STOP_ERA_HOME_MISSING', 'knowledge/PERIOD_REGISTER_V1.json unreadable: %s' % e)
        eras = d.get('eras') or d.get('periods')
        if not isinstance(eras, dict):
            stop('STOP_ERA_HOME_MISSING',
                 'knowledge/PERIOD_REGISTER_V1.json carries no eras/periods mapping')
        return eras, 'knowledge/PERIOD_REGISTER_V1.json::eras'
    dag = os.path.join(root, 'tools', 'week_dag.json')
    if not os.path.exists(dag):
        stop('STOP_ERA_HOME_MISSING',
             'neither knowledge/PERIOD_REGISTER_V1.json nor tools/week_dag.json exists under %s'
             % root)
    try:
        d = json.load(open(dag))
    except Exception as e:
        stop('STOP_ERA_HOME_MISSING', 'tools/week_dag.json unreadable: %s' % e)
    eras = d.get('eras')
    if not isinstance(eras, dict) or not eras:
        stop('STOP_ERA_HOME_MISSING', 'tools/week_dag.json carries no non-empty eras block')
    return eras, 'tools/week_dag.json::eras'


def parse_days(days_arg):
    """--days YYYYMMDD[,...] -- EXPLICIT, len-asserted, never glob-inferred, never defaulted."""
    if days_arg is None or not str(days_arg).strip():
        stop('STOP_DAYS_MISSING',
             'this builder has no default day set by design; name the days explicitly')
    toks = [t.strip() for t in str(days_arg).split(',')]
    toks = [t for t in toks if t]
    if not toks:
        stop('STOP_DAYS_MALFORMED', '--days %r parsed to zero tokens' % (days_arg,))
    bad = [t for t in toks if not _valid_day(t)]
    if bad:
        stop('STOP_DAYS_MALFORMED', 'not YYYYMMDD calendar days: %s' % ', '.join(bad))
    dup = sorted({t for t in toks if toks.count(t) > 1})
    if dup:
        stop('STOP_DAYS_DUPLICATE', 'repeated: %s' % ', '.join(dup))
    assert len(toks) == len(set(toks)), 'len-assert: duplicate survived the duplicate check'
    return sorted(toks)


def resolve(days_arg, era_arg=None, root=None, start=None):
    """THE resolution. Returns a dict; REFUSES rather than returning a partial answer.

    {'days': [...], 'n_days': int, 'era': 'WK1', 'era_days_declared': [...],
     'era_home': 'tools/week_dag.json::eras', 'era_authority': '<the registry own string>',
     'days_are_full_era': bool, 'root': '<abs>'}
    """
    root = root or forensics_root(start or os.getcwd())
    days = parse_days(days_arg)
    eras, home = load_eras(root)

    day_era, declared = {}, {}
    for name, blk in eras.items():
        dl = blk.get('days') if isinstance(blk, dict) else blk
        if not isinstance(dl, list):
            stop('STOP_ERA_HOME_MISSING', '%s::%s carries no days list' % (home, name))
        declared[name] = list(dl)
        for d in dl:
            day_era.setdefault(d, []).append(name)

    alias = {}
    for name, blk in eras.items():
        if isinstance(blk, dict):
            for a in (blk.get('aliases') or []):
                alias[str(a)] = name
    if era_arg is not None and era_arg in alias:
        era_arg = alias[era_arg]
    if era_arg is not None and era_arg not in declared:
        stop('STOP_ERA_UNDECLARED',
             '--era %r; %s declares only %s (aliases: %s)'
             % (era_arg, home, ', '.join(sorted(declared)),
                ', '.join('%s->%s' % kv for kv in sorted(alias.items())) or 'none'))

    orphan = [d for d in days if d not in day_era]
    if orphan:
        stop('STOP_ERA_UNRESOLVABLE',
             '%s -- not in any era day list at %s (declared eras: %s). A builder that cannot '
             'resolve its own era REFUSES; it never falls back to a literal.'
             % (', '.join(orphan), home,
                '; '.join('%s=%d days' % (k, len(v)) for k, v in sorted(declared.items()))))

    hit = sorted({e for d in days for e in day_era[d]})
    if len(hit) != 1:
        stop('STOP_ERA_MIXED',
             'days resolve to %s at %s' % (' + '.join(hit), home))
    era = hit[0]
    if era_arg is not None and era_arg != era:
        stop('STOP_ERA_DISAGREEMENT',
             '--era %s but %s resolve to %s at %s' % (era_arg, ', '.join(days), era, home))

    blk = eras[era] if isinstance(eras[era], dict) else {}
    return {'days': days, 'n_days': len(days), 'era': era,
            'era_days_declared': declared[era],
            'days_are_full_era': sorted(days) == sorted(declared[era]),
            'era_home': home, 'era_authority': blk.get('authority', ''), 'root': root}


def assert_under(out_root, path, what='output'):
    """C3/F2349: a write path that escapes --out REFUSES. Called BEFORE any write."""
    if out_root is None:
        stop('STOP_OUT_ESCAPE', '%s: --out was not given, so no write is authorised' % what)
    o = os.path.realpath(os.path.abspath(out_root))
    p = os.path.realpath(os.path.abspath(path))
    if p != o and not p.startswith(o + os.sep):
        stop('STOP_OUT_ESCAPE', '%s %s is not under --out %s' % (what, p, o))
    return p


def require_input(path, day, what, pull_cmd):
    """C6: a day with no raw input STOPS-NAMED, and the STOP carries the command that makes it."""
    if not os.path.exists(path):
        stop('STOP_NO_RAW_INPUT',
             '%s for %s is absent at %s. PULL/BUILD IT WITH: %s' % (what, day, path, pull_cmd))
    return path


def refuse_env_selector(names):
    """An environment variable is not a calling contract (PREWALK_BUILDER_CONTRACT_V1 C1)."""
    live = [n for n in names if os.environ.get(n)]
    if live:
        stop('STOP_UNDECLARED_SELECTOR',
             '%s is set. It is not part of the calling contract and nothing records it in a '
             'receipt. Use --days.' % ', '.join('%s=%r' % (n, os.environ[n]) for n in live))
