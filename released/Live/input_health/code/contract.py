"""contract.py (input_health V0.3, LIVE4): load and check the input contract tsv and a strategy card json.
Inputs: file paths (only the paths given; nothing searched, no setting read). Outputs: dict code -> Row, and a Card. Refuses (ContractError
naming the row and column) before anything runs. Contract V2 adds upstream (lineage: a derived input is never fresher than its
inputs, GPT REVIEW M4), window_s (its computation window) and publisher (who writes it); a V1 file (9 columns) loads with upstream -,
window_s 0, publisher empty. A card may list observed inputs (monitored and logged, never gating) and is refused when the engine
declares an input the card does not name (GPT REVIEW M7)."""
import json, math
from collections import namedtuple

HEADER = ['code', 'scope_kind', 'kind', 'cadence_s', 'max_stale_s', 'carry_max_s', 'recover', 'limit_source', 'notes']
HEADER_V2 = HEADER + ['upstream', 'window_s', 'publisher']
Row = namedtuple('Row', 'code scope_kind kind cadence_s max_stale_s carry_max_s recover_n limit_source notes upstream window_s publisher')
Card = namedtuple('Card', 'strategy phases overrides max_fill_delay_s observed')   # phases: {phase: (required tuple, carry_ok frozenset)}; observed: tuple


class ContractError(ValueError):
    pass


def _num(v, col, code, allow_zero=True):
    try:
        x = float(v)
    except ValueError:
        raise ContractError('%s: %s not a number: %r' % (code, col, v))
    if not math.isfinite(x) or x < 0 or (x == 0 and not allow_zero):
        raise ContractError('%s: %s must be finite and %s: %r' % (code, col, '>= 0' if allow_zero else '> 0', v))
    return x


def load_contract(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t') if lines else []
    if head not in (HEADER, HEADER_V2):
        raise ContractError('header must be exactly: ' + '\t'.join(HEADER_V2) + ' (or the V1 header without the last 3)')
    rows = {}
    for i, ln in enumerate(lines[1:], 2):
        if not ln.strip():
            continue
        f = ln.split('\t')
        if len(f) != len(head):
            raise ContractError('line %d: %d columns, need %d' % (i, len(f), len(head)))
        if len(f) == len(HEADER):
            f = f + ['-', '0', '']
        code = f[0].strip()
        if not code:
            raise ContractError('line %d: empty code' % i)
        if code in rows:
            raise ContractError('line %d: duplicate code %s' % (i, code))
        if f[1] not in ('coin', 'market'):
            raise ContractError('%s: scope_kind must be coin or market' % code)
        if f[2] not in ('periodic', 'event'):
            raise ContractError('%s: kind must be periodic or event' % code)
        cad = _num(f[3], 'cadence_s', code, False)
        ms = _num(f[4], 'max_stale_s', code, False)
        cm = _num(f[5], 'carry_max_s', code)
        if cm and cm <= ms:
            raise ContractError('%s: carry_max_s must be 0 (no carry) or above max_stale_s' % code)
        rk, _, rn = f[6].partition(':')
        if rk != 'fresh_samples' or not rn.isdigit() or int(rn) < 1:
            raise ContractError('%s: recover must be fresh_samples:<n >= 1>, got %r' % (code, f[6]))
        ups = tuple(u.strip() for u in f[9].split(',') if u.strip() and u.strip() != '-')
        win = _num(f[10], 'window_s', code)
        rows[code] = Row(code, f[1], f[2], cad, ms, cm, int(rn), f[7], f[8], ups, win, f[11])
    if not rows:
        raise ContractError('no rows')
    for code, r in rows.items():                     # lineage: known rows, no self, no market input made from a coin input, no cycle
        for u in r.upstream:
            if u == code or u not in rows:
                raise ContractError('%s: upstream %s must be another contract row' % (code, u))
            if r.scope_kind == 'market' and rows[u].scope_kind == 'coin':
                raise ContractError('%s: a market input cannot have the coin input %s upstream' % (code, u))
    for code in rows:
        seen, todo = set(), list(rows[code].upstream)
        while todo:
            u = todo.pop()
            if u == code:
                raise ContractError('%s: upstream cycle' % code)
            if u not in seen:
                seen.add(u); todo.extend(rows[u].upstream)
    return rows


def load_card(path, contract, declared=None):
    """declared: the inputs the engine reads for this strategy (None = not checked); each must be required in a phase or observed"""
    d = json.load(open(path, encoding='utf-8'))
    for k in ('strategy', 'phases'):
        if k not in d:
            raise ContractError('card: missing %s' % k)
    unknown = set(d) - {'strategy', 'phases', 'overrides', 'max_fill_delay_s', 'source', 'observed'}
    if unknown:
        raise ContractError('card: unknown keys %s' % sorted(unknown))
    phases = {}
    for ph, spec in d['phases'].items():
        req = tuple(spec.get('required', ()))
        ok = frozenset(spec.get('carry_ok', ()))
        for c in req + tuple(ok):
            if c not in contract:
                raise ContractError('card %s phase %s: unknown input %s' % (d['strategy'], ph, c))
        for c in ok:
            if c not in req:
                raise ContractError('card phase %s: carry_ok %s not required' % (ph, c))
            if not contract[c].carry_max_s:
                raise ContractError('card phase %s: %s has no carry in the contract' % (ph, c))
        phases[ph] = (tuple(sorted(req)), ok)
    if d.get('overrides'):
        raise ContractError('card: overrides not supported (limits live in the contract rows; a looser card limit is never allowed)')
    obs = tuple(sorted(set(d.get('observed', ()))))
    for c in obs:
        if c not in contract:
            raise ContractError('card %s observed: unknown input %s' % (d['strategy'], c))
    if declared is not None:
        named = set(obs).union(*[set(r) for r, _ in phases.values()]) if phases else set(obs)
        miss = sorted(set(declared) - named)
        if miss:
            raise ContractError('card %s: undeclared inputs %s (required in a phase or observed)' % (d['strategy'], ','.join(miss)))
    return Card(d['strategy'], phases, {}, d.get('max_fill_delay_s'), obs)
