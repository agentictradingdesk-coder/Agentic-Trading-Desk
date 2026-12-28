#!/usr/bin/env python3
"""l0b_write_v3.py (TREE, kanban Y2; ADR-YEAR-03 = C, LAB1 12:26:31Z; ARCH 14 rev 22 signed 12:42:40Z): writer edition 3 of layer 0.
A member writes its group-day STRAIGHT INTO lab_days: no text day on disk. Same signature as v2's write_day_file plus lab_days, metrics,
prev_text_root. ONE typing, ONE hand-over: the group's text is built in memory exactly as v2 builds it (v1's _row, the same banner and
header, the same sort), then handed to team/YEARBUILD yrows_v1 as a MemDay of that one group: yrows' own parse (the pinned l0bin_v1, the
text re-made byte for byte), its codes by METRICS, coins by lab3.parts, its C1 tail of D-1; written through lab3.write as part BASE.<G>.
THE TAIL for D+1 (rev 22a, RULED LAB1 12:46:47Z; yrows ed. 8 write_tail): part TAIL.<G> of D holds the rows of D that yrows' tail rule (Block.tail) keeps for D+1's
00:00 to 01:00, as ROWS codes TAIL.<G>.<name> through lab3.write; D+1 reads them back by yrows.TailDay (LAYERS). D-1's source, in order:
TAIL.<G> of D-1 in lab_days; else D-1's sealed text day under prev_text_root (19 Jul for 20 Jul); else REFUSED by name, nothing written.
parts/<G>.inputs.tsv and parts/<G>.manifest.tsv are written as v2 (file = the BASE.<G> index, text_sha16 = the text's, as v2's).
USE (inside a runner job): import l0b_write_v3 as W3; (text= bytes: a sealed text day handed whole, for proofs only); W3.configure(...) (v2's); W3.write_day_file(day, G, edition, out, ..., lab_days=,
metrics=, prev_text_root=, coins= (the day's roster + MARKET for BASE.<G>; None: the group's own, lab3.parts.part_coins)). Tests: tests/test_y2_direct_v1.py Y1 to Y15 (each BASE.<G> = the text path's BASE, byte for byte).
ED 5 (LAYERS 20 Oct 20:5xZ, delegated by LAB1 20:48:14Z; Y5 J20261123's 20 Jul close FAIL 'SHA16 DIFFERS for A1'): a KEPT group's
manifest keeps v2's meaning (file = its text file, file_sha16 = that file's sha16), because the unchanged close steps by coin and day
complete check the text file against it; the BASE.<G> index (its lab_days path, its sha16) goes in parts/<G>.inputs.tsv row 'base_index'
(every direct group), which l0_close_direct_v1 r2's parts index checks. A group not kept: the manifest names the BASE index as ed4.
ED 4 (TREE 15:35:27Z): only a group with METRICS codes, not a table group (direct_group), is written as BASE.<G> + TAIL.<G>; any
other member (LEVELS, TRUTH_PATH, SHAPE_*, PREP_*, FIFTHS ...) writes v2's text exactly as today (v2's own function, info['direct']=False).
ED 2 (LAB1 14:46:39Z ruling (1)): a CONSUMED group (keep_text=, default KEEP_TEXT, the 9 groups other members read as text) ALSO gets
v2's text file <root>/<D>/<G>.tsv.gz, the same bytes as v2, written before its manifest; a hand-over only (the output stays BASE.<G>), kept
14 days then released by the close; restart keeps an equal one, another text there is refused before anything is written."""
import datetime, gzip, hashlib, io, json, os, sys, time
import l0b_write_v2 as V2

V1 = V2.V1
HEADER, MCOLS, sha16, root_dir, _row = V2.HEADER, V2.MCOLS, V2.sha16, V2.root_dir, V2._row
BUILDER_SHA16 = sha16(os.path.abspath(__file__))
configure, CONF, ICOLS, _file_row, _links_rows = V2.configure, V2.CONF, V2.ICOLS, V2._file_row, V2._links_rows
US = 1_000_000
KEEP_TEXT = frozenset({'C13', 'E2', 'COIN_C1', 'C7', 'D2', 'D3', 'C1', 'A6', 'A1'})   # LAB1 14:46:39Z (1), LAYERS 14:44:36Z: groups other
# members READ as text (the home's PRODUCER_EDITIONS '@P:k', COIN_C2's A1 of D-1): v2's text file kept for them, a hand-over only


class Refused(Exception):
    """a group-day not written, named"""


def _text(day, producer, ed, ed_sha, out):
    """v2's text bytes, in memory: (bytes, rows, names, coins, dups)"""
    rows = [_row(name, r) for name in out for r in out[name]]
    rows.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
    names = sorted(out); coins = sorted(set(t[1] for t in rows))
    dups = sum(1 for a, b in zip(rows, rows[1:]) if a[:3] == b[:3])
    banner = '# era TARDIS; l0b builder %s; producer %s %s %s; day %s' % (V2.BUILDER_SHA16, producer, os.path.basename(ed), ed_sha, day)
    body = ''.join(line + '\n' for line in [banner, '\t'.join(HEADER)] + ['\t'.join(t) for t in rows]).encode('utf-8')
    return body, rows, names, coins, dups


def _built(lab_days, day, part, key, sha):
    """True when part of day is built from THIS text (its index sources[key] = sha); a part built from another text: REFUSED by name"""
    p = os.path.join(lab_days, 'day=%s' % day, part, 'index.json')
    if not os.path.isfile(p):
        return False
    got = (json.load(open(p)).get('sources') or {}).get(key)
    if got != sha:
        raise Refused('%s %s already built from text %s, not this text %s: refused (a rebuild is the rebuild rule of ARCH 14.4, never here)'
                      % (day, part, got, sha))
    return True


def _prev_source(Y, lab_days, D, G, prev_text_root, stage_root=None):
    """D-1's source: TAIL.<G>(D-1) in the staging root first (LAYERS item B: cut 22 starts D's early members before D-1 is published),
    then in lab_days, then D-1's sealed text; else refused by name"""
    P = Y.prev_day(D)
    for r in ([stage_root] if stage_root else []) + [lab_days]:
        if os.path.isfile(os.path.join(r, 'day=%s' % P, 'TAIL.%s' % G, 'index.json')):
            return Y.TailDay(r, P, G), 'TAIL.%s of %s (%s)' % (G, P, 'staged' if r == stage_root else 'lab_days')
    if prev_text_root and os.path.isfile(os.path.join(prev_text_root, P, '%s.tsv.gz' % G)):
        return Y.TextDay(os.path.join(prev_text_root, P)), 'text %s/%s.tsv.gz' % (P, G)
    raise Refused('%s %s: day before %s has no TAIL.%s in %s and no text: refused, nothing written (a first day only by team/LAB3\'s '
                  'first-days list)' % (D, G, P, G, lab_days))


def direct_group(G, metrics=None):
    """True when group G is written in the one format (part BASE.<G>): METRICS holds a code G.<name> and G is not a whole-day table
    group (yrows TABLE_GROUPS); else the member writes v2's text exactly as today (LEVELS, TRUTH_PATH, SHAPE_*, PREP_*, FIFTHS ...).
    The close (l0_close_direct_v1) asks the same function which members have BASE.<G> and TAIL.<G> (TREE 15:35:27Z)."""
    import yrows_v1 as Y
    from lab3 import write as LW
    if G in Y.TABLE_GROUPS:
        return False
    cat = Y.read_catalog(metrics or LW.METRICS, LW)
    return any(c.startswith(G + '.') for c in cat)


def _gz(body):
    """v2's .tsv.gz bytes of body: the same GzipFile (no name, mtime 0, level 6) fed the same 20,000-line chunks as v2, cut at the
    newline offsets of body (no line list: LAYERS 15:13:14Z, a 12.6 M-row group held twice otherwise)"""
    bio = io.BytesIO(); mv = memoryview(body); a, n = 0, len(body)
    with gzip.GzipFile(filename='', mode='wb', fileobj=bio, mtime=0, compresslevel=6) as gz:
        while a < n:
            b, k = a, 0
            while k < 20000 and b < n:
                j = body.find(b'\n', b)
                b = n if j < 0 else j + 1; k += 1
            gz.write(mv[a:b]); a = b
    return bio.getvalue()


def _kept_text(path, sha):
    """True when the kept text is already there with THIS text (restart); another text there: REFUSED by name"""
    if not os.path.exists(path):
        return False
    with gzip.open(path, 'rb') as fh:
        got = hashlib.sha256(fh.read()).hexdigest()[:16]
    if got != sha:
        raise Refused('%s is there with text %s, not this text %s: refused, nothing written' % (path, got, sha))
    return True


def write_day_file(day, producer, edition_path, out, seconds=None, t5_hash=None, t5_recorded=None, root=None, lab_days=None,
                   metrics=None, prev_text_root=None, coins=None, stage_root=None, text=None, keep_text=None):
    """BASE.<G> and TAIL.<G> of day into lab_days, then (a KEPT group only: keep_text, default KEEP_TEXT) v2's text file
    <root>/<day>/<G>.tsv.gz, then parts/<G>.inputs.tsv and parts/<G>.manifest.tsv (as v2)"""
    t0 = time.time()
    if not (isinstance(day, str) and len(day) == 8 and day.isdigit()):
        raise ValueError('day is YYYYMMDD: %r' % (day,))
    if not lab_days:
        raise Refused('lab_days root not given: v3 writes the one format only')
    if isinstance(keep_text, (str, bytes)):
        raise TypeError('keep_text is a set of group names, not %r' % (keep_text,))
    keep = producer in (KEEP_TEXT if keep_text is None else frozenset(keep_text))
    import yrows_v1 as Y
    from lab3 import write as LW
    if not direct_group(producer, metrics):                                    # TREE 15:35:27Z: not a one-format group: v2 as today
        info = V2.write_day_file(day, producer, edition_path, out, seconds=seconds, t5_hash=t5_hash, t5_recorded=t5_recorded, root=root)
        info['direct'] = False
        return info
    ed = os.path.abspath(edition_path); ed_sha = sha16(ed)
    if text is None:
        body, rows, names, tcoins, dups = _text(day, producer, ed, ed_sha, out)  # tcoins: the text's own (LAB1 13:13:29Z item 1)
    else:                                                                      # a sealed text day handed whole (the 15:35Z proof only):
        body, rows, names, tcoins, dups = text, [None] * max(text.count(b'\n') - 2, 0), [], [], 0   # the same text, never re-made
    text_sha = hashlib.sha256(body).hexdigest()[:16]
    key = '%s/%s.tsv' % (day, producer)
    out_root = stage_root or lab_days                                          # LAYERS item A: staged, published by the close only
    base_done = _built(out_root, day, 'BASE.%s' % producer, key, text_sha) or (stage_root and _built(lab_days, day, 'BASE.%s' % producer, key, text_sha))
    tail_done = _built(out_root, day, 'TAIL.%s' % producer, key, text_sha) or (stage_root and _built(lab_days, day, 'TAIL.%s' % producer, key, text_sha))
    pfrom, rc, tix = 'BASE.%s already built' % producer, {}, {}
    tpath = os.path.join(root_dir(root), day, producer + '.tsv.gz')
    text_done = keep and _kept_text(tpath, text_sha)                          # refused before anything is written
    cat = Y.read_catalog(metrics or LW.METRICS, LW)
    dsrc = Y.MemDay(day, {producer: body})
    if not base_done:
        psrc, pfrom = _prev_source(Y, lab_days, day, producer, prev_text_root, stage_root)   # refused before anything is written
        rc = Y.write_day(dsrc, psrc, day, out_root, coins, cat, part='BASE.%s' % producer, only=[producer], say=lambda *a: None)
    if not tail_done:
        tix = Y.write_tail(dsrc, day, producer, cat, out_root)                 # LAYERS' yrows ed. 8: TAIL.<G> written and read in one module
    d = os.path.join(root_dir(root), day)
    os.makedirs(os.path.join(d, 'parts'), exist_ok=True)
    if keep and not text_done:                                                 # before the manifest: a reader counts it only with its manifest
        tmp = os.path.join(d, '.%s.tsv.gz.tmp_%d' % (producer, os.getpid()))
        with open(tmp, 'xb') as fh:
            fh.write(_gz(body))
        if os.path.exists(tpath):
            raise Refused('%s appeared while writing: refused (another writer), %s left' % (tpath, tmp))
        os.rename(tmp, tpath)
    bix = os.path.join(lab_days, 'day=%s' % day, 'BASE.%s' % producer, 'index.json')    # the manifest names the PUBLISHED path (items 3, 2)
    six = os.path.join(out_root, 'day=%s' % day, 'BASE.%s' % producer, 'index.json')
    six = six if os.path.isfile(six) else bix                                   # its sha16 from where it is now (same bytes after the rename)
    verdict = 'NO_T5' if not t5_recorded else ('EQUAL' if t5_hash == t5_recorded else 'DIFFERENT')
    info = dict(producer=producer, edition=os.path.basename(ed), edition_sha16=ed_sha, rows=len(rows), names=len(names),
                coins=len(tcoins), file=tpath if keep else bix, file_sha16=sha16(tpath) if keep else sha16(six), text_sha16=text_sha,   # ed5
                seconds='' if seconds is None else '%.1f' % seconds, t5_hash=t5_hash or '', t5_recorded=t5_recorded or '',
                verdict=verdict, written_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                name_list=';'.join(names))
    irows = [['job', str(CONF['job']), '', '', '', '', 'the runner job that ran the producer'],
             _file_row('driver', os.path.basename(CONF['driver'] or '-'), CONF['driver'], 'the driver the job ran'),
             _file_row('driver', os.path.basename(CONF['command'] or '-'), CONF['command'], 'the command that wrote the job'),
             _file_row('edition', os.path.basename(ed), ed),
             _file_row('settings', os.path.basename(CONF['settings'] or '-'), CONF['settings'])]
    irows += [_file_row('marker', os.path.basename(m), m) for m in CONF['markers']]
    irows += _links_rows()
    irows.append(['writer', os.path.basename(__file__), os.path.abspath(__file__), '', '', BUILDER_SHA16, 'l0b_write_v3.py'])
    irows.append(['day_before', pfrom, '', '', '', '', 'the C1 tail of D-1 read from'])
    irows.append(['base_index', 'index.json', bix, '', '', sha16(six), 'ed5: the BASE.%s index (its lab_days path; its sha16 where it is now): the close\'s parts index checks it' % producer])
    ip, mp = os.path.join(d, 'parts', producer + '.inputs.tsv'), os.path.join(d, 'parts', producer + '.manifest.tsv')
    if not os.path.exists(ip):                                                 # restart: a file already there is kept, never rewritten
        with open(ip, 'x') as fh:
            fh.write('\t'.join(ICOLS) + '\n' + ''.join('\t'.join(str(x) for x in r) + '\n' for r in irows))
    if not os.path.exists(mp):
        with open(mp, 'x') as fh:
            fh.write('\t'.join(MCOLS) + '\n' + '\t'.join(str(info[k]) for k in MCOLS) + '\n')
    info['text_kept'] = tpath if keep else ''; info['direct'] = True
    info['duplicates'] = dups; info['tail_codes'] = len(tix.get('readings', {})); info['base_codes'] = rc.get('codes_handed')
    info['write_seconds'] = round(time.time() - t0, 1)
    del info['name_list']
    return info


def _same_disk(a, b):
    """the two roots on one disk (their nearest existing folders): a publish is one rename"""
    def dev(p):
        p = os.path.abspath(p)
        while not os.path.exists(p):
            p = os.path.dirname(p)
        return os.stat(p).st_dev
    return dev(a) == dev(b)


def publish_day(stage_root, lab_days, day):
    """the close's ONE step after the day's checks PASS (LAYERS item A): the parts staged for day move into lab_days, one rename each.
    Everything is checked BEFORE the first move (LAB1 13:41:39Z item 2), so a refusal moves nothing; refused by name: the two roots on
    two disks (a rename would be a copy, LAYERS 13:42:55Z item 3); D-1 still staged (D must not land on a D-1 whose close may FAIL, LAYERS
    item 1); lab_days' day holding BASE while a BASE.<G> is staged, or the other way (rev 22: never both, LAB1 item 1); a part already in
    lab_days with other index bytes. A part already there with the same bytes is left (a rerun moves nothing). THE RACE fails loud: a
    second publisher finds the part there and is refused or skips it by the same rule; nothing is ever written over. -> the parts moved"""
    sd = os.path.join(stage_root, 'day=%s' % day); ld = os.path.join(lab_days, 'day=%s' % day)
    if not os.path.isdir(sd):
        raise Refused('%s: nothing staged in %s' % (day, stage_root))
    if not _same_disk(stage_root, lab_days):
        raise Refused('%s: staging root %s and lab_days %s are on two disks: a publish must be one rename, refused' % (day, stage_root, lab_days))
    P = (datetime.datetime.strptime(day, '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')
    pd = os.path.join(stage_root, 'day=%s' % P)
    if os.path.isdir(pd) and any(os.path.isfile(os.path.join(pd, x, 'index.json')) for x in os.listdir(pd)):
        raise Refused('%s: day %s is still staged (its close has not passed): publish %s first; nothing moved' % (day, P, P))
    aside = sorted(p for p in os.listdir(sd) if '.aside_' in p)                # a part rewritten in the stage: not v3's (it refuses a rewrite)
    if aside:
        raise Refused('%s: the stage holds %s (an old part set aside): refused by name, nothing moved' % (day, ', '.join(aside)))
    parts = sorted(p for p in os.listdir(sd) if os.path.isfile(os.path.join(sd, p, 'index.json')) and '.tmp_' not in p)
    have = sorted(x for x in os.listdir(ld) if os.path.isfile(os.path.join(ld, x, 'index.json'))) if os.path.isdir(ld) else []
    if ('BASE' in have and any(p.startswith('BASE.') for p in parts)) or ('BASE' in parts and any(h.startswith('BASE.') for h in have)):
        raise Refused('%s: lab_days would hold BASE and BASE.<G> parts (ARCH 14 rev 22: never both): nothing moved' % day)
    move = []
    for p in parts:
        tgt = os.path.join(ld, p)
        if os.path.exists(tgt):
            if open(os.path.join(tgt, 'index.json'), 'rb').read() == open(os.path.join(sd, p, 'index.json'), 'rb').read():
                continue
            raise Refused('%s %s: lab_days already holds another %s: refused, nothing moved' % (day, p, p))
        move.append(p)
    os.makedirs(ld, exist_ok=True)
    for p in move:
        os.rename(os.path.join(sd, p), os.path.join(ld, p))
    return move
