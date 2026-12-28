"""pt_l1_settings.py (Live/paper_trading V1.0, L1, a LIVE4 helper, 1 Nov 2026): THE STRATEGIES FILE. A TSV, one strategy a row:
  strategy_id  strategy_type  metric  coins  cross  threshold  side  exits  size_usd  fee_bps  slippage_bps
  strategy_id: unique and stable (letters, digits, . _ -): every decision, fill and trade carries it, so a strategy is tracked over
  time (asked for by the owner); strategy_type: '<metric family>.<entry rule>' (the family = the metric code before its first '.',
  the rule = pt_l3_rules.ENTRY_RULE): checked against the registry at engine start (STRATEGY_TYPE_MISMATCH);
  coins: ALL (every coin of the day's PRICE part) or names joined by ','; cross: up or down; side: long or short;
  exits: one or more '<name>' or '<name>:<key>=<number>,<key>=<number>' joined by ';' (the names: pt_l3_rules.EXITS).
Refused (BAD_STRATEGY) before anything runs: a bad header, an id twice, a word outside its list, a number that is not one, size_usd
<= 0, a fee or slippage < 0, no exit. Exit names are checked by pt_l3_rules.make_exits (UNKNOWN_EXIT). Machine paths: none here
(the shell's settings file holds them)."""
import math
import re
from dataclasses import dataclass

from pt_l0_base import Refused

STRATEGY_COLS = ('strategy_id', 'strategy_type', 'metric', 'coins', 'cross', 'threshold', 'side', 'exits', 'size_usd', 'fee_bps', 'slippage_bps')
CROSSES = ('up', 'down')
SIDES = ('long', 'short')
ID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')


@dataclass(frozen=True)
class ExitSpec:
    name: str
    params: tuple       # ((key, float), ...) in the file's order


@dataclass(frozen=True)
class Strategy:
    strategy_id: str
    strategy_type: str
    metric: str
    coins: tuple        # ('ALL',) or names
    cross: str
    threshold: float
    side: str
    exits: tuple        # ExitSpec, ...
    size_usd: float
    fee_bps: float
    slippage_bps: float


def _num(text, what, sid):
    try:
        x = float(text)
    except ValueError:
        raise Refused('BAD_STRATEGY', '%s: %s %r is not a number' % (sid, what, text))
    if not math.isfinite(x):
        raise Refused('BAD_STRATEGY', '%s: %s %r is not finite' % (sid, what, text))
    return x


def parse_exits(text, sid):
    out = []
    for part in [p.strip() for p in text.split(';') if p.strip()]:
        name, _, rest = part.partition(':')
        params = []
        for kv in [x.strip() for x in rest.split(',') if x.strip()]:
            k, eq, v = kv.partition('=')
            if not eq or not k.strip():
                raise Refused('BAD_STRATEGY', '%s: exit parameter %r is not key=number' % (sid, kv))
            params.append((k.strip(), _num(v, 'exit parameter ' + k.strip(), sid)))
        out.append(ExitSpec(name.strip(), tuple(params)))
    if not out:
        raise Refused('BAD_STRATEGY', '%s: no exit (a position would never close)' % sid)
    return tuple(out)


def load_strategies(path):
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    if not lines or tuple(lines[0].split('\t')) != STRATEGY_COLS:
        raise Refused('BAD_STRATEGY', '%s: header must be %s' % (path, '\t'.join(STRATEGY_COLS)))
    out, seen = [], set()
    for i, l in enumerate(lines[1:], 2):
        c = [x.strip() for x in l.split('\t')]
        if len(c) != len(STRATEGY_COLS):
            raise Refused('BAD_STRATEGY', '%s row %d: %d columns, want %d' % (path, i, len(c), len(STRATEGY_COLS)))
        sid = c[0]
        if not ID_RE.match(sid) or sid in seen:
            raise Refused('BAD_STRATEGY', '%s row %d: strategy_id %r not letters, digits, . _ - or twice' % (path, i, sid))
        if not c[1]:
            raise Refused('BAD_STRATEGY', '%s: strategy_type empty' % sid)
        seen.add(sid)
        if c[4] not in CROSSES or c[6] not in SIDES:
            raise Refused('BAD_STRATEGY', '%s: cross %r (want %s), side %r (want %s)' % (sid, c[4], CROSSES, c[6], SIDES))
        coins = ('ALL',) if c[3] == 'ALL' else tuple(x.strip() for x in c[3].split(',') if x.strip())
        if not coins:
            raise Refused('BAD_STRATEGY', '%s: no coin' % sid)
        size, fee, slip = (_num(c[k], STRATEGY_COLS[k], sid) for k in (8, 9, 10))
        if size <= 0 or fee < 0 or slip < 0:
            raise Refused('BAD_STRATEGY', '%s: size_usd must be > 0, fee_bps and slippage_bps >= 0' % sid)
        out.append(Strategy(sid, c[1], c[2], coins, c[4], _num(c[5], 'threshold', sid), c[6], parse_exits(c[7], sid), size, fee, slip))
    return out
