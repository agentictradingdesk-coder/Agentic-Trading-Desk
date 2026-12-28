#!/usr/bin/env python3
"""prod_WORDS_v18.py (BED for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 18 = edition 17 (prod_WORDS_v17.py 4f308081e5545895, its
text whole) with ONE change: L05's module is pinned IN THE CODE, by its constant path (MODULE_PATH, ${DATA_DRIVE}/judge_scratch/work_L05/code/words_rules_l05_v3.py)
and its sha16 (MODULE_PIN d84b37e5ae81e800), and loaded by that constant path, so the import guard names the file and scans it like an
import (day_build edition 37 (N)); edition 17 loaded the path the environment gave (N10_MODULE): 'a dynamic load it cannot name', a STOP
of the guard (BED's dry run of the install, 8 Oct 22:0xZ). N10_MODULE and N10_MODULE_SHA16, when set, must name that same file and
sha16, else STOP. Every row, name and value edition 17's (T3). EDITION 17'S DOCSTRING:
prod_WORDS_v17.py (BED for the JUDGE, 8 Oct 2026; N10; the JUDGE 20:59:35Z: ONE VERSION A DAY). PAPER F258. EDITION 17 = edition
16 (prod_WORDS_v16.py 14c08fe69340c0ed, its text whole) with ONE change: the inputs are edition 6 (inputs_n10_v6: D ITSELF read
through d_root, the pool's links root WRD_L0B, each part of D checked against its own parts/<P>.manifest.tsv in place of D's SEAL;
the days before D by their SEAL as before), handed by n10_day(D, root, d_root); d_root None: edition 16's inputs exactly. So inside
a pool WORDS reads LEVELS, FIFTHS and E1 of its OWN version. EDITION 16'S DOCSTRING:
prod_WORDS_v16.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 16 = edition 15 (prod_WORDS_v15.py 272f5f99722e3f39, its
text whole) with ONE change: the inputs are edition 5 (inputs_n10_v5: the fill folder chosen by D's sealed '.n' and '.n_empty' counts,
since D's final does not name the fill files: job 10117; edition 4 stopped there, job 10114). EDITION 15'S DOCSTRING:
prod_WORDS_v15.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 15 = edition 14 (prod_WORDS_v14.py ca37ab57b5ba8275, its
text whole) with ONE change: the inputs are edition 4 (inputs_n10_v4: a fires-base percent population is the producer's FILL value at every
engine fire of the 14 days before D, each fill file checked by the sha16 D's sealed LEVELS names; edition 3 read LEVELS' fire rows, which
are grades: job 10110, SCALE_MISMATCH). The fill root: N10_FILL_ROOT (default ${DATA_DRIVE}/judge_scratch/work_LV5/fill). EDITION 14'S
DOCSTRING:
prod_WORDS_v14.py (LAYERS for the JUDGE, 8 Oct 2026; N10 'ONE DEFINITION, TWO MOMENTS', the JUDGE 14:46:52Z (18), 15:12:58Z (B),
15:54:29Z, 15:57:47Z, 16:09:16Z (1)). PAPER F258. EDITION 14 = edition 13 (prod_WORDS_v13.py e02da6fd9de8fdad, imported whole by its
sha16: every rule, row, name and order of its day(), at(), truth(), columns(), stamp_rows()) with THE MARKET WORDS OF L05's MODULE AT
EVERY MINUTE END OF D:
  n10_day(D, root)   for each of the 1,440 minute ends P of D and each family F the module writes (its FAMILIES), the module's own
                     family_rows(M, values, scales, floors, F, P=P): F, F.nostate_off, F.nums, F/<label> per rule, on MARKET; the
                     values each measure's own row at P (inputs_n10_v2 from D's sealed final), the scales D's own LEVELS and FIFTHS
                     rows, the floors the module's floors_of_day on the percent populations, MOVING's ratio the module's move_range
                     (one definition). A module with no move_range(): MOVING is NOT written here (edition 13's MOVING stands, named
                     in the manifest 'MOVING: edition 13, the module has no move_range'); never a ratio computed here.
  REPLACES           edition 13's MOVING names that the module writes (MOVING, MOVING.nostate_off, MOVING.nums, MOVING/<label>):
                     the values change, the names stay; MOVING.firenorm_off stays edition 13's (a variant the module does not write).
                     Every other edition 13 name is untouched. A module name that edition 13 writes for ANOTHER meaning (TREND)
                     is refused: the module must write TREND-LEG (the JUDGE 16:09:16Z (1)).
  manifest_lines     the module file and sha16, the inputs builder and sha16, every part read (part@final sha16), the floors with
                     their sources, the inputs' notes
A family where no rule holds and none is else: the module's STOP (ValueError naming F and P), never an empty."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.environ.get('WRD_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
if not os.path.isdir(CODE):
    CODE = CODE.replace('${HOME_DIR}/dev', os.path.expanduser('~/mnt/dev'))
for p in (HERE, CODE):
    if p not in sys.path:
        sys.path.insert(0, p)
import prod_WORDS_v13 as E13                                                                 # edition 14: edition 13 whole
import inputs_n10_v6 as IN                                                                  # edition 17: inputs edition 6, D through d_root
WRAPS = {'prod_WORDS_v13.py': 'e02da6fd9de8fdad', 'inputs_n10_v2.py': None}
MODULE = os.environ.get('N10_MODULE')                                                        # the module file, set by the driver
FILL_ROOT = os.environ.get('N10_FILL_ROOT', '${DATA_DRIVE}/judge_scratch/work_LV5/fill')     # edition 15: the fills LEVELS read
MODULE_SHA16 = os.environ.get('N10_MODULE_SHA16')                                            # its sha16, pinned in the job
MODULE_PATH = '${DATA_DRIVE}/judge_scratch/work_L05/code/words_rules_l05_v3.py'   # edition 18: the module pinned in the code
MODULE_PIN = 'd84b37e5ae81e800'                                                              # edition 18: its sha16
US, MIN = 1000000, 60000000
FIRE_NAMES_OF_E13 = ('TREND',)                                                               # edition 13 families of another meaning


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


if sha16(E13.__file__) != WRAPS['prod_WORDS_v13.py']:
    raise ImportError('prod_WORDS_v13.py is %s, not %s' % (sha16(E13.__file__), WRAPS['prod_WORDS_v13.py']))


def module():
    """L05's module, by its path and sha16 (both given; else STOP)"""
    if (MODULE or MODULE_PATH) != MODULE_PATH or (MODULE_SHA16 or MODULE_PIN) != MODULE_PIN:     # edition 18: the job may name only the pin
        raise IN.Stop('edition 18 pins L05\'s module in its code (%s %s); the job names %s %s' % (MODULE_PATH, MODULE_PIN, MODULE, MODULE_SHA16))
    if sha16(MODULE_PATH) != MODULE_PIN:
        raise IN.Stop('%s is %s, not %s' % (MODULE_PATH, sha16(MODULE_PATH), MODULE_PIN))
    import importlib.util
    sp = importlib.util.spec_from_file_location('n10_module', '${DATA_DRIVE}/judge_scratch/work_L05/code/words_rules_l05_v3.py')   # edition 18: the constant path
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for F in m.FAMILIES:
        if F in FIRE_NAMES_OF_E13:
            raise IN.Stop('the module writes %s, a name edition 13 holds for another meaning (rule: TREND-LEG)' % F)
    return m


def n10_day(D, root, d_root=None):
    """({name: [1,440 rows]}, [manifest lines]) of the module's families at every minute end of D (edition 17: d_root, the links root
    D itself is read through, by its parts' manifests; None: D's sealed final)"""
    W = module(); M = W.load(); MAP = W.MAP
    X = IN.build(D, root, M, MAP, FILL_ROOT, d_root)
    scales = {m: W.scale_of(MAP[m][1], MAP[m][2], X['scales'][m]) for m in X['scales']}
    floors = W.floors_of_day(M, scales, X['pops'])
    fams = [F for F in W.FAMILIES if F != 'MOVING' or hasattr(W, 'move_range')]
    mr = 'move_range_1h_x7d' in MAP and 'MOVING' in fams
    if mr:
        base = [r for d in sorted(X['c7s06']) if d != D for r in X['c7s06'][d]]
        today = X['c7s06'].get(D)
        if today is None:
            raise IN.Stop('%s: no C7 S06 of D' % D)
    d0 = IN.d0(D); out = {}
    for k in range(1440):
        P = d0 + k * MIN
        vals = {m: X['values'][m][k] for m in X['values']}
        if mr:
            vals['move_range_1h_x7d'] = W.move_range(today[k], base, P)
        for F in fams:
            for n, r in W.family_rows(M, vals, scales, floors, F, P=P).items():
                out.setdefault(n, []).append(r)
    man = ['%s@%s' % (os.path.basename(MODULE_PATH), MODULE_PIN), 'inputs_n10_v6.py@%s' % sha16(IN.__file__),
           'prod_WORDS_v18.py@%s' % sha16(os.path.abspath(__file__))] + X['manifest']
    man += ['floor %s %s %s %s' % (k, v[0], v[1] or '', v[2]) for k, v in sorted(floors.items())]
    man += ['note %s' % n for n in X['notes']]
    if 'MOVING' in W.FAMILIES and 'MOVING' not in fams:
        man.append('MOVING: edition 13, the module has no move_range')
    return out, man


def merge(e13_out, n10_out):
    """edition 13's rows with the module's families in: a name both write is replaced only for MOVING's names (values change, names
    stay); any other overlap STOPS; MOVING.firenorm_off kept as edition 13's"""
    out = dict(e13_out)
    for n, rows in n10_out.items():
        if n in out and n.split('/')[0].split('.')[0] != 'MOVING':
            raise IN.Stop('%s: written by edition 13 and by the module' % n)
        out[n] = rows
    lost = [n for n in e13_out if n.split('/')[0].split('.')[0] == 'MOVING' and n not in n10_out and n != 'MOVING.firenorm_off']
    if lost and 'MOVING' in n10_out:
        raise IN.Stop('edition 13 MOVING names the module does not write: %s' % lost)
    return out


for _k, _v in list(vars(E13).items()):                                                       # every other name of edition 13, handed through
    if not _k.startswith('__') and _k not in globals():
        globals()[_k] = _v
del _k, _v
