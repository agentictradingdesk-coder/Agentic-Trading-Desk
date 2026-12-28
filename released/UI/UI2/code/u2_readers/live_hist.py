#!/usr/bin/env python3
"""u2_readers/live_hist.py -- today's history of every new live metric, kept compact so the Live chart can draw it (UI2 V2.39, UI seat, 3 Nov 2026). LIVE4's export files (Live/live_inputs: U2_LIVE_INPUTS, U2_LIVE_COIN, U2_LIVE_CTXM; 8 columns, no header
the last one the empty reason) list each minute's rows code by code across all coins, so one coin's line cannot be cut from them quickly (the coin store is
about 5 GB a day). THE KEEPER (keep_once, run by code/u2_livehist.py as its own small process) reads each file once, from where it stopped, and appends each
row to <U2_LIVE_HIST>/day=<D>/<store>/<COIN>.bin, 16 bytes a row (REC), with the day's codes.tsv and words.tsv (both append only, written before the rows
that use them) and state.json (the byte reached in each file, replaced whole after the rows). THE READER (series_of) reads one coin file and keeps one code:
first of each moment wins, so a row written twice after a crash counts once. Values are float32 (7 digits); a word value (e.g. LONGS_PAY) and an empty
reason are kept as words. Nothing is computed. PAPER F258."""
import json
import os

import numpy as np

REC = np.dtype([('t', '<i4'), ('dk', '<i4'), ('c', '<u2'), ('w', '<u2'), ('v', '<f4')])   # seconds of the day of as_of; known - as_of in ms; code; word; value
WORD_VALUE = 0x8000                       # w with this bit: the value is the word w & 0x7fff; else w > 0: the empty reason w
STORES = (('inputs', 'U2_LIVE_INPUTS'), ('coin', 'U2_LIVE_COIN'), ('ctxm', 'U2_LIVE_CTXM'))
CHUNK = 8_000_000
BIN_ROWS = 90_000                         # V2.50: rows of a binary hour taken in one step (about CHUNK bytes of text)


def day0_us(d):
    import calendar
    return calendar.timegm((int(d[:4]), int(d[4:6]), int(d[6:8]), 0, 0, 0)) * 1_000_000


def safe(coin):
    return ''.join(ch for ch in coin if ch.isalnum() or ch in '_-') or '_'


class Table:
    """an append-only code or word list of a day: name -> number, kept in a tsv"""
    def __init__(self, path, first=1):
        self.path, self.by, self.first = path, {}, first
        if os.path.exists(path):
            for ln in open(path, encoding='utf-8'):
                c = ln.rstrip('\n').split('\t')
                if len(c) == 2 and c[0].isdigit():
                    self.by[c[1]] = int(c[0])
        self.new = []

    def num(self, name):
        n = self.by.get(name)
        if n is None:
            n = self.first + len(self.by)
            self.by[name] = n
            self.new.append((n, name))
        return n

    def flush(self):
        if self.new:
            with open(self.path, 'a', encoding='utf-8') as f:
                f.write(''.join('%d\t%s\n' % x for x in self.new))
                f.flush(); os.fsync(f.fileno())
            self.new = []


def rows_of(text, d0):
    """whole lines -> {coin: [(t, dk, code, w-text-or-None, is_value_word, value)]}"""
    out = {}
    for ln in text.splitlines():
        c = ln.split('\t')
        if len(c) != 8:
            continue
        try:
            as_of, known = int(c[2]), int(c[3])
        except ValueError:
            continue
        v, word, vw = c[4], None, False
        if v in ('NaN', ''):
            val = float('nan'); word = c[7] or None
        else:
            try:
                val = float(v)
            except ValueError:
                val = float('nan'); word = v; vw = True
        out.setdefault(c[1], []).append(((as_of - d0) // 1_000_000, (known - as_of) // 1000, c[0], word, vw, val))
    return out


def keep_once(root, hist, store, max_bytes=None):
    """one pass over one store's day folders: new rows of each hour to the coin files; -> bytes read (a binary row counts 90 bytes).
    V2.50: an hour LIVE4 writes in binary (u2_readers/live_rows: parquet, else arrow parts) is read from it, never from its tsv: state
    'bin:<stem>' keeps the rows taken of each part, then of the parquet (one part seen: the parquet starts where that part stopped; more parts:
    the parquet is read again from its start, and the reader's first-of-each-moment rule drops the repeats). Older hours stay on their tsv."""
    from u2_readers import live_rows as LR
    read = 0
    try:
        days = sorted(n for n in os.listdir(root) if n.startswith('day=') and len(n) == 12)[-2:]
    except OSError:
        return 0
    for dn in days:
        d = dn[4:]
        out = os.path.join(hist, dn, store)
        os.makedirs(out, exist_ok=True)
        sp = os.path.join(out, 'state.json')
        try:
            state = json.load(open(sp))
        except (OSError, ValueError):
            state = {}
        codes, words = Table(os.path.join(out, 'codes.tsv')), Table(os.path.join(out, 'words.tsv'))
        d0 = day0_us(d)

        def put(text):
            by = rows_of(text, d0)
            recs = {}
            for coin, rs in by.items():
                a = np.empty(len(rs), REC)
                for i, (t, dk, code, word, vw, val) in enumerate(rs):
                    w = 0 if word is None else (words.num(word) | (WORD_VALUE if vw else 0))
                    a[i] = (t, dk, codes.num(code), w, val)
                recs[coin] = a
            codes.flush(); words.flush()
            for coin, a in recs.items():
                with open(os.path.join(out, safe(coin) + '.bin'), 'ab') as f:
                    f.write(a.tobytes())

        def save():
            tmp = sp + '.tmp'
            with open(tmp, 'w') as f:
                json.dump(state, f); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, sp)

        dd = os.path.join(root, dn)
        for stem in LR.stems(dd, 'export'):
            form, paths = LR.form(dd, stem)
            if form == 'tsv':
                fn = stem + '.tsv'
                p = paths[0]
                at, size = state.get(fn, 0), os.path.getsize(p)
                while at < size and (max_bytes is None or read < max_bytes):
                    with open(p, 'rb') as f:
                        f.seek(at)
                        b = f.read(min(CHUNK, size - at))
                    end = b.rfind(b'\n') + 1
                    if end == 0:
                        break
                    put(b[:end].decode('ascii', 'replace'))
                    at += end; read += end
                    state[fn] = at
                    save()
                continue
            # V2.53: every binary file of the hour by name, rows taken of each (st['files']); a parquet seen for the first time starts where
            # the one part it replaced stopped (the part is gone from the folder), else at 0 (the reader drops repeats). An hour may hold its
            # parquet and newer parts at once (LIVE4 13:25Z: a restart sealed part of the open hour): both are read.
            st = state.get('bin:' + stem) or {}
            files = dict(st.get('files') or {})
            for k, v in (st.get('parts') or {}).items():               # V2.50 to V2.52 state: per part, then 'pq'
                files.setdefault(k, v)
            if 'pq' in st:
                files.setdefault(stem + '.parquet', st['pq'])
            _, cnt = LR.counts(dd, stem)
            here = {os.path.basename(p) for p, _ in cnt}
            gone = [k for k in files if k not in here]
            for path, n_rows in cnt:
                name = os.path.basename(path)
                if name not in files:
                    files[name] = files[gone[0]] if (name.endswith('.parquet') and len(gone) == 1) else 0
                done = files[name]
                t = LR.table_of(path) if done < n_rows else None   # read only a file with rows still to take
                while t is not None and done < t.num_rows and (max_bytes is None or read < max_bytes):
                    k = min(t.num_rows - done, BIN_ROWS)
                    put('\n'.join(LR.lines_of(t, done, done + k)))
                    done += k; read += 90 * k
                    files[name] = done
                    state['bin:' + stem] = {'files': {x: files[x] for x in files if x in here}}
                    save()
            new_st = {'files': {x: files[x] for x in files if x in here}}
            if state.get('bin:' + stem) != new_st:
                state['bin:' + stem] = new_st
                save()
    return read


KEEP_DAYS = 2                             # ; DSK 13:32:57Z OK: today and yesterday stay, older days move whole to _old/


def move_old(hist, today, keep_days=KEEP_DAYS):
    """each day folder older than keep_days moves whole to <hist>/_old/ (rename, never over an existing one); nothing is deleted.
    -> [(day, bytes)] moved"""
    import datetime
    t = datetime.date(int(today[:4]), int(today[4:6]), int(today[6:8]))
    old = os.path.join(hist, '_old')
    moved = []
    for n in sorted(os.listdir(hist) if os.path.isdir(hist) else []):
        if not (n.startswith('day=') and len(n) == 12 and n[4:].isdigit()):
            continue
        d = n[4:]
        if (t - datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))).days < keep_days:
            continue
        src, dst = os.path.join(hist, n), os.path.join(old, n)
        if os.path.exists(dst):
            continue
        size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(src) for f in fs)
        os.makedirs(old, exist_ok=True)
        os.rename(src, dst)
        moved.append((d, size))
    return moved


def series_of(hist, store, d, coin, code):
    """(as_of_us, known_at_us, values as text, empty reasons, words drawn?) of one code of one coin today, or None"""
    out = os.path.join(hist, 'day=%s' % d, store)
    codes = Table(os.path.join(out, 'codes.tsv'))
    n = codes.by.get(code)
    p = os.path.join(out, safe(coin) + '.bin')
    if n is None or not os.path.exists(p):
        return None
    k = os.path.getsize(p) // REC.itemsize
    a = np.fromfile(p, dtype=REC, count=k)
    a = a[a['c'] == n]
    if not len(a):
        return None
    _, first = np.unique(a['t'], return_index=True)          # first of each moment wins (a row written twice after a crash counts once)
    a = a[np.sort(first)]
    a = a[np.argsort(a['t'], kind='stable')]
    words = {v: k2 for k2, v in Table(os.path.join(out, 'words.tsv')).by.items()}
    d0 = day0_us(d)
    t = (a['t'].astype(np.int64) * 1_000_000 + d0)
    kn = t + a['dk'].astype(np.int64) * 1000
    V, ER, any_word = [], [], False
    for v, w in zip(a['v'].tolist(), a['w'].tolist()):
        if w & WORD_VALUE:
            V.append(words.get(w & 0x7fff, '?')); ER.append(''); any_word = True
        elif v != v:
            V.append(''); ER.append(words.get(w, 'EMPTY') if w else 'EMPTY')
        else:
            V.append('%.7g' % v); ER.append('')
    return [str(x) for x in t.tolist()], [str(x) for x in kn.tolist()], V, ER, any_word


def caught_up(hist, store, d, root):
    """the rows or bytes still to read, against the store's files now (V2.50: a binary hour counts 90 bytes a row)"""
    from u2_readers import live_rows as LR
    try:
        state = json.load(open(os.path.join(hist, 'day=%s' % d, store, 'state.json')))
    except (OSError, ValueError):
        return False, 'not started'
    dn = os.path.join(root, 'day=%s' % d)
    behind = 0
    for stem in LR.stems(dn, 'export'):
        form, paths = LR.form(dn, stem)
        if form == 'tsv':
            behind += os.path.getsize(paths[0]) - state.get(stem + '.tsv', 0)
            continue
        st = state.get('bin:' + stem) or {}
        files = dict(st.get('files') or {}); files.update(st.get('parts') or {})
        if 'pq' in st:
            files.setdefault(stem + '.parquet', st['pq'])
        _, cnt = LR.counts(dn, stem)
        for path, n in cnt:
            behind += 90 * max(0, n - files.get(os.path.basename(path), 0))
    return behind < 2 * CHUNK, '%d MB to read' % (behind // 1_000_000)