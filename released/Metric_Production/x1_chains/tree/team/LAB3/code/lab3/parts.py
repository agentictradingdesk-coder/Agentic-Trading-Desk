"""lab3/parts.py (LAB2, 20 Oct 2026; LAB1 09:10:04Z: rule 32, one place; ARCH 14.3 'one PART a maker'). Standard Python only.
part_of(code, day=None, root=None) -> the part a code is written in: LAB.* -> LAB or LABTOP (lab3.labgroups), X1.<P>.<name> -> X1.<P>,
                            the % table codes PCT24.* and PCTX.* -> PCT (ARCH 14.3; LAB4 09:17:12Z), TAIL.<G>.<name> -> TAIL.<G> (rev 22a),
                            else BASE, or BASE.<G> where the day holds BASE.<G> (ARCH 14.16 rev 22 ONE ROUTE; v3, LAB1 13:41:39Z (b)).
part_coins(roster, scopes) -> a part's row order: the day's roster coins sorted, without MARKET, then MARKET last when any code of the
                            part has scope market or coin+market (METRICS scope). The reader maps coins by name, so the order changes no
                            value; one rule keeps every maker's parts alike (6.20, 6.3 yrows). Tests: tests/test_parts_v1.py.
load_first_days(path)    -> {group: set(days)} from team/LAB3/FIRST_DAYS_V1.tsv (columns group, day first; '#' lines are notes): the
                            code-days whose D-1 the source does not hold (LAB1 09:34:26Z); is_first_day(fd, group, day) ('*' = every
                            group); group_key(manifest) the list's key of a lab v3 manifest. One reader for every driver (LAYERS 6.12f item 2)."""
import datetime, os
from . import labgroups

MARKET = 'MARKET'
MARKET_SCOPES = ('market', 'coin+market')
PCT_GROUPS = ('PCT24', 'PCTX')                     # METRICS store TABLE: the % tables live in part PCT


def _built(root, day, part):
    return os.path.isfile(os.path.join(root, 'day=%d' % int(day), part, 'index.json'))


def part_of(code, day=None, root=None):
    """the part a code is written in (ARCH 14.3); with a day and its root, ARCH 14.16 rev 22's ONE ROUTE: a base code G.name lives in
    BASE.<G> where that day holds any BASE.<G> part (built: index.json; a split day, so a missing BASE.<G> is named as BASE.<G>, LAB3
    item 1), else in BASE; a day holding both kinds is refused by name; rev 22a: a tail
    code TAIL.<G>.<name> lives in TAIL.<G>"""
    p = code.split('.') if isinstance(code, str) else []
    if not p or not p[0] or len(p) < 2 or not all(p):
        raise ValueError('code %r: not GROUP.NAME: refused' % (code,))
    if day is not None and root is None:
        raise ValueError('code %r day %r: a day needs its lab_days root: refused' % (code, day))
    if p[0] == 'TAIL':
        if len(p) < 3:
            raise ValueError('code %r: a tail code is TAIL.<G>.<NAME>: refused' % (code,))
        return 'TAIL.' + p[1]
    if p[0] == 'LAB':
        return labgroups.lab_group(code)
    if p[0] in PCT_GROUPS:
        return 'PCT'
    if p[0] == 'X1':
        if len(p) < 3:
            raise ValueError('code %r: an X1 code is X1.<PRODUCER>.<NAME>: refused' % (code,))
        return 'X1.' + p[1]
    if day is None:
        return 'BASE'
    dd = os.path.join(root, 'day=%d' % int(day))
    split = os.path.isdir(dd) and any(n.startswith('BASE.') and '.tmp_' not in n and '.aside_' not in n and _built(root, day, n) for n in os.listdir(dd))
    w = _built(root, day, 'BASE')
    if split and w:
        raise ValueError('code %r day %s: both BASE and BASE.<G> parts are built that day: refused, never a guess' % (code, day))
    return 'BASE.' + p[0] if split else 'BASE'      # LAB3 item 1: a split day routes every base code to its BASE.<G>, built or not


def part_coins(roster, scopes):
    roster = list(roster)
    for c in roster:
        if not isinstance(c, str) or not c or '/' in c or c.startswith('.'):
            raise ValueError('coin %r: refused' % (c,))
    coins = [c for c in roster if c != MARKET]
    if len(set(coins)) != len(coins):
        raise ValueError('a coin named twice in the roster: refused')
    return sorted(coins) + ([MARKET] if any(s in MARKET_SCOPES for s in scopes) else [])


def group_key(manifest_name):
    """the FIRST_DAYS group key of a lab v3 manifest: l0bin_<G>.tsv -> G, x1_<P>.tsv -> X1.<P>, lab_<G>.tsv -> G (LAB, LABTOP)"""
    n = manifest_name[:-4] if manifest_name.endswith('.tsv') else manifest_name
    for pre, key in (('l0bin_', ''), ('x1_', 'X1.'), ('lab_', '')):
        if n.startswith(pre) and len(n) > len(pre):
            return key + n[len(pre):]
    raise ValueError('manifest %r: no group key' % (manifest_name,))


def load_first_days(path):
    with open(path) as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
    if not rows or rows[0][:2] != ['group', 'day']:
        raise ValueError('%s: the header must start group, day' % path)
    out = {}
    for r in rows[1:]:
        if len(r) < 2 or not r[0] or r[0] != r[0].strip() or r[1] != r[1].strip():
            raise ValueError('%s: row %r: a group and a day, no spaces at their ends: refused' % (path, r[:2]))
        try:
            d = int(datetime.datetime.strptime(r[1], '%Y%m%d').strftime('%Y%m%d'))     # a calendar date (BED, LAYERS parts v2 item)
        except ValueError:
            raise ValueError('%s: row %r: %r is not a YYYYMMDD calendar day: refused' % (path, r[:2], r[1]))
        if str(d) != r[1]:
            raise ValueError('%s: row %r: %r is not a YYYYMMDD calendar day: refused' % (path, r[:2], r[1]))
        if d in out.get(r[0], set()):
            raise ValueError('%s: (%s, %d) twice: refused' % (path, r[0], d))
        out.setdefault(r[0], set()).add(d)
    return out


def is_first_day(first_days, group, day):
    return int(day) in first_days.get(group, set()) or int(day) in first_days.get('*', set())
