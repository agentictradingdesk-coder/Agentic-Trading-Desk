"""hl_node_read.py (BUILD1, 24 Oct 2026; README V1.3 35b946e5, signed LAB1 + QUANT 07:36Z; tests written first by TEST2:
tests/test_hl_node_read_v1.py). The ONE reader of the Hyperliquid node files: converts each day x stream into input-shaped columns
(research-tool-design 3b) and reads them back. No value, no aggregation, no dedupe of the two sides of a trade, no roster filter.
  convert(day, stream, raw_root, out_root, settings=None) -> manifest   stream: fills | positions | ledger
      reads the day's 24 hour files (+ the head blocks of D+1/0 that are still in D; D/0's head blocks of D-1 are dropped), one pass each
      through the lz4 command line tool (piped, no temp file), and writes <out_root>/<stream>/day=<D>/part.parquet and manifest.json whole
  read(day, stream, columns=None, coins=None, purpose='research', root=OUT_ROOT) -> pyarrow Table in block order
      asks lab3/law.store_refusal('hl_node_cols', day, purpose) first (registered since labcore V2_5; an UNREGISTERED answer refuses, LAB1 M1),
      checks the part's sha16 against its manifest, and can cut to a block-time window [from_us, to_us)
  catalog_text() -> the catalog generated from SCHEMA (CATALOG_V1.tsv equals it, a test keeps them equal)
CLI: python3 -B hl_node_read.py convert --first D --last D --stream fills|positions|ledger|all [--raw R] [--out O]
HOLE: an hour file that is missing, unreadable or cut short (its last line does not parse) is a HOLE hour: its rows are not written and
the manifest names it; producers turn it into EMPTY with reason HOLE, never 0."""
import calendar, hashlib, json, os, subprocess, sys

import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.realpath(__file__))
TOOLS = os.path.dirname(HERE)
FORENSICS = (os.environ.get('HL_FORENSICS') if os.environ.get('HL_TEST') == '1' else None) or os.path.realpath(os.path.join(TOOLS, '..', '..', '..'))   # moved only for mutant copies in tests (LAB1 SHOULD)
RAW_ROOT = '/Volumes/SEAGATE8/volat_archive/hl_node_data'
OUT_ROOT = '/Volumes/SEAGATE8/volat_archive/hl_node_cols'
LZ4 = os.environ.get('HL_LZ4', '/opt/homebrew/bin/lz4')
RAW_DIR = {'fills': 'node_fills_by_block', 'positions': 'misc_events_by_block', 'ledger': 'misc_events_by_block'}
S0 = {'streams': ['fills', 'positions', 'ledger'], 'workers': 1, 'compression': 'zstd', 'row_group_rows': 1048576, 'flush_rows': 500000}

PERP_DIRS = ('Open Long', 'Close Long', 'Open Short', 'Close Short', 'Long > Short', 'Short > Long', 'Liquidated Cross Long',
             'Liquidated Isolated Long', 'Liquidated Cross Short', 'Liquidated Isolated Short', 'Auto-Deleveraging', 'Net Child Vaults')
SPOT_DIRS = ('Buy', 'Sell', 'Spot Dust Conversion')                         # the third seen on 20251010-15 (BUILD1 09:15Z)

S, I, F, B = pa.string(), pa.int64(), pa.float64(), pa.bool_()
SCHEMA = {                                       # stream -> [(column, type, meaning)]; the catalog is generated from this
    'fills': [
        ('block_number', I, 'node block number'),
        ('block_time_us', I, 'block time, UTC microseconds (the day partition clock)'),
        ('node_local_time_us', I, 'when the node saw the block (telemetry only, never known_at)'),
        ('fill_time_ms', I, "the fill's own time field, UTC milliseconds"),
        ('account', S, "0x address of this row's account"),
        ('coin', S, 'Hyperliquid coin name as written'),
        ('coin_kind', S, "SPOT (dir Buy/Sell or a name with '@' or '/'), HIP3 (a 'dex:COIN' name), else PERP"),
        ('px', F, 'price, parsed once from px_text'),
        ('px_text', S, 'the exact decimal text of the price'),
        ('sz', F, 'size in coins, parsed once from sz_text'),
        ('sz_text', S, 'the exact decimal text of the size'),
        ('side', S, 'B (bought) or A (sold) for this account'),
        ('taker', B, 'the crossed field (true = this account took liquidity)'),
        ('start_position', F, "this account's position in this coin before the fill (signed coins)"),
        ('dir', S, 'the direction word as written; a word outside the catalog list is counted UNMAPPED in the manifest'),
        ('closed_pnl', F, 'closedPnl as written'),
        ('fee', F, 'fee as written'),
        ('fee_token', S, 'feeToken as written'),
        ('tid', I, 'trade id (the same on both sides)'),
        ('oid', I, 'order id'),
        ('hash', S, 'transaction hash'),
        ('liq_user', S, 'liquidation.liquidatedUser; EMPTY = not a liquidation trade'),
        ('liq_mark_px', F, 'liquidation.markPx; EMPTY = not a liquidation trade'),
        ('liq_method', S, 'liquidation.method; EMPTY = not a liquidation trade'),
        ('is_liquidated_account', B, 'account == liq_user (this row is the liquidated side); false when not a liquidation'),
        ('twap_id', S, 'twapId as written (text); EMPTY when absent'),
        ('builder', S, 'builder as written; EMPTY when absent'),
        ('builder_fee', S, 'builderFee as written (text); EMPTY when absent'),
        ('cloid', S, 'cloid as written; EMPTY when absent'),
    ],
    'positions': [
        ('funding_hour_us', I, 'the hour the funding settles (the event time floored to the hour), UTC microseconds'),
        ('funding_time_us', I, "the Funding event's own time, UTC microseconds"),
        ('block_number', I, 'node block number'),
        ('block_time_us', I, 'block time, UTC microseconds (the day partition clock)'),
        ('account', S, '0x address'),
        ('coin', S, 'Hyperliquid coin name as written'),
        ('coin_kind', S, "SPOT ('@' or '/' in the name), HIP3 ('dex:COIN'), else PERP"),
        ('szi', F, 'signed position size in coins at the funding'),
        ('funding_amount', F, 'funding_amount as written'),
        ('funding_rate', F, 'funding_rate as written'),
    ],
    'ledger': [
        ('time_us', I, "the event's own time, UTC microseconds"),
        ('block_number', I, 'node block number'),
        ('block_time_us', I, 'block time, UTC microseconds (the day partition clock)'),
        ('kind', S, 'the LedgerUpdate delta type, or CDeposit / CWithdrawal'),
        ('account', S, 'the first user of the event'),
        ('token', S, "token as written (USDC when the event names none)"),
        ('amount', F, 'amount (or usdc) as written'),
        ('usdc_value', F, 'usdcValue (or usdc, or the USDC amount) as written'),
    ],
}


def catalog_text():
    out = ['stream\tcolumn\ttype\tmeaning']
    for st in ('fills', 'positions', 'ledger'):
        out += ['%s\t%s\t%s\t%s' % (st, c, t, m) for c, t, m in SCHEMA[st]]
    return '\n'.join(out) + '\n'


sys.path.insert(0, TOOLS)
from labcore.ids import sha16_file as _sha16_file


def _sha16_text(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


_DAY0 = {}


def t_us(s):
    """'YYYY-MM-DDTHH:MM:SS.fffffffff' (UTC) -> microseconds; the nanosecond digits are cut, never rounded"""
    d = s[:10]; z = _DAY0.get(d)
    if z is None:
        z = _DAY0[d] = calendar.timegm((int(d[:4]), int(d[5:7]), int(d[8:10]), 0, 0, 0)) * 1000000
    us = (s[20:26] + '000000')[:6] if len(s) > 19 else '0'
    return z + (int(s[11:13]) * 3600 + int(s[14:16]) * 60 + int(s[17:19])) * 1000000 + int(us)


def day_us(day):
    return calendar.timegm((int(day[:4]), int(day[4:6]), int(day[6:8]), 0, 0, 0)) * 1000000


def next_day(day):
    import datetime
    return (datetime.date(int(day[:4]), int(day[4:6]), int(day[6:8])) + datetime.timedelta(days=1)).strftime('%Y%m%d')


def name_kind(coin):
    return 'SPOT' if ('@' in coin or '/' in coin) else ('HIP3' if ':' in coin else 'PERP')


def fill_kind(coin, dir_):
    k = name_kind(coin)
    if k == 'PERP' and dir_ in SPOT_DIRS:
        return 'SPOT', True                                                    # dir says spot, the name does not
    return k, (k == 'SPOT' and dir_ not in SPOT_DIRS)                          # the name says spot, the dir does not


class _Blocks(object):
    """the parsed blocks of one hour file, streamed in file order (one block in memory at a time); .status after the loop:
    OK | CUT (the last line does not parse) | UNREADABLE (the decoder failed)"""

    def __init__(self, path):
        self.path = path; self.status = 'OK'; self.prefix_complete = False

    def __iter__(self):
        try:
            p = subprocess.Popen([LZ4, '-dc', self.path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 22)
        except OSError:
            self.status = 'UNREADABLE'; return
        try:
            for line in p.stdout:
                if not line.strip():
                    continue
                try:
                    b = json.loads(line)
                except ValueError:
                    self.status = 'CUT'; break
                yield b
        finally:
            p.stdout.close(); rc = p.wait()
            if rc not in (0, -13) and self.status == 'OK' and not self.prefix_complete:
                self.status = 'UNREADABLE'


def blocks(path):
    """-> (list of blocks, status); for small files and tests (convert streams through _Blocks)"""
    it = _Blocks(path); out = list(it)
    return out, it.status


_DIRS_OK = frozenset(PERP_DIRS + SPOT_DIRS)


class _Cols(object):
    def __init__(self, stream):
        self.names = [c for c, _, _ in SCHEMA[stream]]; self.c = {n: [] for n in self.names}; self.fast = None

    def add(self, **kw):
        for n in self.names:
            self.c[n].append(kw.get(n))

    def table(self, stream):
        return pa.table({c: pa.array(self.c[c], type=t) for c, t, _ in SCHEMA[stream]})


def _f(x):
    return None if x is None or x == '' else float(x)


def _s(x):
    return None if x is None else str(x)


def _fills(blk, cols, stats):
    bn = blk['block_number']; bt = t_us(blk['block_time']); lt = t_us(blk['local_time'])
    if cols.fast is None:
        cols.fast = [cols.c[n] for n in cols.names]
    (c_bn, c_bt, c_lt, c_ft, c_acc, c_coin, c_kind, c_px, c_pxt, c_sz, c_szt, c_side, c_tk, c_sp, c_dir, c_pnl, c_fee, c_ftk, c_tid, c_oid,
     c_hash, c_lu, c_lm, c_lme, c_isl, c_tw, c_bu, c_bf, c_cl) = cols.fast
    um = stats['unmapped_dir']; dirs_ok = _DIRS_OK
    for user, f in blk.get('events') or []:
        coin = f['coin']; d = f.get('dir', ''); k, dis = fill_kind(coin, d)
        if dis:
            stats['coin_kind_disagree'] += 1
        if d not in dirs_ok:
            um[d] = um.get(d, 0) + 1
        lq = f.get('liquidation')
        if lq:
            lu = lq.get('liquidatedUser'); c_lu.append(lu); c_lm.append(_f(lq.get('markPx'))); c_lme.append(lq.get('method'))
            c_isl.append(lu is not None and lu == user)
        else:
            c_lu.append(None); c_lm.append(None); c_lme.append(None); c_isl.append(False)
        px = f['px']; sz = f['sz']
        c_bn.append(bn); c_bt.append(bt); c_lt.append(lt); c_ft.append(int(f['time'])); c_acc.append(user); c_coin.append(coin)
        c_kind.append(k); c_px.append(float(px)); c_pxt.append(px); c_sz.append(float(sz)); c_szt.append(sz); c_side.append(f['side'])
        c_tk.append(bool(f['crossed'])); c_sp.append(float(f['startPosition'])); c_dir.append(d); c_pnl.append(_f(f.get('closedPnl')))
        c_fee.append(_f(f.get('fee'))); c_ftk.append(f.get('feeToken')); c_tid.append(int(f['tid'])); c_oid.append(int(f['oid']))
        c_hash.append(f.get('hash')); c_tw.append(_s(f.get('twapId'))); c_bu.append(_s(f.get('builder'))); c_bf.append(_s(f.get('builderFee')))
        c_cl.append(_s(f.get('cloid')))
        stats['rows'] += 1


def _misc(blk, cols, stats, stream):
    bn = blk['block_number']; bt = t_us(blk['block_time'])
    for ev in blk.get('events') or []:
        inner = ev.get('inner') or {}; t = t_us(ev['time'])
        if stream == 'positions':
            fd = inner.get('Funding')
            if fd is None:
                continue
            for x in fd.get('deltas') or []:
                cols.add(funding_hour_us=t - t % 3600000000, funding_time_us=t, block_number=bn, block_time_us=bt, account=x['user'],
                         coin=x['coin'], coin_kind=name_kind(x['coin']), szi=float(x['szi']), funding_amount=_f(x.get('funding_amount')),
                         funding_rate=_f(x.get('funding_rate')))
                stats['rows'] += 1
        else:
            if 'LedgerUpdate' in inner:
                lu = inner['LedgerUpdate']; d = lu.get('delta') or {}; users = lu.get('users') or [None]
                amt = d.get('amount', d.get('usdc')); usd = d.get('usdcValue', d.get('usdc'))
                cols.add(time_us=t, block_number=bn, block_time_us=bt, kind=d.get('type'), account=users[0], token=d.get('token', 'USDC'),
                         amount=_f(amt), usdc_value=_f(usd))
                stats['rows'] += 1
            for kname in ('CDeposit', 'CWithdrawal'):
                if kname in inner:
                    x = inner[kname]
                    cols.add(time_us=t, block_number=bn, block_time_us=bt, kind=kname, account=x.get('user'), token='USDC',
                             amount=_f(x.get('amount')), usdc_value=_f(x.get('amount')))
                    stats['rows'] += 1


def _decoder():
    try:
        return subprocess.run([LZ4, '--version'], capture_output=True, text=True).stdout.strip().splitlines()[0]
    except (OSError, IndexError):
        return 'UNAVAILABLE'


def _write_whole(path, write):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'; write(tmp)
    with open(tmp, 'rb') as f:
        os.fsync(f.fileno())
    os.replace(tmp, path)


def preflight(day, stream, raw_root, out_root):
    """No input payload opens until date, law, destination, decoder and gate pass."""
    from pathlib import Path
    import shutil
    law = _law()
    try: law._valid_day(day)
    except (ValueError, TypeError): raise ValueError('BAD_DAY: expected real YYYYMMDD') from None
    if stream not in RAW_DIR: raise ValueError('BAD_STREAM: '+str(stream))
    why = law.store_refusal('hl_node_data', day, 'research')
    # The task's authorization is stricter than the central research law.
    if why or str(day) >= '20260301': raise ValueError('STORE_REFUSED: '+str(why or 'A45 no March2026+'))
    out, raw = Path(out_root).resolve(), Path(raw_root).resolve()
    protected = [Path(OUT_ROOT).resolve(), raw, Path('${HOME_DIR}/volat_store'),
                 Path('/Volumes/SEAGATE8/volat_archive')]
    if any(out == q or out.is_relative_to(q) or q.is_relative_to(out) for q in protected):
        raise ValueError('OUT_IS_STORE: isolated output required')
    if not shutil.which(LZ4): raise ValueError('NO_DECODER: '+LZ4)
    try:
        from labcore.jobgate import gate_wait
        gate = Path(__import__('os').environ['CTXG_GATE'])
        if gate.read_text().splitlines()[0] != 'RUN': raise RuntimeError('NO_GATE: gate is not RUN')
    except (ImportError, OSError, IndexError) as e: raise RuntimeError('NO_GATE: '+str(e)) from e
    return True


def convert(day, stream, raw_root=RAW_ROOT, out_root=OUT_ROOT, settings=None):
    return convert_many(day, [stream], raw_root, out_root, settings)[stream]


def convert_many(day, streams, raw_root=RAW_ROOT, out_root=OUT_ROOT, settings=None):
    """Decode each raw stream once; positions and ledger share one block iterator.
    Preserve each table's row grouping and raw manifest contract.
    """
    streams=list(streams)
    if not streams or len(set(streams)) != len(streams): raise ValueError('BAD_STREAM: unique streams required')
    for st in streams: preflight(day, st, raw_root, out_root)
    result={}
    for raw_dir in dict.fromkeys(RAW_DIR[st] for st in streams):
        group=[st for st in streams if RAW_DIR[st]==raw_dir]
        result.update(_convert_group(day, group, raw_root, out_root, settings))
    return result


def _convert_group(day, streams, raw_root, out_root, settings):
    s=dict(S0, **(settings or {})); d0=day_us(day); d1=d0+86400000000; nd=next_day(day)
    src=os.path.join(raw_root,RAW_DIR[streams[0]])
    raw={st:{} for st in streams}; stats={st:dict(rows=0,unmapped_dir={},coin_kind_disagree=0) for st in streams}
    present=[];holes=[];edge=dict(given=0,taken=0);last_bn=[-1];last_bt=[None]
    writers={}; paths={}
    for st in streams:
        od=os.path.join(out_root,st,'day='+day);os.makedirs(od,exist_ok=True)
        pp=os.path.join(od,'part.parquet');paths[st]=pp
        writers[st]=pq.ParquetWriter(pp+'.tmp',pa.schema([(c,t) for c,t,_ in SCHEMA[st]]),compression=s['compression'])
    def hour(path,keep):
        cols={st:_Cols(st) for st in streams};pending={st:[] for st in streams}
        counts={st:dict(rows=0,unmapped_dir={},coin_kind_disagree=0) for st in streams};nb=0;it=_Blocks(path)
        for b in it:
            bt=t_us(b['block_time']);action=keep(bt)
            if action=='stop':it.prefix_complete=True;break
            if action=='skip':continue
            if b['block_number']<=last_bn[0]:raise ValueError('block order: refused')
            last_bn[0]=b['block_number'];last_bt[0]=bt;nb+=1
            for st in streams:
                if st=='fills':_fills(b,cols[st],counts[st])
                else:_misc(b,cols[st],counts[st],st)
                if len(cols[st].c[cols[st].names[0]])>=s['flush_rows']:
                    pending[st].append(cols[st].table(st));cols[st]=_Cols(st)
        return cols,pending,counts,nb,it.status
    def flush(cols,pending,counts):
        for st in streams:
            for table in pending[st]+[cols[st].table(st)]:
                if table.num_rows:writers[st].write_table(table,row_group_size=s['row_group_rows'])
            stats[st]['rows']+=counts[st]['rows'];stats[st]['coin_kind_disagree']+=counts[st]['coin_kind_disagree']
            for k,v in counts[st]['unmapped_dir'].items():stats[st]['unmapped_dir'][k]=stats[st]['unmapped_dir'].get(k,0)+v
    def keep_day(bt):
        if bt>=d1:raise ValueError('block_time outside requested day in own hour: refused')
        if bt<d0:edge['given']+=1;return 'skip'
        return 'keep'
    try:
        for h in range(24):
            path=os.path.join(src,day,str(h)+'.lz4')
            if not os.path.isfile(path):holes.append(h);continue
            old=edge['given'],last_bn[0],last_bt[0]
            cols,pending,counts,nb,status=hour(path,keep_day)
            if status!='OK':holes.append(h);edge['given'],last_bn[0],last_bt[0]=old
            else:flush(cols,pending,counts);present.append(h)
            sha=_sha16_file(path)
            for st in streams:raw[st][day+'/'+str(h)+'.lz4']=dict(sha16=sha,size=os.path.getsize(path),blocks=nb,rows=counts[st]['rows'] if status=='OK' else 0,status=status)
        own_last=last_bt[0];pn=os.path.join(src,nd,'0.lz4');nxt={st:{} for st in streams};tail=dict(complete=False,status='MISSING')
        if os.path.isfile(pn):
            cols,pending,counts,nb,status=hour(pn,lambda bt:'stop' if bt>=d1 else 'keep')
            if status=='OK':edge['taken']=nb;flush(cols,pending,counts);tail=dict(complete=True,status='OK')
            else:tail=dict(complete=False,status=status)
            sha=_sha16_file(pn)
            for st in streams:nxt[st]={nd+'/0.lz4':dict(sha16=sha,size=os.path.getsize(pn),blocks=nb,rows=counts[st]['rows'],status=status)}
    except BaseException:
        for st,w in writers.items():w.close();os.replace(paths[st]+'.tmp',paths[st]+'.tmp.failed')
        raise
    result={}
    for st,w in writers.items():
        w.close();pp=paths[st]
        with open(pp+'.tmp','rb') as f:os.fsync(f.fileno())
        os.replace(pp+'.tmp',pp)
        man=dict(day=day,stream=st,raw=raw[st],raw_next_head=nxt[st],hours_present=present,hole_hours=holes,rows=stats[st]['rows'],part_sha16=_sha16_file(pp),
            edge_blocks=dict(taken_from_next=edge['taken'],given_to_previous=edge['given']),tail_complete=tail['complete'],tail_status=tail['status'],own_last_block_time_us=own_last,
            unmapped_dir=stats[st]['unmapped_dir'],coin_kind_disagree=stats[st]['coin_kind_disagree'],code_sha16=_sha16_file(os.path.realpath(__file__)),
            catalog_sha16=_sha16_text(catalog_text()),settings_sha16=_sha16_text(json.dumps(s,sort_keys=True)),decoder=_decoder(),partial=(st!='fills' and day=='20250927'))
        _write_whole(os.path.join(os.path.dirname(pp),'manifest.json'),lambda tmp,m=man:open(tmp,'w').write(json.dumps(m,indent=1,sort_keys=True)+'\n'))
        result[st]=man
    return result


def verify_vintage(first,last,root,receipt,expected_code='78fa56c57aaf2ab9'):
    """Read-only verify existing converted parts; atomically publish one inventory."""
    from pathlib import Path
    law=_law();law._valid_day(first);law._valid_day(last)
    if first>last:raise ValueError('BAD_DAY: reversed range')
    result=[];day=first
    while day<=last:
        if day>='20260301' or law.store_refusal('hl_node_cols',day,'research'):raise ValueError('STORE_REFUSED')
        if (Path(__import__('os').environ['CTXG_GATE'])).read_text().splitlines()[0]!='RUN':raise RuntimeError('NO_GATE')
        for st in RAW_DIR:
            folder=Path(root)/st/('day='+day);mp=folder/'manifest.json';m=json.loads(mp.read_text())
            if m['day']!=day or m['stream']!=st or m['code_sha16']!=expected_code:raise ValueError('VINTAGE_MISMATCH')
            sha=_sha16_file(folder/'part.parquet')
            if sha!=m['part_sha16']:raise ValueError('PART_MISMATCH')
            result.append(dict(stream=st,day=day,part_sha16=sha,manifest_sha16=_sha16_file(mp),code_sha16=m['code_sha16']))
        day=next_day(day)
    output=dict(status='COMPLETE_VERIFIED_VINTAGE',first=first,last=last,root=str(Path(root).resolve()),parts=result)
    _write_whole(str(receipt),lambda p:open(p,'w').write(json.dumps(output,indent=2,sort_keys=True)+'\n'))
    return output


def _law():
    import importlib.util
    p = os.path.join(FORENSICS, 'team', 'LAB3', 'code', 'lab3', 'law.py')
    sp = importlib.util.spec_from_file_location('lab3_law', p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def read(day, stream, columns=None, coins=None, purpose='research', root=OUT_ROOT, from_us=None, to_us=None):
    law = _law(); why = law.store_refusal('hl_node_cols', day, purpose)       # LAB1 M1: never borrow another store's seal
    if why:
        raise PermissionError('hl_node_read %s %s for %s refused: %s' % (stream, day, purpose, why))
    p = os.path.join(root, stream, 'day=%s' % day, 'part.parquet')
    man = json.load(open(os.path.join(os.path.dirname(p), 'manifest.json')))
    if _sha16_file(p) != man['part_sha16']:                                    # LAB1 SHOULD: the part is the one its manifest names
        raise ValueError('hl_node_read %s %s: part sha16 differs from its manifest: refused' % (stream, day))
    clock = 'block_time_us'
    flt = ([('coin', 'in', list(coins))] if coins else []) + ([(clock, '>=', int(from_us))] if from_us is not None else []) + \
          ([(clock, '<', int(to_us))] if to_us is not None else [])
    cols = list(columns) if columns else None
    return pq.read_table(p, columns=cols, filters=flt or None)


def main(a):
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--first'); ap.add_argument('--last'); ap.add_argument('--stream', default='all')
    ap.add_argument('--raw', default=RAW_ROOT); ap.add_argument('--out', default=OUT_ROOT); o = ap.parse_args(a)
    if o.cmd != 'convert':
        raise SystemExit('only: convert')
    sts = S0['streams'] if o.stream == 'all' else [o.stream]; d = o.first
    while d <= o.last:
        for st, m in convert_many(d, sts, o.raw, o.out).items():
            print('CONVERTED %s %s rows %d holes %s part %s' % (d, st, m['rows'], m['hole_hours'], m['part_sha16']), flush=True)
        d = next_day(d)


if __name__ == '__main__':
    main(sys.argv[1:])
