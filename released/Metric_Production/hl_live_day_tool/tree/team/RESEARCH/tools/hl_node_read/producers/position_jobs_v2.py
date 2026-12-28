"""Coin-parallel position calculation from one authenticated prepared state.

No reader, source path, archive decode or output writer runs here. Workers use
full prepared fill increments, plus the small liquidation-only input needed by
the prior-exposure metrics. Snapshot clocks and address rank stay global.
"""
import os,resource,time
from metric_runtime import PreparedInputs
from metric_runtime.parallel import run_jobs
from metric_runtime.prepared import select_where
import prod_HLPOSM_v2 as PM

HIT_COLUMNS=('coin','block_time_us','account','side','is_liquidated_account')

def _job(day,coins,state,px,liq,previous_hits,current_hits,holes,previous_holes,prev_built,spans,carry):
    began=time.monotonic()
    with PreparedInputs():
        result=PM.compute_day(day,None,None,current_hits,previous_hits,holes,previous_holes,
            {c:c for c in coins},px,liq,prev_built=prev_built,carry_in=carry,missing_spans=spans,prepared_positions=state)
    return result,dict(coins=coins,seconds=time.monotonic()-began,pid=os.getpid(),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

def compute(day,state,px,liq,fills,previous_fills,holes,previous_holes,coin_map,prev_built,spans,carry,*,workers,gate,deadline):
    if any(k!=v for k,v in coin_map.items()):raise ValueError('parallel builder requires native identity coin binding')
    coins=sorted(coin_map);count=min(workers,len(coins));bins=[[] for _ in range(count)];load=[0.]*count
    tk,bk,snaps,fil,names=state
    weights={c:max((len(a) for a,_ in snaps.get(c,())),default=0)+len(fil[c][0])/1440 if c in fil else max((len(a) for a,_ in snaps.get(c,())),default=0) for c in coins}
    for c in sorted(coins,key=lambda c:(-weights[c],c)):
        side=min(range(count),key=lambda i:(load[i],len(bins[i]),i));bins[side].append(c);load[side]+=max(1,weights[c])
    def hits(table):
        if table is None:return None
        return select_where(table,HIT_COLUMNS,{'is_liquidated_account':True})
    before,now=hits(previous_fills),hits(fills);jobs=[]
    for group in bins:
        shared=(tk,bk,{c:snaps[c] for c in group if c in snaps},{c:fil[c] for c in group if c in fil},names)
        jobs.append((day,group,shared,{c:px[c] for c in group if c in px},{c:liq[c] for c in group if c in liq},
            before,now,holes,previous_holes,prev_built,spans,{c:carry[c] for c in group if carry and c in carry}))
    completed=run_jobs(_job,jobs,workers=workers,weights=load,gate=gate,deadline=deadline)
    output={};receipts=[]
    for part,receipt in completed:
        if output.keys()&part.keys():raise RuntimeError('duplicate coin partition')
        output.update(part);receipts.append(receipt)
    if set(output)!=set(coins):raise RuntimeError('missing coin partition')
    return {c:output[c] for c in coins},receipts
