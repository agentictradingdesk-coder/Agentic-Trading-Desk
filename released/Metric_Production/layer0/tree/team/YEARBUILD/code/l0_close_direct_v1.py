#!/usr/bin/env python3
"""l0_close_direct_v1.py (LAYERS, 20 Oct 2026, PAPER F258; kanban Y2 W2; ARCH 14 rev 22, 22a; W2 list team/LAYERS/notes/reviews/
Y2_W2_CLOSE_DIRECT_DAY_V2.md): the TWO close steps a direct day (20 Jul on: members write BASE.<G> and TAIL.<G> into the day's STAGE
through team/YEARBUILD l0b_write_v3) adds to day_build's pool close (closeday). Every other close step is unchanged.

  'parts index' (right before 'seal'): for every member P of the plan, the stage holds BASE.<P> and TAIL.<P> (index.json each), BASE's
      index sha16 = parts/<P>.manifest.tsv's file_sha16, and its 'file' is lab_days' day=<D>/BASE.<P>/index.json (the path publish makes);
      no other part is staged (EXTRA); a writer's '.tmp_' folder is not a part. ALL is checked before anything is written; then each
      index.json is copied (new files only; an equal copy there is kept, another one REFUSED) into <l0b day>/parts_index/<part>/index.json.
      So the SEAL (l0b_seal_v1, unchanged) lists every part's index with its sha16, in the 'path size sha16' lines sched_v1's seal_state
      reads, and the seal check re-hashes them.
  'publish' (LAST: closeday runs it after final_days): each staged part's index = its parts_index copy (else REFUSED by name, nothing
      moved), then l0b_write_v3.publish_day(stage, lab_days, D): one rename a part, its own refusals (D-1 still staged, two disks,
      BASE with BASE.<G>, another part there). Without the parts index step: REFUSED (publish only what the SEAL names).

USE (day_build_v59's closeday, on DB2_DIRECT=1): st = direct_steps(D, l0b_day, stage, lab_days, members, close_steps36(...), py, me); after
final_days, run publish_cmd(D, stage, lab_days, l0b_day, py, me). CLI:
  python3 -B l0_close_direct_v1.py parts-index <D> <l0b day folder> <stage root> <lab_days> <members, comma>
  python3 -B l0_close_direct_v1.py publish <D> <stage root> <lab_days> <l0b day folder>
Exit 0 done, 2 REFUSED (said why), 1 a wrong call. Tests: tests/test_l0_close_direct_v1.py C1 to C13 (written first; C12, C13 = TREE's
W2 items 15:14:22Z: a copy is written under a .tmp_ name then renamed; publish refuses a part the SEAL names that is neither staged nor
already in lab_days with the same bytes)."""
import csv, hashlib, os, sys

INDEX = 'parts_index'


class Refused(Exception):
    """a close step refused, named; nothing written or moved"""


def _sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _staged(stage, D):
    sd = os.path.join(stage, 'day=%s' % D)
    if not os.path.isdir(sd):
        return []
    return sorted(p for p in os.listdir(sd) if '.tmp_' not in p and os.path.isfile(os.path.join(sd, p, 'index.json')))


def _manifest(l0_day, P):
    p = os.path.join(l0_day, 'parts', P + '.manifest.tsv')
    if not os.path.isfile(p):
        raise Refused('%s: member %s has no parts/%s.manifest.tsv in %s' % (os.path.basename(l0_day), P, P, l0_day))
    rows = list(csv.DictReader(open(p), delimiter='\t'))
    if len(rows) != 1:
        raise Refused('%s: parts/%s.manifest.tsv holds %d rows, not 1' % (os.path.basename(l0_day), P, len(rows)))
    return rows[0]


def _base_index(l0_day, P):
    """r2 (LAYERS 20 Oct, Y5 J20261123): l0b_write_v3 ed5 keeps v2's manifest for a KEPT group (the text file, its sha16: by coin and day
    complete read it) and names the BASE.<P> index in parts/<P>.inputs.tsv row 'base_index' (path, sha16); None when there is no such row"""
    p = os.path.join(l0_day, 'parts', P + '.inputs.tsv')
    if not os.path.isfile(p):
        return None
    rows = [r for r in csv.DictReader(open(p), delimiter='\t') if r.get('kind') == 'base_index']
    if len(rows) > 1:
        raise Refused('%s: parts/%s.inputs.tsv holds %d base_index rows, not 1' % (os.path.basename(l0_day), P, len(rows)))
    return rows[0] if rows else None


def parts_index(D, l0_day, stage, lab_days, members):
    """-> the parts indexed (sorted). Checks everything first, then copies; refused by name"""
    D = str(D); members = list(members)
    if not members:
        raise Refused('%s: no member in the plan' % D)
    staged = _staged(stage, D); want = sorted(['BASE.%s' % P for P in members] + ['TAIL.%s' % P for P in members])
    errs = []
    for P in members:
        for k in ('BASE', 'TAIL'):
            if '%s.%s' % (k, P) not in staged:
                errs.append('%s.%s not staged in %s' % (k, P, os.path.join(stage, 'day=%s' % D)))
        try:
            m = _manifest(l0_day, P)
        except Refused as e:
            errs.append(str(e)); continue
        tail = os.path.join('day=%s' % D, 'BASE.%s' % P, 'index.json')
        bi = _base_index(l0_day, P)                                          # r2: l0b_write_v3 ed5's inputs row, else the manifest (ed4)
        bfile, bsha, bwhere = (bi['path'], bi['sha16'], 'inputs.tsv base_index') if bi else (m.get('file'), m.get('file_sha16'), 'manifest')
        if os.path.normpath(bfile or '') != os.path.normpath(os.path.join(lab_days, tail)):
            errs.append('%s: the %s file %r is not lab_days\' %s (the path publish makes)' % (P, bwhere, bfile, os.path.join(lab_days, tail)))
        ix = os.path.join(stage, tail)
        if os.path.isfile(ix) and _sha16(ix) != bsha:
            errs.append('BASE.%s: the staged index sha16 %s is not the %s %s' % (P, _sha16(ix), "manifest's file_sha16" if bwhere == 'manifest' else 'inputs.tsv base_index sha16', bsha))
    extra = [p for p in staged if p not in want]
    if extra:
        errs.append('EXTRA parts staged for no member of the plan: %s' % ', '.join(extra))
    plan = []
    for p in want:
        src = os.path.join(stage, 'day=%s' % D, p, 'index.json'); dst = os.path.join(l0_day, INDEX, p, 'index.json')
        if not os.path.isfile(src):
            continue
        if os.path.lexists(dst):
            if not os.path.isfile(dst) or open(dst, 'rb').read() != open(src, 'rb').read():
                errs.append('%s: %s is there with other bytes' % (p, dst))
                continue
            plan.append((src, dst, False))
        else:
            plan.append((src, dst, True))
    if errs:
        raise Refused('%s parts index REFUSED, nothing copied: %s' % (D, '; '.join(errs)))
    for src, dst, new in plan:
        if new:                                                                     # TREE W2 item 1: a .tmp_ name then one rename, so a
            os.makedirs(os.path.dirname(dst), exist_ok=True)                        # crash never leaves a partial copy under the real name
            tmp = '%s.tmp_%d' % (dst, os.getpid())
            with open(tmp, 'wb') as fh:
                fh.write(open(src, 'rb').read())
            if os.path.lexists(dst):
                raise Refused('%s appeared while copying (another close?): refused, %s left' % (dst, tmp))
            os.rename(tmp, dst)
    return want


def publish(D, stage, lab_days, l0_day, W3=None):
    """-> the parts moved: each staged part's index = its parts_index copy (what the SEAL names), then l0b_write_v3.publish_day"""
    D = str(D)
    if W3 is None:
        import l0b_write_v3 as W3
    idir = os.path.join(l0_day, INDEX)
    if not os.path.isdir(idir):
        raise Refused('%s publish REFUSED: no parts index step in %s (publish only what the SEAL names), nothing moved' % (D, l0_day))
    named = sorted(p for p in os.listdir(idir) if os.path.isfile(os.path.join(idir, p, 'index.json')))
    errs = []; staged = _staged(stage, D)
    for p in named:                                                                 # TREE W2 item 2: every part the SEAL names is staged,
        c = open(os.path.join(idir, p, 'index.json'), 'rb').read()                   # or already in lab_days with the same bytes (a rerun)
        lp = os.path.join(lab_days, 'day=%s' % D, p, 'index.json')
        if p not in staged and not (os.path.isfile(lp) and open(lp, 'rb').read() == c):
            errs.append('%s is named by the parts index (the SEAL) but neither staged nor in lab_days with those bytes' % p)
    for p in staged:
        c = os.path.join(idir, p, 'index.json')
        if p not in named:
            errs.append('%s staged but not in the parts index' % p)
        elif open(c, 'rb').read() != open(os.path.join(stage, 'day=%s' % D, p, 'index.json'), 'rb').read():
            errs.append('%s: the staged index changed after the parts index step' % p)
    if errs:
        raise Refused('%s publish REFUSED, nothing moved: %s' % (D, '; '.join(errs)))
    if not staged:
        return []                                                                    # every named part already published: a rerun
    try:
        return W3.publish_day(stage, lab_days, D)
    except W3.Refused as e:
        raise Refused('%s publish REFUSED by publish_day: %s' % (D, e))


def direct_steps(D, l0_day, stage, lab_days, members, steps, py=None, me=None):
    """closeday's step list with 'parts index' inserted right before 'seal'; the rest unchanged"""
    names = [n for n, c in steps]
    if 'seal' not in names:
        raise Refused('%s: the close has no seal step: the parts index goes right before it' % D)
    py = py or sys.executable; me = me or os.path.abspath(__file__)
    i = names.index('seal')
    return list(steps[:i]) + [('parts index', [py, '-B', me, 'parts-index', str(D), l0_day, stage, lab_days, ','.join(members)])] + list(steps[i:])


def publish_cmd(D, stage, lab_days, l0_day, py=None, me=None):
    """the command closeday runs AFTER final_days on a direct day"""
    return [py or sys.executable, '-B', me or os.path.abspath(__file__), 'publish', str(D), stage, lab_days, l0_day]


def main(a):
    try:
        if len(a) == 6 and a[0] == 'parts-index':
            r = parts_index(a[1], a[2], a[3], a[4], [x for x in a[5].split(',') if x])
            print('PARTS INDEX %s: %d parts checked and indexed in %s' % (a[1], len(r), os.path.join(a[2], INDEX)), flush=True); return 0
        if len(a) == 5 and a[0] == 'publish':
            r = publish(a[1], a[2], a[3], a[4])
            print('PUBLISHED %s: %d parts moved into %s: %s' % (a[1], len(r), a[3], ' '.join(r)), flush=True); return 0
    except Refused as e:
        print('REFUSED: %s' % e, flush=True); return 2
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
