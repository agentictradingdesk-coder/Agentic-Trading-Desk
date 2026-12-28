"""lk_l1_settings.py (Live/live_kit V1.0, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L1): the settings a live tool reads and the
INPUT-KIND TABLE that keeps a live tool independent (PLAN_LIVE_247_20261106 s1 rule 1; the owner D202611060548_live, D202611061410_b4e8).
Imports only lk_l0 (nothing here); no machine path in this file: the OUTSIDE roots come from the tool's settings (OUTSIDE_ROOTS).
  KINDS = LIVE (the recorder, another live tool's output), RELEASE (this tool's own release folder), OWN (its own state and day store),
          OUTSIDE (lab days, research stores, work folders, the playground, the dev trees, GitHub, another tool's code): never read.
  read_env(path, known=None) -> {KEY: VALUE}: KEY=VALUE lines, '#' comments and empty lines skipped, read as text (no expansion, nothing
          run); a line that is not KEY=VALUE refused; with known, an unknown key refused (live_layer.sh load_settings, in Python)
  merge_defaults(cfg, defaults, required=()) -> dict: an unknown key refused, a required key empty refused (live_layer
          ll_l1_settings.load_settings, its first lines)
  read_kinds(path) -> {KEY: (KIND, why)}: the tool's settings/INPUT_KINDS.tsv (columns key, kind, why); an unknown kind word refused
  under(path, roots) -> True when path lies under one of roots (live_inputs ll_state_v1.guard's rule, verbatim)
  outside_paths(paths, roots) -> the paths under a root, in order (ll_state_v1.guard's 'bad' list)
  norm(p) -> an absolute path with '..' and symbolic links resolved (os.path.realpath; the parts that do not exist yet normalised), a
          trailing '/' kept: every path and root is normalised before the kind rule (REVIEW_R1 A5)
  admit(values, kinds, outside_roots) -> refusal lines, [] = admitted: OUTSIDE_KEY (a key whose kind is OUTSIDE), NO_KIND (a settings key
          with no kind row: never guessed), RELATIVE_PATH (a value or ':' part with a '/' that is not absolute and not a URL), OUTSIDE_PATH
          (a value, or a ':' part of one, under an OUTSIDE root, both normalised)
  refuse_start(refusals, what) -> prints 'REFUSED <first word> in <what>: ...' to stderr and exits 2 when refusals (ll_state_v1.guard's exit)
  classify(path, roots_by_kind) -> the kind of the longest root that holds path (by under()), else 'OTHER'
A root is a text prefix: ending in '/' it is a folder; without '/' it is a name prefix ('.../judge_scratch/work_' holds every work_ folder).
Refusals raise Refused (a ValueError) with a line that starts 'SETTINGS ERROR'."""
import os, re, sys

KINDS = ('LIVE', 'RELEASE', 'OWN', 'OUTSIDE')
_LINE = re.compile(r'^([A-Z_][A-Z0-9_]*)=(.*)$')


class Refused(ValueError):
    pass


def read_env(path, known=None):
    out = {}
    with open(path) as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            m = _LINE.match(line)
            if not m:
                raise Refused('SETTINGS ERROR line is not KEY=VALUE: %s' % line)
            if known is not None and m.group(1) not in known:
                raise Refused('SETTINGS ERROR unknown key %s (known: %s)' % (m.group(1), ' '.join(sorted(known))))
            out[m.group(1)] = m.group(2)
    return out


def merge_defaults(cfg, defaults, required=()):
    bad = sorted(set(cfg) - set(defaults))
    if bad:
        raise Refused('SETTINGS ERROR unknown keys %s' % bad)
    s = dict(defaults); s.update(cfg)
    for k in required:
        if not s[k]:
            raise Refused('SETTINGS ERROR %s missing' % k)
    return s


def read_kinds(path):
    out = {}
    with open(path) as f:
        for line in f:
            if not line.strip() or line.startswith('#') or line.startswith('key\t'):
                continue
            a = line.rstrip('\n').split('\t')
            if len(a) < 2 or a[1] not in KINDS:
                raise Refused('SETTINGS ERROR kind row %r: the kind must be one of %s' % (line.rstrip('\n'), ', '.join(KINDS)))
            if a[0] in out:
                raise Refused('SETTINGS ERROR kind row for %s given twice' % a[0])
            out[a[0]] = (a[1], a[2] if len(a) > 2 else '')
    return out


def under(p, roots):
    return isinstance(p, str) and any(p.rstrip('/') + '/' == f or (p.rstrip('/') + '/').startswith(f) or p.startswith(f) for f in roots)


def outside_paths(paths, roots):
    return [p for p in paths if under(p, roots)]


def norm(p):
    q = os.path.realpath(p)
    return q + '/' if p.endswith('/') and not q.endswith('/') else q


def admit(values, kinds, outside_roots):
    refusals = []; roots = [norm(r) for r in outside_roots]
    for k in sorted(values):
        v = values[k]
        if k not in kinds:
            refusals.append('NO_KIND %s (a settings key with no row in the input-kind table)' % k)
            continue
        if kinds[k][0] == 'OUTSIDE':
            refusals.append('OUTSIDE_KEY %s=%s (%s)' % (k, v, kinds[k][1]))
            continue
        parts = [str(v)] + ([x for x in str(v).split(':') if x] if ':' in str(v) and '://' not in str(v) else [])
        rel = [x for x in parts if '/' in x and not x.startswith('/') and '://' not in x]
        if rel:
            refusals.append('RELATIVE_PATH %s=%s (a path must be absolute: %s)' % (k, v, rel[0]))
            continue
        hit = outside_paths([norm(x) for x in parts if x.startswith('/')], roots)
        if hit:
            refusals.append('OUTSIDE_PATH %s=%s (under an OUTSIDE root: %s)' % (k, v, hit[0]))
    return refusals


def refuse_start(refusals, what='settings'):
    if refusals:
        print('REFUSED %s in %s: %s' % (refusals[0].split(' ', 1)[0], what, refusals), file=sys.stderr, flush=True)
        sys.exit(2)


def classify(path, roots_by_kind):
    """the kind whose longest root holds path by under()'s rule (one definition of 'under'), else 'OTHER'"""
    best = ('OTHER', -1); path = norm(path)
    for kind, roots in roots_by_kind.items():
        for r in roots:
            r = norm(r)
            if under(path, [r]) and len(r) > best[1]:
                best = (kind, len(r))
    return best[0]
