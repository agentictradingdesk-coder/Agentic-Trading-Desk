#!/usr/bin/env python3
"""shape_speed_v4.py (A1E for the JUDGE, 7 Oct 2026 16:5xZ) = shape_speed_v3.py e23e279e0c0516fb (never installed) with ONE more case: day D already in the cache in its D-1 FORM (made by the build of D+1: fires, fire values and fire sources None) and now built as D (a rebuild of an earlier day after a later one): when the A1 edition, the minute rows and the manifest of the two are equal, the D-1 form is moved aside (mv, never deleted, never written over: <cache>/_superseded/SHAPEA1_<day>.<its sha16>.pkl and .json) and the D form written; any other difference stops as in v3. v3: shape_speed_v3.py (A1E for the JUDGE, 7 Oct 2026 16:4xZ; FOR A1E 16:32:29Z (2): a day is built more than once) = shape_speed_v2.py 4706cac5ab38e5a4 with ONE change in prep(): a day already in the cache is never a stop by itself. v2 recomputed day D always and opened SHAPEA1_<D>.pkl with x, so the second build of a day (20 Jul r10, after r9) stopped with FileExistsError. Now the pickle is made in memory first; if SHAPEA1_<day>.pkl is there with THE SAME bytes (sha16) it is kept as it is (its json written only if missing); if it is there with OTHER bytes the member stops (the 5 SHAPE members read that file by its name: other values for the same day must not be read silently; the message names both sha16). Nothing is written over. v2: shape_speed_v2.py (A1E for the JUDGE, 7 Oct 2026 13:4xZ; FOR A1E 13:23:53Z (1): LEVELS 122 s to 60 s at most) = shape_speed_v1.py 7fc1a35ce5205f55 with ONE addition to prep(): A1's day() of each day it computes is also kept as LEVELS's own A1 cache entry, A1day_<day>_<LEVELS input key>.pkl.gz in LEVELS's cache folder (work_LV4/cache_a1, or the folder given), through LEVELS's own A1Source._keep (its name, key, format and filter A1SET; never over a file): LEVELS then reads A1's day of D instead of computing it (89.4 s of its 122 s on 21 Jul r7, MIN8; job 9070: 1.6 s with the entry there, the day file's body the same). The kinds' main() is v1's, unchanged. v1: shape_speed_v1.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE: FOR A1E 11:05:18Z SHAPE_BURST 247 s cpu 413, SLOPE 173 s cpu 311,
TURN 151 s, TENURE 131 s, PCTL24H 104 s; FOR ALL 11:18:54Z: cut CPU seconds and memory, caching the main tool). DRAFT, not installed.
= work_A1E/sh2_common_v4.py (the installed common part of the 5 SHAPE drivers) with the producers, the values, the rows and the writer
unchanged, and THREE cuts measured on 21 Jul r7 (job 8834, SHAPE_BURST: A1 inputs 53.4 s, P4 second run 75.3 s, text pass 15.1 s of 247 s):
(1) THE SHAPE CACHE, made ONCE per day by prep() (the member PREP_SHAPE, after A1): A1's own day() of the day (through the one loader,
    as sh1_common_fid_v5.a1_inputs: every kind ran it for D and D-1, twice with the second run: 20 A1 days per build day), the minute rows
    of the 8 test inputs' settings and its manifest text; and on the build day the fire list and the fire values (A1's at() at every
    ruled fire, sh1_common_fid_v5.fire_values: run by BURST, TENURE and PCTL24H each). P1 (the cached rows of D against the built A1
    file of D, line for line) runs there once. <cache>/SHAPEA1_<day>.pkl and .json (opened 'x'; the json holds the pickle's sha16,
    A1's edition and sha16, the built A1 file's sha16 and P1's counts). A kind reads the caches of D and D-1 (the day before made its own
    as its D), checks each pickle's sha16, A1's edition as the loader gives it today and the built A1 file's sha16 against the json,
    and stops when one differs or is missing (nothing is remade inside a member).
(2) no P4 second run and no pass-1 text hash (the writer's own text_sha16 is the text; --full puts both back, for an install proof).
(3) P5 STAMPS on every fire row and on the minute rows of the first coin of every name (--full: every row, as v4).
Kept as v4: the fire list against the ruling, FIDMAP, P2 T5 hashes per input, the fire rows and the one-coin check, ABSENT, P3 T3 at the
fires, P6 FORM, the write (l0b_write_v1.write_day_file as the builder gives it), READBACK, the measure.
  prep:  python3 drive_shape_prep_v1.py <D> <job id> <cache>              (through drive_db2_ruled_v1.py, module sh1_common_fid_v5)
  kind:  python3 drive_shape_speed_<KIND>_v1.py <D> <job id> <root or -> --cache <cache> [--full] [--old <file>]"""
import gzip, hashlib, json, os, pickle, sys, time
SPEED = os.path.dirname(os.path.abspath(__file__))
WORK_A1E = os.path.dirname(os.path.dirname(SPEED))
if WORK_A1E not in sys.path:
    sys.path.insert(0, WORK_A1E)
import sh1_common_fid_v5 as C
import sh2_common_v4 as S2
C.WORK = '${DATA_DRIVE}/judge_scratch/work_A1E/speed/shape'   # L0_v1: the data stays on the WDBLACK; this job's links folder and FIDMAP in work_A1E/speed/shape
CODE = C.CODE
if CODE not in sys.path:
    sys.path.insert(0, CODE)
TESTS = C.TESTS; US = C.US; MIN = C.MIN; P = C.P; THIS = os.path.abspath(__file__)


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def a1_edition():
    import edition_loader_v1 as EL
    p = EL.path('A1')
    return os.path.basename(p), sha16(p)


LV_CACHE = '${DATA_DRIVE}/judge_scratch/work_LV4/cache_a1'                               # v2: LEVELS's A1 cache (its driver's cache_a1)


def prep(D, J, cache, workers=4, lv_cache=None):
    """THE PREP_SHAPE MEMBER: the caches of D-1 (when not there) and D; P1 on D"""
    links, n, miss = C.make_links(D, J, 'PREP'); os.environ['VOLAT_PACKS'] = links
    P('PACKS: %d links to the shared reader_v6 packs of %s to %s in %s; days with no shared pack: %s' % (n, C.plus(D, -3), D, links, miss or 'none'))
    import edition_loader_v1 as EL
    import prod_SHAPE_INPUT_v3 as I
    import paths_v1 as PT
    import l0b_write_v1 as W
    if PT.PACKS != links:
        sys.exit('STOP: paths_v1.PACKS is %s, not the links folder' % PT.PACKS)
    A = EL.load('A1'); ed = a1_edition(); sids = sorted(set(I.a1_setting(inp)[0] for inp in TESTS)); os.makedirs(cache, exist_ok=True)
    for day in (C.plus(D, -1), D):
        jp = os.path.join(cache, 'SHAPEA1_%s.json' % day)
        if os.path.exists(jp) and day != D:
            P('CACHE %s: there (%s)' % (day, json.load(open(jp))['pkl_sha16'])); continue
        t0 = time.time(); out, man = A.day(day, workers=workers)
        rows = {s: I.minute_rows(out[s]) for s in sids}
        LV = EL.load('LEVELS'); lsrc = LV.A1Source(cache=lv_cache or LV_CACHE); lname = 'A1day_%s' % day   # v2: LEVELS's entry
        lpath = lsrc._path(lname); there = os.path.exists(lpath)
        lsrc._keep(lname, ({k: v for k, v in out.items() if k in LV.A1SET}, man)); del out
        P('LEVELS A1 CACHE %s: %s' % (lpath, 'there already (kept as it is)' if there else 'written'))
        meta = dict(day=day, a1_edition=ed, sids=sids, rows={s: len(rows[s]) for s in sids}, seconds_a1=round(time.time() - t0, 1), made_by=[os.path.basename(THIS), sha16(THIS)])
        blob = dict(day=day, a1_edition=ed, rows=rows, man=man, fires=None, fvals=None, fire_srcs=None)
        if day == D:
            fires, srcs, nrows = C.fire_list(D, os.path.join(links, 'fire_list'))
            P('FIRES %s: %d CUSUM EXHAUSTION triggers (ruled %s) of %d engine rows' % (D, len(fires), C.RULED_FIRES.get(D), nrows))
            if len(fires) != C.RULED_FIRES.get(D):
                sys.exit('STOP: %d fires, the ruling says %s' % (len(fires), C.RULED_FIRES.get(D)))
            t1 = time.time(); fv = C.fire_values(fires, 6)
            blob.update(fires=fires, fvals=fv, fire_srcs=dict(srcs)); meta.update(fires=len(fires), seconds_fire_values=round(time.time() - t1, 1))
            keep = {inp: (rows[I.a1_setting(inp)[0]], [], '') for inp in TESTS}
            m, b, d, first, banner = C.input_check(D, keep)
            ap = os.path.join(W.root_dir(), D, 'A1.tsv.gz')
            meta.update(p1=dict(rows=m, built=b, differ=d, banner=banner, a1_file=os.path.realpath(ap), a1_file_sha16=sha16(ap)))
            P('P1 INPUTS %s: %d rows of the 8 A1 settings, the built A1 file %d (%s): %d differ %s' % (D, m, b, banner, d, first))
            if d:
                sys.exit('STOP: P1: the cache differs from the built A1 file; nothing written')
        pp = os.path.join(cache, 'SHAPEA1_%s.pkl' % day)
        b = pickle.dumps(blob, protocol=4); h = hashlib.sha256(b).hexdigest()[:16]               # v3: the bytes first, in memory
        if os.path.exists(pp):
            old = sha16(pp)
            if old != h:
                with open(pp, 'rb') as f:
                    prev = pickle.load(f)
                d1form = (day == D and prev.get('fires') is None and prev.get('fvals') is None and prev.get('a1_edition') == blob['a1_edition']
                          and prev.get('rows') == blob['rows'] and prev.get('man') == blob['man'])
                if not d1form:
                    sys.exit('STOP: %s is there with pickle %s and this build computes %s for the same day: the SHAPE members read it by name; nothing written' % (pp, old, h))
                sd = os.path.join(cache, '_superseded'); os.makedirs(sd, exist_ok=True)              # v4: the D-1 form moved aside, then the D form
                for src, ext in ((pp, 'pkl'), (jp, 'json')):
                    if os.path.exists(src):
                        dst = os.path.join(sd, 'SHAPEA1_%s.%s.%s' % (day, old, ext))
                        if os.path.exists(dst):
                            sys.exit('STOP: %s exists' % dst)
                        os.rename(src, dst)
                P('CACHE %s: its D-1 form %s (no fires) moved to %s; the D form written' % (day, old, sd))
            else:
                if not os.path.exists(jp):
                    meta['pkl_sha16'] = h
                    with open(jp, 'x') as f:
                        json.dump(meta, f, sort_keys=True, indent=1)
                P('CACHE %s: there already with the same pickle %s (kept as it is), computed again in %.1f s' % (day, h, time.time() - t0))
                continue
        with open(pp, 'xb') as f:
            f.write(b)
        meta['pkl_sha16'] = sha16(pp)
        if meta['pkl_sha16'] != h:
            sys.exit('STOP: %s written as %s, made as %s' % (pp, meta['pkl_sha16'], h))
        with open(jp, 'x') as f:
            json.dump(meta, f, sort_keys=True, indent=1)
        P('CACHE %s: made in %.1f s, %s, pickle %s' % (day, time.time() - t0, json.dumps({k: meta[k] for k in ('rows', 'seconds_a1')}), meta['pkl_sha16']))
    P('SELF-BUILT PACKS %s' % (C.self_built(links) or 'none'))


def load_cache(cache, day, ed):
    jp, pp = os.path.join(cache, 'SHAPEA1_%s.json' % day), os.path.join(cache, 'SHAPEA1_%s.pkl' % day)
    if not (os.path.exists(jp) and os.path.exists(pp)):
        sys.exit('STOP: no shape cache of %s in %s (PREP_SHAPE makes it)' % (day, cache))
    meta = json.load(open(jp))
    if sha16(pp) != meta['pkl_sha16']:
        sys.exit('STOP: the cache pickle of %s is %s, its json %s' % (day, sha16(pp), meta['pkl_sha16']))
    if list(meta['a1_edition']) != list(ed):
        sys.exit('STOP: the cache of %s was made by A1 %s, the loader gives %s' % (day, meta['a1_edition'], ed))
    with open(pp, 'rb') as f:
        return pickle.load(f), meta


def stamp_minutes_first(K, SH, D, inp, day_out, mt):
    """P5 (speed): the minute rows of the first coin of every name"""
    n = bad = 0
    for name, rows in day_out.items():
        if not rows:
            continue
        who = rows[0][0]; sub = [r for r in rows if r[0] == who]
        for x in SH.stamp_rows('ES.%s__%s:%s' % (inp, K, name), sub, mt, D):
            n += 1; bad += ((x['value'] is None) != (x['empty_reason'] is not None)) or x['known_at'] > x['as_of']
    return n, bad


def main(K, D, J, root=None, old=None, cache=None, full=False):
    t00 = time.time(); faults = []; T = dict(a1=0.0, day=0.0, fires=0.0, write=0.0)
    P('SHAPE SPEED %s %s job %s: start %s; common %s %s; FID common %s %s; full %s' % (K, D, J, C.utc(), THIS, sha16(THIS), C.__file__, sha16(C.__file__), full))
    links, n, miss = C.make_links(D, J, K); os.environ['VOLAT_PACKS'] = links
    P('PACKS: %d links to the shared reader_v6 packs of %s to %s in %s; days with no shared pack: %s' % (n, C.plus(D, -3), D, links, miss or 'none'))
    SH, PV = C.kind_modules(K)
    import prod_SHAPE_INPUT_v3 as I
    import paths_v1 as PT
    import l0b_write_v1 as W
    if PT.PACKS != links:
        sys.exit('STOP: paths_v1.PACKS is %s, not the links folder' % PT.PACKS)
    PV.PRODM = SH; producer = 'SHAPE_%s' % K; edition = os.path.abspath(SH.__file__)
    sids = [I.a1_setting(inp)[0] for inp in TESTS]
    if sids != sorted(sids):
        sys.exit('STOP: the inputs %s are not in the order of their settings' % sids)
    P('EDITION %s %s (day() and at() of %s); input layer %s; settings %s; prover %s' % (os.path.basename(edition), W.sha16(edition), SH.WRAPS[0], W.sha16(I.THIS), W.sha16(SH.SETTINGS), W.sha16(PV.__file__)))
    fires, srcs, nrows = C.fire_list(D, os.path.join(links, 'fire_list'))
    P('FIRES %s: %d CUSUM EXHAUSTION triggers (ruled %s) of %d engine rows; sources %s' % (D, len(fires), C.RULED_FIRES.get(D), nrows, ['%s@%s' % (os.path.basename(p), h) for p, h in srcs.items()]))
    if len(fires) != C.RULED_FIRES.get(D):
        sys.exit('STOP: %d fires, the ruling says %s' % (len(fires), C.RULED_FIRES.get(D)))
    P('FIRES against %s' % C.compare_fidmap(D, fires))
    P('FIDMAP %s' % C.write_fidmap(K, '%s_%s' % (D, J), fires))
    rec = C.recorded(D)
    ta = time.time(); ed = a1_edition(); cD, mD = load_cache(cache, D, ed); cM, mM = load_cache(cache, C.plus(D, -1), ed)
    keep = {inp: (cD['rows'][I.a1_setting(inp)[0]], cM['rows'][I.a1_setting(inp)[0]], I.manifest(inp, cD['man'], cM['man'])) for inp in TESTS}
    T['a1'] = time.time() - ta
    P('A1 %s and %s FROM THE CACHE (%s, %s): A1 %s %s, the 8 inputs %s in %.1f s' % (D, C.plus(D, -1), mD['pkl_sha16'], mM['pkl_sha16'], ed[0], ed[1],
      ['%s=%s:%d+%d' % (inp, I.a1_setting(inp)[0], len(keep[inp][0]), len(keep[inp][1])) for inp in TESTS], T['a1']))
    p1 = mD.get('p1') or {}; ap = os.path.join(W.root_dir(), D, 'A1.tsv.gz'); now = sha16(ap)
    P('P1 INPUTS %s (at PREP_SHAPE): %s rows of the 8 A1 settings, the built A1 file %s (%s): %s differ; the A1 file %s now %s, at PREP %s: %s' % (
      D, p1.get('rows'), p1.get('built'), p1.get('banner'), p1.get('differ'), ap, now, p1.get('a1_file_sha16'), 'THE SAME' if now == p1.get('a1_file_sha16') else 'DIFFERENT'))
    if p1.get('differ') != 0 or now != p1.get('a1_file_sha16'):
        faults.append('P1 inputs: the cache is not the built A1 file')
    if [F['fid'] for F in fires] != [F['fid'] for F in (cD['fires'] or [])]:
        sys.exit('STOP: the fire list differs from the cache of %s' % D)
    tf = time.time(); fvals = cD['fvals'] if K in C.FIRE_KINDS else [{} for F in fires]
    fire_out, per, sub = C.fire_rows(K, SH, fires, keep, fvals, subset_check=3); T['fires'] = time.time() - tf
    P('FIRE ROWS: %d rows, %d names, %d producer reads in %.1f s (fire values from the cache); one coin\'s rows against every coin\'s: %d reads, %d differ' % (
      sum(len(v) for v in fire_out.values()), len(fire_out), len(per), T['fires'], sub[0], sub[1]))
    if sub[1]:
        faults.append('the producer gives other rows on one coin\'s rows')
    a = C.absent_check(fires, per, keep)
    P('ABSENT: %d fire-inputs, %d disagree (a coin input gives no row exactly when A1 has no row of the coin); fires of coins off A1\'s roster: %d' % a)
    if a[1]:
        faults.append('absent rows disagree')
    hs = {}; dix = {}; need = set(); written = {}; F6 = []; n5 = b5 = nm = nf = 0
    for F in fires:
        m0 = C.m0_of(F['e'], D); need.add((F['coin'], m0)); need.add(('MARKET', m0))
    for inp, sid in zip(TESTS, sids):
        rows, rows_prev, mt = keep[inp]; t0 = time.time(); out = SH.day(D, inp, rows, rows_prev, mt)[0]; td = time.time() - t0; T['day'] += td
        hs[inp] = PV.digest(out); r = rec.get((K, inp))
        P('P2 T5 %s %s %s: day() %d rows, %d names in %.1f s, hash %s, recorded %s: %s' % (K, D, inp, sum(len(v) for v in out.values()), len(out), td, hs[inp], r,
          'NO_T5' if not r else ('EQUAL' if r == hs[inp] else 'DIFFERENT')))
        if r and r != hs[inp]:
            faults.append('P2 T5 differs for %s' % inp)
        if K not in C.FIRE_KINDS:
            dix[inp] = C.day_index(out, need)
        x, y = (S2.stamp_minutes if full else stamp_minutes_first)(K, SH, D, inp, out, mt); n5 += x; b5 += y
        part = S2.assemble(sid, out, fire_out); f6, p, q = S2.form_check(D, sid, part, I.whos(rows)); F6 += f6; nm += p; nf += q
        written.update(part)
        del out, part
    t5h = C.joined(hs); t5r = C.joined(dict((inp, rec[(K, inp)]) for inp in TESTS)) if rec else None
    P('P2 T5 %s %s: joined computed %s, recorded %s: %s' % (K, D, t5h, t5r, 'NO_T5' if not t5r else ('EQUAL' if t5h == t5r else 'DIFFERENT')))
    if K in C.FIRE_KINDS:
        n3, b3, v3, ex = C.t3_fire(K, PV, SH, D, fires, per, keep, fvals)
        P('P3 T3 AT THE FIRES %s %s: %d setting rows against the reading (fr_row), %d differ; %d variant rows (the producer only) %s' % (K, D, n3, b3, v3, ex))
    else:
        n3, b3, ex = C.t3_minute(K, D, fires, per, dix)
        P('P3 T3 AT THE FIRES %s %s: %d rows (every name) against the day() row of the last full minute, %d differ %s' % (K, D, n3, b3, ex))
    if b3:
        faults.append('P3 T3 differs')
    x, y = C.stamps(K, SH, D, fires, per, keep); n5 += x; b5 += y
    P('P5 STAMPS: %d rows stamped (%s), %d bad' % (n5, 'every row' if full else 'every fire row and the first coin\'s minute rows of every name', b5))
    if b5:
        faults.append('P5 stamps')
    P('P6 FORM: %d minute rows, %d fire rows, %d names; %d faults %s' % (nm, nf, len(written), len(F6), F6[:5]))
    if F6:
        faults.append('P6 form')
    if old:
        x, y, ob, F7 = S2.old_check(old, written)
        P('P7 TODAY\'S FIRE ROWS: %d rows with a fid here, %d rows in %s (%s; %s): %s %s' % (x, y, old, W.sha16(old), ob, 'EQUAL LINE FOR LINE' if not F7 else 'DIFFERENT', F7[:1]))
        faults += F7
    tb = sum(T.values()); P('BUILD: A1 inputs (cache) %.1f s, day() of the 8 inputs %.1f s, fire rows %.1f s: %.1f s; peak so far %s MB (self, child)' % (
        T['a1'], T['day'], T['fires'], tb, S2.peak_mb()))
    P('COUNTS %s' % S2.counts(written))
    th1 = None
    if full:
        th = time.time(); th1, nr1 = C.text_hash(producer, edition, D, written)
        h1, n1 = S2.hash_parts(producer, edition, D, (S2.part_of(written, sid) for sid in sids))
        P('TEXT pass 1: %d rows, text %s and %s (input by input): %s (%.1f s)' % (nr1, th1, h1, 'THE SAME' if (th1, nr1) == (h1, n1) else 'DIFFERENT', time.time() - th))
        if (th1, nr1) != (h1, n1):
            faults.append('the per-input text hash differs from the whole text hash')
        del keep, fvals, per, dix
        t2 = time.time(); keep2 = None
        fire2 = fire_out

        def again():
            for inp, sid in zip(TESTS, sids):
                rows = cD['rows'][sid]; rows_prev = cM['rows'][sid]; mt = I.manifest(inp, cD['man'], cM['man'])
                yield S2.assemble(sid, SH.day(D, inp, rows, rows_prev, mt)[0], fire2)
        h2, n2 = S2.hash_parts(producer, edition, D, again())
        P('P4 SECOND RUN (day() again from the cache): %d rows, text %s against %s: %s (%.1f s)' % (n2, h2, th1, 'THE SAME TEXT' if h2 == th1 else 'DIFFERENT', time.time() - t2))
        if h2 != th1:
            faults.append('P4 second run differs')
    if faults:
        P('FAULTS %s' % faults); P('SELF-BUILT PACKS %s' % C.self_built(links)); sys.exit('STOP: %d faults; nothing written' % len(faults))
    tw = time.time(); info = W.write_day_file(D, producer, edition, written, seconds=tb, t5_hash=t5h, t5_recorded=t5r, root=root); T['write'] = time.time() - tw
    P(info)
    if th1 is not None and info['text_sha16'] != th1:
        sys.exit('STOP: the written text %s is not the computed %s' % (info['text_sha16'], th1))
    P('READBACK %s' % (W.check(D, producer, root=root),))
    P('SELF-BUILT PACKS %s' % (C.self_built(links) or 'none'))
    mb = os.path.getsize(info['file']) / 1e6; sp, sc = S2.peak_mb()
    P('MEASURE %s %s: rows %d (minute %d, fire %d), names %d, coins %d, file %.1f MB; build %.1f s = A1 inputs (cache) %.1f + day() %.1f + fire rows %.1f + write %.1f; peak memory %d MB (this process), %d MB (largest finished child); job %.0f s' % (
        producer, D, info['rows'], nm, nf, info['names'], info['coins'], mb, tb + T['write'], T['a1'], T['day'], T['fires'], T['write'], sp, sc, time.time() - t00))
    P('VERDICT %s %s %s rows %d file_sha16 %s text_sha16 %s (%.0f s)' % (D, producer, info['verdict'], info['rows'], info['file_sha16'], info['text_sha16'], time.time() - t00))
