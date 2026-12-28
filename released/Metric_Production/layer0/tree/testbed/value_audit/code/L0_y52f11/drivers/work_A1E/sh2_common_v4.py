#!/usr/bin/env python3
# sh2_common_v4.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. = work_A1E/
# sh2_common_v3.py (6288f515699ec1ab) with ONLY: FID's common part sh1_common_fid_v5 (A1 through the loader, A1 at its minute ends, kind_modules());
# the producer and prover of a kind from C.kind_modules(K) (constant names) in place of importlib.import_module; the edition in the banner
# the file the loader gave; the input layer prod_SHAPE_INPUT_v3 (2 imports). Values unchanged. v3's text follows.
# sh2_common_v3.py (A1E for the JUDGE, 6 Oct 2026, board 1k; FOR A1E 18:17:21Z). PAPER F258. = work_A1E/sh2_common_v2.py (a277cfa4fd891e16) with ONLY
# the name of FID's common part changed: sh1_common_fid_v3 -> sh1_common_fid_v4 (work_A1E/sh1_common_fid_v4.py 613e6ec126411fc3: P1's A1 file
# from the build root, l0b_write_v1.root_dir()). WORK (links, FIDMAP) is this file's folder, work_A1E. v2's text follows.
# sh2_common_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = work_SH2/sh2_common_v1.py (a972148cb5bc45b5) with ONLY the
# name of FID's common part changed: sh1_common_fid_v2 -> sh1_common_fid_v3 (work_A1E/sh1_common_fid_v3.py 168acda94cbd9d8e: A1 through prod_A1_v2).
# WORK (links, FIDMAP) is this file's folder, work_A1E. SH2's text follows.
"""sh2_common_v1.py (SH2, the JUDGE lane, 5 Oct 2026). PAPER F258. Package SH2, board item 1t: the owner's RULED 1 of 5 Oct 2026, 17:10Z
(judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1): his ruling 4 REVERSED, the 5 shapes at every
one of the 1,440 minute ends of a day, per coin (a coin input) or for the market (a market input), as their cards define them, the fire
rows kept beside (fid=<fid> in their flags); staged: 20 Jul's 8 inputs (the 8 A1 makes, the cards' test inputs) first, built and measured.
The common part of the drivers work_SH2/drive_sh2_SHAPE_<KIND>_v1.py (KIND SLOPE, TURN, BURST, TENURE, PCTL24H; cards CARD_SHAPE_SLOPE_V5,
TURN_V4, BURST_V4, TENURE_V4, PCTL24H_V4, their rule 'the built day at every minute end'). No value is made here:
  THE MINUTE ROWS: the producer's day(D) rows of each input (prod_SHAPE_<KIND>_v2.day, edition 1's day(), unchanged), every setting and
    variant, for every coin the input's rows of D hold (a coin input) or MARKET (a market input), at each of the 1,440 minute ends of D
    (as_of_us = 00:00 of D + k minutes, k = 0 to 1,439, the input's own grid), each row as day() gives it; no fid (no fire's row).
  THE FIRE ROWS beside: FID's, made by FID's proven common part work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95; imported, never copied,
    its sha16 checked by the job): one per fire, input and name of at(), the fire's coin and t, fid=<fid> after the flags.
  One name for both, 'A1.<input setting>.<shape name>'; inside a name the minute rows first (day()'s order), then the fire rows (the fire
    list's order); the one writer (l0b_write_v1) sorts by name, coin, as_of_us and keeps that order inside a tie.
THE PROOF before the write (a fault stops the job: nothing written):
  P1 INPUTS, P2 T5, P3 T3 AT THE FIRES, ABSENT and the one-coin check: FID's own functions, unchanged.
  P5 STAMPS: every row, minute and fire, through the producer's stamp_rows (a fire row's entry its fire's t): 0 bad.
  P6 FORM: per name, the coins of the minute rows are the input's coins of D, each with exactly the 1,440 minute ends in order and no fid;
     every fire row one fid; the key (name, coin, as_of_us, fid) unique.
  P7 TODAY'S FIRE ROWS (old=<the day's file of FID's build>): the rows with a fid, as the writer prints them and in its order, equal that
     file's rows line for line: a reader keyed by (name, coin, as_of_us, fid) gets exactly today's fire rows.
  P4 SECOND RUN: A1's days, the fire values, day() and the fire rows again from the start, input by input, hashed in the writer's order
     (the per-input hash first checked equal to FID's whole-text hash on the first run): the same text.
THE MEASURE (printed): the seconds of each phase (A1 inputs; day() of the 8 inputs; fire values and rows; the write), rows and names, and
  the peak memory (resource maxrss of this process and of its largest finished child, MB).
  python3 drive_sh2_SHAPE_<KIND>_v1.py <D> <job id> <root or -> [--old <file>]   (inside a runner job; every pool under the __main__ guard)"""
import gzip, hashlib, os, resource, sys, time
WORK = '${DATA_DRIVE}/judge_scratch/work_A1E'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
FIDW = os.path.join(os.path.dirname(WORK), 'work_FID')
if FIDW not in sys.path:
    sys.path.insert(1, FIDW)
import sh1_common_fid_v5 as C
C.WORK = WORK                       # this job's links folder and FIDMAP in work_SH2 (C reads WORK when called); the recorded T5 stays SH1's
CODE = C.CODE
if CODE not in sys.path:
    sys.path.insert(0, CODE)
TESTS = C.TESTS; US = C.US; MIN = C.MIN; N = 1440; P = C.P


def peak_mb():
    k = 1 if sys.platform == 'darwin' else 1024                       # ru_maxrss: bytes on the Mac, kilobytes on Linux
    s = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * k / 2 ** 20
    c = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * k / 2 ** 20
    return round(s), round(c)


def assemble(sid, day_out, fire_out):
    """the written rows of one input setting sid, {l0b name: [row]}: day()'s rows of every name as day() gives them, then the fire rows of
    that name (fire_out: FID's {l0b name: [fire row]} of every input)"""
    out = {}
    for name in day_out:
        out['A1.%s.%s' % (sid, name)] = list(day_out[name])                       # M:minute_rows_as_day_gives_them
    pre = 'A1.%s.' % sid
    for lname in fire_out:
        if lname.startswith(pre):
            out.setdefault(lname, []).extend(fire_out[lname])                     # M:fire_rows_beside_after_the_minute_rows
    return out


def form_check(D, sid, part, coins):
    """P6 on one input's written rows: (faults, minute rows, fire rows)"""
    import l0b_fire_form_v1 as FF
    import prod_SHAPE_INPUT_v3 as I
    d0 = I.d0_of(D); grid = [d0 + k * MIN for k in range(N)]; F = []; nm = nf = 0
    for lname, rows in part.items():
        if not lname.startswith('A1.%s.' % sid):
            F.append('P6 %s: not a name of %s' % (lname, sid)); continue
        mins = {}; keys = set()
        for r in rows:
            try:
                f = FF.fid_of(r[6])
            except ValueError as e:
                F.append('P6 %s: %s' % (lname, e)); continue
            k = (r[0], r[1], f)
            if k in keys:
                F.append('P6 %s: the key %r twice' % (lname, k))
            keys.add(k)
            if f is None:
                mins.setdefault(r[0], []).append(r[1]); nm += 1
            else:
                nf += 1
        if set(mins) != set(coins):
            F.append('P6 %s: minute rows on %d coins, the input has %d: %s' % (lname, len(mins), len(coins), sorted(set(mins) ^ set(coins))[:5]))
        for who, ts in mins.items():
            if ts != grid:
                F.append('P6 %s %s: %d minute rows, not the 1,440 minute ends of D in order' % (lname, who, len(ts)))
    return F, nm, nf


def stamp_minutes(K, SH, D, inp, day_out, mt):
    """P5 on one input's minute rows (no entry: a minute row is no fire's): (stamped, bad)"""
    n = bad = 0
    for name, rows in day_out.items():
        for k in range(0, len(rows), 20000):
            for x in SH.stamp_rows('ES.%s__%s:%s' % (inp, K, name), rows[k:k + 20000], mt, D):
                n += 1; bad += ((x['value'] is None) != (x['empty_reason'] is not None)) or x['known_at'] > x['as_of']
    return n, bad


def fid_lines(written):
    """the rows with a fid as the writer prints them, in its order"""
    import l0b_write_v1 as W
    import l0b_fire_form_v1 as FF
    mine = [W._row(n, r) for n in written for r in written[n] if FF.fid_of(r[6]) is not None]
    mine.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
    return ['\t'.join(t) for t in mine]


def old_check(old, written):
    """P7: the rows with a fid against today's file of the day, line for line: (rows here, rows there, its banner, faults)"""
    import l0b_write_v1 as W
    mine = fid_lines(written)
    with gzip.open(old, 'rt', encoding='utf-8') as f:
        banner = f.readline().rstrip('\n'); header = f.readline().rstrip('\n').split('\t'); theirs = [l.rstrip('\n') for l in f]
    F = []
    if header != W.HEADER:
        F.append('P7 the old file has the header %r' % header)
    if mine != theirs:
        a, b = set(mine), set(theirs)
        F.append('P7 the fire rows are not today\'s: %d here, %d there, %d only here, %d only there; only here %r; only there %r' % (
            len(mine), len(theirs), len(a - b), len(b - a), sorted(a - b)[:1], sorted(b - a)[:1]))
    return len(mine), len(theirs), banner, F


def banner_of(producer, edition, D):
    import l0b_write_v1 as W
    return '# era TARDIS; l0b builder %s; producer %s %s %s; day %s' % (W.BUILDER_SHA16, producer, os.path.basename(edition), W.sha16(edition), D)


def hash_parts(producer, edition, D, parts):
    """the writer's text hash computed one input at a time: parts gives each input's {l0b name: [row]} in the order of the inputs' names
    (every name of an input sorts before every name of the next, so the parts' sorted rows one after the other are the writer's order)"""
    import l0b_write_v1 as W
    h = hashlib.sha256(); n = 0; last = None
    h.update((banner_of(producer, edition, D) + '\n' + '\t'.join(W.HEADER) + '\n').encode('utf-8'))
    for part in parts:
        rows = [W._row(nm, r) for nm in part for r in part[nm]]
        rows.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
        if rows and last is not None and rows[0][0] <= last:
            raise SystemExit('STOP: the parts are not in the writer\'s order (%s after %s)' % (rows[0][0], last))
        if rows:
            last = rows[-1][0]
        for k in range(0, len(rows), 20000):
            h.update(''.join('\t'.join(t) + '\n' for t in rows[k:k + 20000]).encode('utf-8'))
        n += len(rows)
        del rows
    return h.hexdigest()[:16], n


def part_of(written, sid):
    pre = 'A1.%s.' % sid
    return {n: written[n] for n in written if n.startswith(pre)}


def counts(written):
    """rows with a value and each empty reason, minute rows and fire rows apart"""
    t = {}
    for name, rs in written.items():
        for r in rs:
            k = ('FIRE' if 'fid=' in (r[6] or '') else 'MINUTE', 'VALUE' if r[2] is not None else r[5])
            t[k] = t.get(k, 0) + 1
    return sorted(t.items())


def main(K, D, J, root=None, old=None, fire_workers=6):
    t00 = time.time(); faults = []; T = dict(a1=0.0, day=0.0, fires=0.0, write=0.0)
    P('SH2 %s %s job %s: start %s; FID common part %s' % (K, D, J, C.utc(), C.__file__))
    links, n, miss = C.make_links(D, J, K); os.environ['VOLAT_PACKS'] = links
    P('PACKS: %d links to the shared reader_v6 packs of %s to %s in %s; days with no shared pack: %s' % (n, C.plus(D, -3), D, links, miss or 'none'))
    SH, PV = C.kind_modules(K)                                                           # v4: by constant names (sh1_common_fid_v5)
    import prod_SHAPE_INPUT_v3 as I
    import paths_v1 as PT
    import l0b_write_v1 as W
    if PT.PACKS != links:
        sys.exit('STOP: paths_v1.PACKS is %s, not the links folder' % PT.PACKS)
    PV.PRODM = SH; producer = 'SHAPE_%s' % K; edition = os.path.abspath(SH.__file__)     # v4: the edition the loader gave
    sids = [I.a1_setting(inp)[0] for inp in TESTS]
    if sids != sorted(sids):
        sys.exit('STOP: the inputs %s are not in the order of their settings' % sids)
    P('EDITION %s %s (day() and at() of %s); input layer %s; settings %s; prover %s; common %s; FID common %s' % (os.path.basename(edition),
      W.sha16(edition), SH.WRAPS[0], W.sha16(I.THIS), W.sha16(SH.SETTINGS), W.sha16(PV.__file__), W.sha16(os.path.abspath(__file__)), W.sha16(C.__file__)))
    fires, srcs, nrows = C.fire_list(D, os.path.join(links, 'fire_list'))
    P('FIRES %s: %d CUSUM EXHAUSTION triggers (ruled %s) of %d engine rows; sources %s' % (D, len(fires), C.RULED_FIRES.get(D), nrows, ['%s@%s' % (os.path.basename(p), h) for p, h in srcs.items()]))
    if len(fires) != C.RULED_FIRES.get(D):
        sys.exit('STOP: %d fires, the ruling says %s' % (len(fires), C.RULED_FIRES.get(D)))
    P('FIRES against %s' % C.compare_fidmap(D, fires))
    P('FIDMAP %s' % C.write_fidmap(K, '%s_%s' % (D, J), fires))
    rec = C.recorded(D)
    # PASS 1: the build (timed per phase), with its checks
    ta = time.time(); keep, sa, na, npa = C.a1_inputs(D); T['a1'] = time.time() - ta
    P('A1 %s and %s: %d and %d rows in %.1f s; the 8 inputs %s' % (D, C.plus(D, -1), na, npa, sa, ['%s=%s:%d+%d' % (inp, I.a1_setting(inp)[0], len(keep[inp][0]), len(keep[inp][1])) for inp in TESTS]))
    m, b, d, first, banner = C.input_check(D, keep)
    P('P1 INPUTS %s: %d rows of the 8 A1 settings, the built A1 file %d (%s): %d differ %s' % (D, m, b, banner, d, first))
    if d:
        faults.append('P1 inputs differ from the built A1 file')
    tf = time.time(); fvals = C.fire_values(fires, fire_workers) if K in C.FIRE_KINDS else [{} for F in fires]
    fire_out, per, sub = C.fire_rows(K, SH, fires, keep, fvals, subset_check=3); T['fires'] = time.time() - tf
    P('FIRE ROWS: %d rows, %d names, %d producer reads in %.1f s; one coin\'s rows against every coin\'s: %d reads, %d differ' % (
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
        x, y = stamp_minutes(K, SH, D, inp, out, mt); n5 += x; b5 += y
        part = assemble(sid, out, fire_out); f6, p, q = form_check(D, sid, part, I.whos(rows)); F6 += f6; nm += p; nf += q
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
    P('P5 STAMPS: %d rows stamped (minute rows and fire rows), %d bad' % (n5, b5))
    if b5:
        faults.append('P5 stamps')
    P('P6 FORM: %d minute rows, %d fire rows, %d names; %d faults %s' % (nm, nf, len(written), len(F6), F6[:5]))
    if F6:
        faults.append('P6 form')
    if old:
        x, y, ob, F7 = old_check(old, written)
        P('P7 TODAY\'S FIRE ROWS: %d rows with a fid here, %d rows in %s (%s; %s): %s %s' % (x, y, old, W.sha16(old), ob, 'EQUAL LINE FOR LINE' if not F7 else 'DIFFERENT', F7[:1]))
        faults += F7
    else:
        P('P7 TODAY\'S FIRE ROWS: no old file given')
    tb = sum(T.values()); P('BUILD pass 1: A1 inputs %.1f s, day() of the 8 inputs %.1f s, fire values and rows %.1f s: %.1f s; peak so far %s MB (self, child)' % (
        T['a1'], T['day'], T['fires'], tb, peak_mb()))
    P('COUNTS %s' % counts(written))
    th = time.time(); th1, nr1 = C.text_hash(producer, edition, D, written)
    h1, n1 = hash_parts(producer, edition, D, (part_of(written, sid) for sid in sids))
    P('TEXT pass 1: %d rows, text %s (FID\'s whole text) and %s (input by input, %d rows): %s (%.1f s)' % (nr1, th1, h1, n1, 'THE SAME' if (th1, nr1) == (h1, n1) else 'DIFFERENT', time.time() - th))
    if (th1, nr1) != (h1, n1):
        faults.append('the per-input text hash differs from the whole text hash')
    del keep, fvals, per, dix
    t2 = time.time(); keep2, sa2, _, _ = C.a1_inputs(D)
    fv2 = C.fire_values(fires, fire_workers) if K in C.FIRE_KINDS else [{} for F in fires]
    fire2, per2, _ = C.fire_rows(K, SH, fires, keep2, fv2)

    def again():
        for inp, sid in zip(TESTS, sids):
            rows, rows_prev, mt = keep2[inp]
            yield assemble(sid, SH.day(D, inp, rows, rows_prev, mt)[0], fire2)
    h2, n2 = hash_parts(producer, edition, D, again())
    P('P4 SECOND RUN: %d rows, text %s against %s: %s (%.1f s)' % (n2, h2, th1, 'THE SAME TEXT' if h2 == th1 else 'DIFFERENT', time.time() - t2))
    if h2 != th1:
        faults.append('P4 second run differs')
    del keep2, fv2, per2, fire2
    if faults:
        P('FAULTS %s' % faults); P('SELF-BUILT PACKS %s' % C.self_built(links)); sys.exit('STOP: %d faults; nothing written' % len(faults))
    tw = time.time(); info = W.write_day_file(D, producer, edition, written, seconds=tb, t5_hash=t5h, t5_recorded=t5r, root=root); T['write'] = time.time() - tw
    P(info)
    if info['text_sha16'] != th1:
        sys.exit('STOP: the written text %s is not the computed %s' % (info['text_sha16'], th1))
    P('READBACK %s' % (W.check(D, producer, root=root),))
    P('SELF-BUILT PACKS %s' % (C.self_built(links) or 'none'))
    mb = os.path.getsize(info['file']) / 1e6; sp, sc = peak_mb()
    P('MEASURE %s %s: rows %d (minute %d, fire %d), names %d, coins %d, file %.1f MB (%d bytes); build %.1f s = A1 inputs %.1f + day() %.1f + fire values and rows %.1f + write %.1f; peak memory %d MB (this process), %d MB (largest finished child); job %.0f s' % (
        producer, D, info['rows'], nm, nf, info['names'], info['coins'], mb, os.path.getsize(info['file']), tb + T['write'], T['a1'], T['day'], T['fires'], T['write'], sp, sc, time.time() - t00))
    P('VERDICT %s %s %s rows %d file_sha16 %s text_sha16 %s (%.0f s)' % (D, producer, info['verdict'], info['rows'], info['file_sha16'], info['text_sha16'], time.time() - t00))
