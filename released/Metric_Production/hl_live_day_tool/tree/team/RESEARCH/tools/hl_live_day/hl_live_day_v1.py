"""hl_live_day_v1.py (QUANT, 28 Oct 2026). The Hyperliquid LIVE edition: the five X1.HL* parts of one UTC day, built into the LIVE
store ${HOME_DIR}/volat_store/live_hl/days from the node files, with the team's own reader (hl_node_read) and producers (build_hl_period_v2),
UNCHANGED. Why (. Research stays blind: research stores (lab_days, the hl cols roots, the raw archive) are
refused as outputs, and no released file is edited: the research gates are swapped for live ones only inside live_policy() (a context
manager, this process only) and put back after, also on error. The HL release identity check is run and RECORDED in the receipt,
not a stop (the live edition is not a research release; the equality gate against lab_days is its proof). Design: ARCHITECTURE_HL_LIVE_DAY_V1.md. NOT REVIEWED.
CLI (runner jobs only):
  init                                         make the live roots; the store's FORMAT.json is copied from lab_days
  run  --day D [--rebuild] [--allow-holes]     convert D-1 (when its columns are missing or stale) and D, build the 5 parts of D
  gate --day D --test-root T --compare-root R [--cols-root C]   build D into T and compare every HL array with R (C: read-only columns)
Exit: 0 BUILT / EXISTS / gate EQUAL or VALUES_EQUAL (every value equal; only empty-reason words relabelled), 1 FAILED, 3 REFUSED, 4 WAIT (raw files of D or D+1 hour 0 missing), 5 PARTIAL (some parts of D
already in the store: --rebuild moves them aside, never deletes), 6 gate DIFFERS."""
import argparse, contextlib, datetime as dt, hashlib, json, os, shutil, sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = Path(os.environ.get('HL_LIVE_TOOLS') or HERE.parent)       # moved only for mutant copies in tests
HLR = TOOLS / 'hl_node_read'
PROD = HLR / 'producers'
SETTINGS = Path(os.environ.get('HL_LIVE_SETTINGS') or HERE / 'settings' / 'hl_live_day_v1.json')   # home copy: hl.sh points it at the run settings
HL_FAMILIES = ('HLPX', 'HLLIQX', 'HLFLOWX', 'HLPOSM', 'HLPOSX')
RAW_FOLDERS = ('node_fills_by_block', 'misc_events_by_block')


class Refused(ValueError):
    pass


class Wait(RuntimeError):
    pass


class Partial(RuntimeError):
    pass


def load_settings(p=SETTINGS):
    with open(p) as f:
        return json.load(f)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def shift_day(day, n):
    d = dt.date(int(day[:4]), int(day[4:6]), int(day[6:])) + dt.timedelta(days=n)
    return d.strftime('%Y%m%d')


# ---------- the live rules (pure) ----------
def lab_coins(day, S, back=7):
    """the dashboard's coin list: the coins of lab_days' coins part (PRICE) of day D, else of the nearest earlier day within back days"""
    for i in range(back + 1):
        d = shift_day(day, -i)
        p = Path(S['coins_root']) / ('day=' + d) / S['coins_part'] / 'index.json'
        if p.is_file():
            return list(json.loads(p.read_text())['coins']), d
    raise Wait('WAIT: no %s coin list in %s for %s or the %d days before' % (S['coins_part'], S['coins_root'], day, back))


def write_roster(folder, name, coins):
    """a roster file the HL producers read (ROSTER_<name>.csv, column coin); returns the selection 'ROSTER:<name>' and the folder"""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    if not coins or len(set(coins)) != len(coins):
        raise Refused('BAD_COINS: empty or duplicated coin list')
    p = folder / ('ROSTER_%s.csv' % name); tmp = p.with_name(p.name + '.tmp')
    tmp.write_text('# hl_live_day coin list (the dashboard coins)\nrank,coin\n' + ''.join('%d,%s\n' % (i + 1, c) for i, c in enumerate(coins)))
    os.replace(tmp, p)
    return 'ROSTER:%s' % name, folder


def check_live_day(day, S):
    """a real YYYYMMDD day outside the locked ranges, else Refused; returns the day as text"""
    t = str(day)
    if len(t) != 8 or not t.isdigit():
        raise Refused('BAD_DAY: YYYYMMDD required, got %r' % (day,))
    try:
        dt.date(int(t[:4]), int(t[4:6]), int(t[6:]))
    except ValueError:
        raise Refused('BAD_DAY: %s is not a calendar day' % t) from None
    for lo, hi, why in S['locked_ranges']:
        if int(lo) <= int(t) <= int(hi):
            raise Refused('LOCKED: %s: %s' % (t, why))
    return t


def _under(p, root):
    p, r = Path(p).resolve(), Path(root).resolve()
    return p == r or p.is_relative_to(r)


def check_root(path, S, kind):
    """kind cols | store | runs: the path must be the live root of that kind (or inside it), or strictly inside a test root.
    A research store, or a folder that holds one, is refused first. Returns the resolved path."""
    p = Path(path).resolve()
    for b in S['blocked_roots']:
        if _under(p, b) or _under(b, p):
            raise Refused('RESEARCH_STORE: %s is, is in or holds %s' % (p, b))
    if _under(p, S[kind + '_root']):
        return p
    if any(_under(p, t) and p != Path(t).resolve() for t in S['test_roots']):
        return p
    raise Refused('NOT_LIVE_ROOT: %s %s must be %s or inside a test root %s' % (kind, p, S[kind + '_root'], S['test_roots']))


def gate_run(S):
    try:
        first = Path(S['gate_file']).read_text().splitlines()[0]
    except (OSError, IndexError) as e:
        raise RuntimeError('NO_GATE: %s' % e) from e
    if first != 'RUN':
        raise RuntimeError('NO_GATE: gate is %r, not RUN' % first)


def raw_status(day, raw_root):
    """(missing hour files of D, missing hour-0 files of D+1), both folders"""
    raw = Path(raw_root); nd = shift_day(day, 1)
    miss = ['%s/%s/%d.lz4' % (fo, day, h) for fo in RAW_FOLDERS for h in range(24) if not (raw / fo / day / ('%d.lz4' % h)).is_file()]
    nxt = ['%s/%s/0.lz4' % (fo, nd) for fo in RAW_FOLDERS if not (raw / fo / nd / '0.lz4').is_file()]
    return miss, nxt


def cols_state(day, cols_root, want_code, streams):
    """'OK' when every stream's manifest names this day, the current converter and a complete tail; else the first reason"""
    for s in streams:
        mp = Path(cols_root) / s / ('day=' + day) / 'manifest.json'
        if not mp.is_file():
            return 'MISSING ' + s
        m = json.loads(mp.read_text())
        if m.get('day') != day or m.get('stream') != s:
            return 'OTHER_DAY ' + s
        if m.get('code_sha16') != want_code:
            return 'STALE_CODE %s %s' % (s, m.get('code_sha16'))
        if m.get('tail_complete') is not True:
            return 'OPEN_TAIL ' + s
    return 'OK'


def diff_arrays(x, y):
    """(equal, cells that differ, largest absolute difference or None); NaN equals NaN"""
    import numpy as np
    x, y = np.asarray(x), np.asarray(y)
    if x.shape != y.shape:
        return False, -1, None
    if x.dtype.kind == 'f' or y.dtype.kind == 'f':
        xf, yf = x.astype('f8'), y.astype('f8')
        same = (xf == yf) | (np.isnan(xf) & np.isnan(yf))
        bad = int((~same).sum())
        both = ~np.isnan(xf) & ~np.isnan(yf) & ~same
        return bad == 0, bad, (float(np.max(np.abs(xf[both] - yf[both]))) if both.any() else None)
    same = x == y
    bad = int((~same).sum())
    return bad == 0, bad, None


# ---------- the swap: live gates in, research gates back out ----------
def make_live(S, mods):
    """the live replacements, keyed by (module key, attribute)"""
    HN = mods['HN']; orig_read = HN.read; orig_check = mods['P'].check

    def release_check():
        """the HL release identity, recorded, not a stop: the live edition is not a research release (the equality gate is its proof)"""
        try:
            return dict(orig_check(), live_edition='RELEASE_IDENTITY_OK')
        except Exception as e:
            return dict(status='LIVE_EDITION_RELEASE_DRIFT', live_edition='RELEASE_DRIFT_RECORDED', drift=str(e)[:6000])

    def preflight(day, stream, raw_root, out_root):
        check_live_day(day, S)
        if stream not in HN.RAW_DIR:
            raise ValueError('BAD_STREAM: ' + str(stream))
        check_root(out_root, S, 'cols')
        if not Path(raw_root).is_dir():
            raise Refused('NO_RAW: %s' % raw_root)
        if not shutil.which(HN.LZ4):
            raise ValueError('NO_DECODER: ' + HN.LZ4)
        gate_run(S)
        return True

    def read(day, stream, columns=None, coins=None, purpose='research', root=None, from_us=None, to_us=None):
        check_live_day(day, S)
        return orig_read(day, stream, columns, coins, purpose='live', root=root if root is not None else S['cols_root'],
                         from_us=from_us, to_us=to_us)

    def check_day(day):
        check_live_day(day, S)

    def check_output(out, cols=None):
        out = check_root(out, S, 'runs')
        if cols is not None and (_under(out, cols) or _under(cols, out)):
            raise ValueError('OUT_IS_STORE: the run folder may not be in the columns root')
        if out.exists():
            raise FileExistsError('output already exists; preserve the earlier attempt')

    def store_preflight(root, day, selected):
        root = Path(root)
        check_root(root, S, 'store')
        if not (root / 'FORMAT.json').is_file():
            raise ValueError('existing canonical store FORMAT.json required')
        for family in selected:
            if family not in HL_FAMILIES:
                raise ValueError('not an HL family')
            part = root / ('day=' + day) / ('X1.' + family)
            if part.exists():
                raise FileExistsError('preserve existing producer part: ' + str(part))
        return root

    return {('HN', 'preflight'): preflight, ('HN', 'read'): read, ('IP', 'check_day'): check_day, ('IP', 'check_output'): check_output,
            ('D', 'check_day'): check_day, ('D', 'check_output'): check_output, ('SP', 'preflight'): store_preflight,
            ('P', 'check'): release_check, ('D', 'check_release'): release_check}


@contextlib.contextmanager
def live_policy(S, mods):
    """swap the research gates for the live ones on the given modules; always put the originals back"""
    plan = make_live(S, mods)
    saved = [(mods[k], n, getattr(mods[k], n)) for (k, n) in plan]
    try:
        for (k, n), f in plan.items():
            setattr(mods[k], n, f)
        yield plan
    finally:
        for m, n, f in saved:
            setattr(m, n, f)


def load_modules():
    for p in (str(TOOLS), str(HLR), str(PROD)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import hl_node_read as HN
    import input_policy_v2 as IP
    import store_policy_v2 as SP
    import build_hl_day_v2 as D
    import build_hl_period_v2 as P
    if D.R.HN is not HN or P.D is not D:
        raise RuntimeError('two copies of the HL modules loaded: refused')
    return dict(HN=HN, IP=IP, SP=SP, D=D, P=P)


def code_sha16s(mods):
    out = {'hl_live_day_v1.py': sha16_file(Path(__file__).resolve())}
    for k in ('HN', 'IP', 'SP', 'D', 'P'):
        f = Path(mods[k].__file__).resolve()
        out[f.name] = sha16_file(f)
    return out


def _write_json(p, obj):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True, default=str) + '\n')
    os.replace(tmp, p)


def init_roots(S, store_root=None, cols_root=None, runs_root=None):
    store = Path(store_root or S['store_root']); cols = Path(cols_root or S['cols_root']); runs = Path(runs_root or S['runs_root'])
    check_root(store, S, 'store'); check_root(cols, S, 'cols'); check_root(runs, S, 'runs')
    for p in (store, cols, runs):
        p.mkdir(parents=True, exist_ok=True)
    fmt = store / 'FORMAT.json'
    if not fmt.exists():
        shutil.copy2(S['format_from'], fmt)
    elif fmt.read_bytes() != Path(S['format_from']).read_bytes():
        raise Refused('FORMAT_DIFFERS: %s is not the lab_days format' % fmt)
    return dict(store=str(store), cols=str(cols), runs=str(runs), format_sha16=sha16_file(fmt))


def run_day(day, S, mods=None, rebuild=False, allow_holes=False, store_root=None, cols_root=None, runs_root=None, convert=True, coins=None):
    """one day into the live (or a test) store; returns the receipt"""
    t0 = time.monotonic(); stamp = dt.datetime.utcnow().strftime('%Y%m%dT%H%M%S%fZ')
    day = check_live_day(day, S)
    store = Path(store_root or S['store_root']); cols = Path(cols_root or S['cols_root']); runs = Path(runs_root or S['runs_root'])
    check_root(store, S, 'store'); check_root(runs, S, 'runs')
    if convert:
        check_root(cols, S, 'cols')
    miss, nxt = raw_status(day, S['raw_root']) if convert else ([], [])
    if (miss or nxt) and not allow_holes:
        raise Wait('WAIT: raw not complete for %s: %d hour files missing %s; next hour 0 missing %s' % (day, len(miss), miss[:4], nxt))
    ddir = store / ('day=' + day)
    have = [f for f in HL_FAMILIES if (ddir / ('X1.' + f)).exists()]
    receipt = dict(tool='hl_live_day_v1', day=day, store=str(store), cols=str(cols), raw_root=S['raw_root'], stamp=stamp,
                   raw_missing=miss, next_hour0_missing=nxt, allow_holes=allow_holes, moved_aside=[])
    if len(have) == len(HL_FAMILIES) and not rebuild:
        receipt.update(status='EXISTS', parts=have); return receipt
    if have and not rebuild:
        raise Partial('PARTIAL: %s already holds %s; --rebuild moves them aside' % (ddir, have))
    if coins is None and S['coins'] == 'LAB_PART':
        coins, coins_day = lab_coins(day, S)
    else:
        coins_day = None
    if coins is not None:
        selection, rosters = write_roster(runs / 'rosters' / ('%s_%s' % (day, stamp)), day, list(coins))
    else:
        selection, rosters = S['coins'], None
    receipt.update(coins=selection, coins_from_day=coins_day, n_coins=len(coins) if coins is not None else None)
    if mods is None:
        mods = load_modules()
    want = sha16_file(Path(mods['HN'].__file__).resolve())
    streams = list(S['streams'])
    if have:
        aside = store.parent / (store.name + '_aside') / ('day=%s_%s' % (day, stamp)); aside.mkdir(parents=True)
        for f in have:
            for name in ('X1.' + f, '.lock_X1.' + f):
                if (ddir / name).exists():
                    os.rename(ddir / name, aside / name); receipt['moved_aside'].append(str(aside / name))
    prev = shift_day(day, -1); converted = {}
    with live_policy(S, mods):
        if convert:
            pm, pn = raw_status(prev, S['raw_root'])
            for d, ok_raw in ((prev, not pm), (day, True)):
                state = cols_state(d, cols, want, streams)
                if state != 'OK' and ok_raw:
                    t = time.monotonic()
                    man = mods['HN'].convert_many(d, streams, S['raw_root'], str(cols))
                    converted[d] = dict(was=state, seconds=round(time.monotonic() - t, 1),
                                        manifests={s: {k: man[s].get(k) for k in ('rows', 'part_sha16', 'hole_hours', 'tail_complete', 'code_sha16')} for s in man})
                else:
                    converted[d] = dict(was=state, converted=False)
        out = runs / ('run_%s_%s' % (day, stamp))
        o = argparse.Namespace(first=day, last=day, coins=selection, rosters=rosters, out=out, cols_root=cols, budget_s=S['budget_s'],
                               producers=list(S['producers']), metrics=None, validation=S['validation'], workers=S['workers'],
                               store_root=store, stage_root=None)
        period = mods['P'].execute(o)
    parts = {}
    for f in HL_FAMILIES:
        ix = ddir / ('X1.' + f) / 'index.json'
        parts['X1.' + f] = sha16_file(ix) if ix.is_file() else None
    receipt.update(status='BUILT' if all(parts.values()) else 'INCOMPLETE', parts=parts, converted=converted, run_dir=str(out),
                   period_status=period.get('status'), release=period.get('release'), seconds=round(time.monotonic() - t0, 1), code_sha16s=code_sha16s(mods),
                   settings=S.get('_path'), cols_code_sha16=want)
    _write_json(out / 'LIVE_RECEIPT.json', receipt)
    _write_json(store / 'receipts' / ('RECEIPT_HL_LIVE_%s.json' % day), receipt)
    return receipt


def reason_words(part_dir):
    """the part's empty-reason words by code number (REASONS.txt, one JSON string a line; 0 = '' = a value)"""
    p = Path(part_dir) / 'REASONS.txt'
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.is_file() else None


def reason_pairs(x, y, wx, wy, coins):
    """for the cells whose reason code differs: {(test word, ref word): cells}, and the coins they sit on"""
    import numpy as np
    from collections import Counter
    x, y = np.asarray(x), np.asarray(y); bad = x != y
    name = lambda w, i: (w[int(i)] if w is not None and 0 <= int(i) < len(w) else '#%d' % int(i))
    pairs = Counter((name(wx, a), name(wy, b)) for a, b in zip(x[bad].ravel(), y[bad].ravel()))
    rows = sorted({coins[i] for i in np.nonzero(bad)[0]}) if x.ndim == 2 else []
    return {'%s -> %s' % k: v for k, v in sorted(pairs.items())}, rows


def compare_day(day, test_store, ref_store, families=HL_FAMILIES, Days=None):
    """every reading of every HL part of day: test vs ref, fields k o e and v (w for the Q01 word). A reason-code difference
    between two EMPTY reasons (no value on either side) is a relabel: it keeps values_equal, it is not equal"""
    if Days is None:
        sys.path.insert(0, str(TOOLS.parent.parent / 'LAB3' / 'code'))
        from lab3.days import Days
    a, b = Days(str(test_store), 'check'), Days(str(ref_store), 'check')
    out = dict(day=day, families={}, equal=True)
    for f in families:
        part = 'X1.' + f
        ia = json.loads((Path(test_store) / ('day=' + day) / part / 'index.json').read_text())
        ib = json.loads((Path(ref_store) / ('day=' + day) / part / 'index.json').read_text())
        ca, cb = set(ia['readings']), set(ib['readings'])
        coins = sorted(set(ia['coins']) & set(ib['coins']))
        fam = dict(codes_test=len(ca), codes_ref=len(cb), only_test=sorted(ca - cb), only_ref=sorted(cb - ca), coins=len(coins),
                   coins_only_test=sorted(set(ia['coins']) - set(ib['coins'])), coins_only_ref=sorted(set(ib['coins']) - set(ia['coins'])),
                   equal_codes=0, differ=[], relabel=[])
        wa = reason_words(Path(test_store) / ('day=' + day) / part); wb = reason_words(Path(ref_store) / ('day=' + day) / part)
        for code in sorted(ca & cb):
            for field in ('k', 'o', 'e', 'w' if code.endswith('.Q01') else 'v'):
                x = a.read(code, field, [day], coins)[0]; y = b.read(code, field, [day], coins)[0]
                ok, n, mx = diff_arrays(x, y)
                if ok:
                    continue
                d = dict(code=code, field=field, cells=n, max_abs=mx)
                if field == 'e' and n > 0:
                    d['pairs'], d['coins'] = reason_pairs(x, y, wa, wb, coins)
                    if all('' not in k.split(' -> ') and not k.startswith('#') and '-> #' not in k for k in d['pairs']):
                        fam['relabel'].append(d); continue
                fam['differ'].append(d)
            if not any(d['code'] == code for d in fam['differ'] + fam['relabel']):
                fam['equal_codes'] += 1
        same_set = not fam['only_test'] and not fam['only_ref']
        fam['values_equal'] = not fam['differ'] and same_set
        fam['equal'] = fam['values_equal'] and not fam['relabel'] and not fam['coins_only_test'] and not fam['coins_only_ref']
        out['equal'] = out['equal'] and fam['equal']
        out['values_equal'] = out.get('values_equal', True) and fam['values_equal']
        out['families'][part] = fam
    return out


def gate(day, S, test_root, compare_root, cols_root=None, mods=None, coins=None):
    """build day into test_root (columns converted into test_root/cols unless cols_root is given, read only) and compare with compare_root.
    coins 'REF' = the reference part's own coin list (a research build may have used another roster than the day's week)"""
    T = Path(test_root)
    init_roots(S, store_root=T / 'days', cols_root=T / 'cols', runs_root=T / 'runs')
    if coins == 'REF':
        coins = json.loads((Path(compare_root) / ('day=' + day) / 'X1.HLPX' / 'index.json').read_text())['coins']
    elif coins:
        coins = coins.split(',')
    r = run_day(day, S, mods=mods, store_root=T / 'days', cols_root=Path(cols_root) if cols_root else T / 'cols', runs_root=T / 'runs',
                convert=cols_root is None, coins=coins or None)
    c = compare_day(day, T / 'days', compare_root)
    res = dict(status='EQUAL' if c['equal'] else 'VALUES_EQUAL' if c['values_equal'] else 'DIFFERS', build=r, compare=c)
    _write_json(T / ('GATE_%s.json' % day), res)
    return res


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('init', 'run', 'gate')); ap.add_argument('--day'); ap.add_argument('--settings', default=str(SETTINGS))
    ap.add_argument('--rebuild', action='store_true'); ap.add_argument('--allow-holes', action='store_true')
    ap.add_argument('--test-root'); ap.add_argument('--compare-root'); ap.add_argument('--cols-root'); ap.add_argument('--coins')
    a = ap.parse_args(argv)
    S = load_settings(a.settings); S['_path'] = os.path.abspath(a.settings)
    try:
        if a.cmd == 'init':
            print(json.dumps(init_roots(S), sort_keys=True)); return 0
        if a.cmd == 'run':
            r = run_day(a.day, S, rebuild=a.rebuild, allow_holes=a.allow_holes)
            print(json.dumps({k: r.get(k) for k in ('status', 'day', 'parts', 'seconds', 'converted', 'raw_missing', 'next_hour0_missing')}, sort_keys=True, default=str))
            return 0 if r['status'] in ('BUILT', 'EXISTS') else 1
        r = gate(a.day, S, a.test_root, a.compare_root, a.cols_root, coins=a.coins)
        print(json.dumps(dict(status=r['status'], families={k: dict(equal=v['equal'], values_equal=v['values_equal'], equal_codes=v['equal_codes'],
                                                                       differ=v['differ'][:10], relabel=v['relabel'][:10], only_test=v['only_test'],
                                                                       only_ref=v['only_ref'], coins=v['coins'], coins_only_test=v['coins_only_test'],
                                                                       coins_only_ref=v['coins_only_ref'])
                                                            for k, v in r['compare']['families'].items()}), sort_keys=True, default=str))
        return 0 if r['status'] in ('EQUAL', 'VALUES_EQUAL') else 6
    except Refused as e:
        print('REFUSED %s' % e); return 3
    except Wait as e:
        print(str(e)); return 4
    except Partial as e:
        print(str(e)); return 5
    except Exception:
        traceback.print_exc(); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
