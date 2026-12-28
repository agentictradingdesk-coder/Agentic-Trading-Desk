"""lab3/catalog.py (LAB2, builder, 19 Oct 2026; edit 1 13:2xZ for THE OWNER 15:10 to 15:12 Berlin: old names are history, not aliases).
The names layer (LAB3_ARCH_V1 section 7; LAB3_NAMES_V1 rev b 6ddea5c6, phase 3). Standard Python.
One catalog line a code (team/LAB3/METRICS_V1.tsv). The NEW names read: the code and its short (ARCH rev 11 332df5cc section 7). A STANDING
row's card name is the old name its new metric kept (name_status STANDING), so it reads; any other card name is a label: refused, short first. Every other old name (team/LAB3/NAMES/NAMES_V1_OLD_TO_NEW.tsv)
is REFUSED loudly (OldName) with its new name first, then the closest new names; lookup_old() gives the history on purpose.
Tests first: tests/test_catalog_v1.py. Nothing here is typed by hand: both tables are LAB1's files, read as they are, with their sha16."""
import csv, difflib, hashlib, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TEAM_LAB3 = os.path.normpath(os.path.join(HERE, '..', '..'))
METRICS = os.environ.get('LAB3_METRICS') or os.path.join(TEAM_LAB3, 'METRICS_V1.tsv')
OLD_TO_NEW = os.environ.get('LAB3_OLD_TO_NEW') or os.path.join(TEAM_LAB3, 'NAMES', 'NAMES_V1_OLD_TO_NEW.tsv')
LINE_MAX = 400

def _sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]

def _rows(p):
    with open(p, newline='') as f:
        lines = [x for x in f if not x.startswith('#')]
    return list(csv.DictReader(lines, delimiter='\t'))

class Unknown(KeyError):
    def __init__(self, name, closest):
        KeyError.__init__(self, name); self.name = name; self.closest = closest
    def __str__(self):
        return 'UNKNOWN NAME %r; closest new names: %s' % (self.name, ', '.join(self.closest) or 'none')

class OldName(Unknown):
    """an old name: history, not read (the owner 15:10 Berlin). .code is the code that took its place; closest[0] its new name."""
    def __init__(self, name, code, closest):
        Unknown.__init__(self, name, closest); self.code = code
    def __str__(self):
        return 'OLD NAME %r is history, not read; its new name: %s (%s); closest new names: %s' % (
            self.name, self.closest[0], self.code, ', '.join(self.closest[1:]) or 'none')

class Catalog:
    def __init__(self, metrics=METRICS, old_to_new=OLD_TO_NEW):
        self.metrics_path, self.old_path = metrics, old_to_new
        self.sha16 = _sha16(metrics); self.old_sha16 = _sha16(old_to_new) if os.path.exists(old_to_new) else '-'
        self.lines = {}; self.by = {}; self.how = {}; self.old = {}; self.label = {}
        for r in _rows(metrics):
            c = r['code']
            if c in self.lines:
                raise ValueError('code %s twice in %s' % (c, metrics))
            self.lines[c] = r
        for c, r in self.lines.items():                       # the new names: code, short (+ a STANDING row's kept name)
            for name, how in ((c, 'code'), (r.get('short', ''), 'short')):
                if name:
                    self._add(name, c, how)
            if r.get('name_status') == 'STANDING' and r.get('card_name'):
                self._add(r['card_name'], c, 'standing name')
        for c, r in self.lines.items():                       # any other card name is a label, not a name
            cn = r.get('card_name', '')
            if cn and cn not in self.by:
                self.label.setdefault(cn, c)
        if os.path.exists(old_to_new):                          # old names: history and lookup only
            for r in _rows(old_to_new):
                o, c = r['old'], r['code']
                if c not in self.lines:
                    raise ValueError('old name %s points at %s, not a catalog code' % (o, c))
                if self.old.get(o, c) != c:
                    raise ValueError('old name %r on two codes: %s and %s' % (o, self.old[o], c))
                self.old[o] = c
        self.lower = {}
        for name, c in self.by.items():
            self.lower.setdefault(name.lower(), set()).add(c)
        self.old_lower = {}
        for o, c in self.old.items():
            self.old_lower.setdefault(o.lower(), set()).add(c)
        self._names = sorted(self.by)

    def _add(self, name, code, how):
        prev = self.by.get(name)
        if prev is not None and prev != code:
            raise ValueError('name %r means two codes: %s and %s' % (name, prev, code))
        if prev is None:
            self.by[name] = code; self.how[name] = how

    def new_name(self, code):
        return self.lines[code].get('short') or code

    def resolve(self, name):
        """-> (code, how) for a new name: exact first, then one case-insensitive match. An old name -> OldName; else Unknown."""
        if name in self.by:
            return self.by[name], self.how[name]
        cs = self.lower.get(name.lower(), set())
        if len(cs) == 1:
            return next(iter(cs)), 'case-insensitive'
        close = difflib.get_close_matches(name, self._names, n=3, cutoff=0.6)
        olds = {self.old[name]} if name in self.old else self.old_lower.get(name.lower(), set())
        if not olds and name in self.label:                # a card label (not an old name): refused, its short first
            first = self.new_name(self.label[name])
            raise Unknown(name, [first] + [x for x in close if x != first][:3])
        if len(olds) == 1:
            c = next(iter(olds)); first = self.new_name(c)
            raise OldName(name, c, [first] + [x for x in close if x != first][:3])
        raise Unknown(name, close)

    def lookup_old(self, old):
        """the code that took an old name's place (history; reading is by new name only)"""
        return self.old[old]

    def card(self, name):
        code, how = self.resolve(name)
        return self.lines[code], how

    def line(self, code, hidden_note=True):
        """one line, at most 400 characters: code, short, unit, step, kind, build, meaning"""
        r = self.lines[code]
        s = '%s | %s | %s | %ss | %s | %s | %s' % (code, r.get('short', ''), r.get('unit', ''), r.get('step_s', ''), r.get('kind', ''),
                                                  r.get('build', ''), r.get('meaning', ''))
        return s if len(s) <= LINE_MAX else s[:LINE_MAX - 3] + '...'

    def find(self, words, n=10, hidden=False):
        """codes whose code, names, meaning or old names (lookup) hold every word (case-insensitive), best first;
        HIDDEN rows only when hidden=True"""
        ws = [w.lower() for w in re.findall(r'[A-Za-z0-9_.]+', words)]
        out = []
        for c, r in self.lines.items():
            if not hidden and r.get('search', '').startswith('HIDDEN'):
                continue
            hay = ' '.join((c, r.get('short', ''), r.get('card_name', ''), r.get('meaning', ''), r.get('old_names', ''))).lower()
            if all(w in hay for w in ws):
                names = ' '.join((c, r.get('short', ''), r.get('card_name', ''))).lower()
                out.append((-sum(w in names for w in ws), c))
        return [c for _, c in sorted(out)[:n]]
