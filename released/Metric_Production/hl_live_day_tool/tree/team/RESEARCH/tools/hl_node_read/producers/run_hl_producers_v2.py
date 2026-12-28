"""Bounded actual-input acceptance command; values remain in the canonical format.

This command checks a window, never publishes incomplete day values as a full day.
"""
import argparse,datetime,hashlib,json,os,sys,time
from pathlib import Path
import numpy as np
import pyarrow as pa
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE.parent.parent))
import hl_node_read as HN
import prod_HLPX_v2 as PX
import prod_HLLIQX_v2 as LIQ
import prod_HLFLOWX_v2 as FLOW
import prod_HLPOSM_v2 as PM
import prod_HLPOSX_v2 as POS

F=HERE.parents[4]
FILLS=('block_time_us','block_number','coin','coin_kind','account','tid','px','sz','side','taker','start_position','dir','liq_user','liq_method','is_liquidated_account')
POSITIONS=('funding_time_us','block_time_us','block_number','account','coin','coin_kind','szi','funding_rate','funding_amount')

def arrays(t):
    from metric_runtime import column
    from producer_runtime.prepared import words
    # Repeated account/coin/direction strings share dictionary objects. Expanding
    # to Python strings per fill can consume gigabytes without adding information.
    return {k:words(t,k) if pa.types.is_string(t.schema.field(k).type) or pa.types.is_large_string(t.schema.field(k).type)
            else column(t,k) for k in t.column_names}

def check_window(day,coin,start_s,minutes,cols_root):
    from input_policy_v2 import check_day
    check_day(day)
    if minutes<1 or minutes>10 or start_s<7260 or start_s+60*minutes>=86400 or start_s%60:
        raise ValueError('window needs same-day two-hour warmup;1..10minutes, minute-aligned start>=7260s, ends before midnight')
    if (Path(__import__('os').environ['CTXG_GATE'])).read_text().splitlines()[0]!='RUN':raise RuntimeError('gate PAUSE')
    pa.set_cpu_count(1);pa.set_io_thread_count(1)
    d0=PX.day0_us(day);lo=d0+int(start_s)*1_000_000;hi=lo+minutes*60_000_000
    # The canonical reader authenticates each full part and applies the existing law.
    ft=HN.read(day,'fills',FILLS,[coin],root=str(cols_root),from_us=lo-7_201_000_000,to_us=hi)
    pt=HN.read(day,'positions',POSITIONS,None,root=str(cols_root),from_us=lo-7_201_000_000,to_us=hi)
    a=arrays(ft);p=arrays(pt)
    m=json.loads((Path(cols_root)/'fills'/('day='+day)/'manifest.json').read_text())
    tail=dict(own_complete=m['tail_complete'],own_last_block_us=m['own_last_block_time_us'],prev_last_block_us=None)
    price=PX.compute_day(day,ft,None,m['hole_hours'],[],{coin:coin},False,tail=tail)
    forced=LIQ.compute_day(day,a,None,m,None,{coin:coin})
    flow=FLOW.compute_day(day,ft,None,m['hole_hours'],[],{coin:coin},False,tail=tail)
    px={coin:dict(u_us=price[coin]['u_us'],S01=price[coin]['S01'],reason=price[coin]['empty_reason']['S01'])}
    liq={coin:dict(u_us=forced[coin]['u_us'],S01=forced[coin]['S01'],S02=forced[coin]['S02'],reason=forced[coin]['empty_reason']['S01'])}
    # Deliberate limited input: inspect only selected window, not unobserved day cells.
    spans=[]
    if m['tail_complete'] is False:
        last=m['own_last_block_time_us']
        spans.append((d0 if last is None else int(last)+1,d0+86_400_000_000))
    minute=PM.compute_day(day,pt,None,ft,None,m['hole_hours'],[],{coin:coin},px,liq,prev_built=False,missing_spans=spans)
    hourly=POS.compute_day(day,pt,None,{coin:coin},px,prev_built=False)
    checks=[]
    def compare(label,got,want):
        equal=(np.isnan(got) and np.isnan(want)) or np.isclose(got,want,rtol=1e-9,atol=1e-9)
        checks.append(dict(check=label,got=float(got) if np.isfinite(got) else None,expected=float(want) if np.isfinite(want) else None,pass_=bool(equal)))
    # Independent slot arithmetic uses literal interval predicates, no producer helper.
    for u in price[coin]['u_us'][(price[coin]['u_us']>=lo)&(price[coin]['u_us']<hi)]:
        ix=int((u-d0)//5_000_000);w=(a['block_time_us']>u-6_000_000)&(a['block_time_us']<=u-1_000_000)
        w &= a['coin_kind']=='PERP'
        buyer=w&(a['side']=='B')&np.isin(a['dir'],PX.MARKET_TRADES);usd=a['px']*a['sz']
        for label,got,want in [('price.count',price[coin]['S03'][ix],buyer.sum()),('price.usd',price[coin]['S04'][ix],usd[buyer].sum()),
            ('flow.buy',flow[coin]['S01'][ix],usd[w&a['taker'].astype(bool)&(a['side']=='B')].sum()),
            ('flow.sell',flow[coin]['S02'][ix],usd[w&a['taker'].astype(bool)&(a['side']=='A')].sum()),
            ('liq.long',forced[coin]['S01'][ix],usd[w&a['is_liquidated_account'].astype(bool)&(a['side']=='A')].sum()),
            ('liq.short',forced[coin]['S02'][ix],usd[w&a['is_liquidated_account'].astype(bool)&(a['side']=='B')].sum())]:
            if price[coin]['empty_reason']['S03'][ix]=='':compare(label+':'+str(int(u)),got,want)
    # A wrong stored answer must fail the same comparator.
    compare('CHECKER_MUTANT',1.,2.);mutant=checks.pop()
    outputs={'HLPX':price,'HLLIQX':forced,'HLFLOWX':flow,'HLPOSM':minute,'HLPOSX':hourly}
    sys.path.insert(0,str(F/'team/LAB3/LAB4/proposals/weekly_routes/code'))
    from hl_metric_reference_v2 import Reference
    ref=Reference(a,p,coin)
    for point in PM.grid(day):
        if not lo<=point<hi:continue
        for code,(want,reason) in ref.at(int(point)).items():
            _,family,name=code.split('.');o=outputs[family][coin];j=int(np.searchsorted(o['u_us'],point))
            compare(code+':'+str(int(point)),o[name][j],want)
            checks[-1]['expected_reason']=reason;checks[-1]['actual_reason']=str(o['empty_reason'][name][j])
            checks[-1]['pass_'] &= reason==o['empty_reason'][name][j]
    coverage={}
    for family,dd in outputs.items():
        o=dd[coin];sel=(o['u_us']>=lo)&(o['u_us']<hi)
        coverage[family]={n:dict(valued=int(((r=='')&sel).sum()),unknown=int(((r!='')&sel).sum())) for n,r in o['empty_reason'].items()}
    sources={}
    for stream in ('fills','positions'):
        mp=Path(cols_root)/stream/('day='+day)/'manifest.json'
        sources[str(mp)]=hashlib.sha256(mp.read_bytes()).hexdigest()[:16]
        sources[str(mp.with_name('part.parquet'))]=json.loads(mp.read_text())['part_sha16']
    return dict(day=day,coin=coin,start_us=int(lo),end_us=int(hi),fills=ft.num_rows,position_rows=pt.num_rows,sources=sources,
        checks=checks,checker_rejects_corruption=not mutant['pass_'],ok=bool(checks) and all(c['pass_'] for c in checks),
        coverage=coverage,source_part_sha16=m['part_sha16'],scope='Independent table arithmetic and empty reasons for52readings at selected minute points; six aggregates at every selected5s slot. No raw-source or independent-person approval implied.'),outputs

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--day',required=True);ap.add_argument('--coin',default='BTC');ap.add_argument('--start-s',type=int,default=36000)
    ap.add_argument('--minutes',type=int,default=1);ap.add_argument('--cols-root',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True)
    o=ap.parse_args();t=time.monotonic()
    receipt,_=check_window(o.day,o.coin,o.start_s,o.minutes,o.cols_root)
    receipt['seconds']=time.monotonic()-t
    receipt['code_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*v2.py'))}
    o.receipt.parent.mkdir(parents=True,exist_ok=True);o.receipt.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('ok','seconds','fills','position_rows','scope')}))
    return 0 if receipt['ok'] else 1

if __name__=='__main__':raise SystemExit(main())
