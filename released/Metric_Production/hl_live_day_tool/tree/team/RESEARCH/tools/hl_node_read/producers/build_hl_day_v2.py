"""Reusable unsigned HL day build into an isolated proof root, never shared stores.

One canonical reader, all five candidate producers, admission before writes,
canonical writer and a final completion receipt. No outcomes or March+ values.
"""
import argparse,datetime as dt,hashlib,json,resource,signal,sys,time
from pathlib import Path
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import run_hl_producers_v2 as R
from write_hl_v2 import write_family,write_job,W
from exact_release_v2 import check as check_release
from metric_runtime import required_families,required_streams

from input_policy_v2 import check_day,check_output,resolve_coins

F=R.F;DATA=F/'team/OUTSIDE/DATA'

def selection(producers=None,metrics=None):
    bindings=json.loads((R.HERE/'CARD_BINDINGS_V2.json').read_text())
    families={c.split('.')[1] for c in bindings}
    if producers and metrics:raise ValueError('choose producers OR metrics')
    if producers:
        if not set(producers)<=families:raise ValueError('unknown producer')
        return {f:None for f in producers}
    if metrics:
        if not set(metrics)<=set(bindings):raise ValueError('unknown metric')
        return {f:{c.split('.')[2] for c in metrics if c.split('.')[1]==f} for f in sorted({c.split('.')[1] for c in metrics})}
    return {f:None for f in sorted(families)}

def position_projection(table,coins):
    """Keep requested positions and real representatives of every global snapshot.

    The reader still authenticates the whole part. A requested coin absent from a
    complete snapshot remains distinguishable from an absent snapshot. No values
    are synthesized and no source clock is discarded.
    """
    if table is None or not table.num_rows:return table
    native=pc.equal(table['coin_kind'],'PERP').to_numpy(zero_copy_only=False)
    ix=np.flatnonzero(native)
    b=table['block_number'].to_numpy(zero_copy_only=False)[ix]
    t=np.maximum(table['funding_time_us'].to_numpy(zero_copy_only=False)[ix],table['block_time_us'].to_numpy(zero_copy_only=False)[ix])
    first=np.r_[True,(b[1:]!=b[:-1])|(t[1:]!=t[:-1])] if len(ix) else np.zeros(0,bool)
    keep=pc.is_in(table['coin'],value_set=pa.array(coins)).to_numpy(zero_copy_only=False)&native
    keep=keep.copy();keep[ix[first]]=True
    return table.filter(pa.array(keep))

def validate_manifest(m,day,stream):
    if m.get('day')!=day or m.get('stream')!=stream:raise ValueError('manifest identity differs')
    if type(m.get('tail_complete')) is not bool or 'own_last_block_time_us' not in m:raise ValueError('manifest lacks coverage contract')
    expected=hashlib.sha256(Path(R.HN.__file__).read_bytes()).hexdigest()[:16]
    if m.get('code_sha16') not in {expected,'78fa56c57aaf2ab9'}:raise ValueError('unreviewed converter generation: rebuild with the pinned converter')

def input_start(source_day,target_day,stream):
    source_start=R.PX.day0_us(source_day)
    return source_start if stream=='positions' else max(R.PX.day0_us(target_day)-7_261_000_000,source_start)

def preflight(day,coins,out,cols,streams=('fills','positions'),rosters=None):
    check_day(day)
    resolve_coins(coins,rosters=rosters,day=day)
    check_output(out,cols)
    for s in streams:
        m=json.loads((cols/s/('day='+day)/'manifest.json').read_text())
        validate_manifest(m,day,s)

def execute(o):
    from metric_runtime import PreparedInputs
    with PreparedInputs() as prepared:
        return _execute(o, prepared)

def _execute(o, prepared):
    start=time.monotonic();phases={};gate=Path(__import__('os').environ['CTXG_GATE'])
    def guard(*_):
        if gate.read_text().splitlines()[0]!='RUN':raise RuntimeError('gate PAUSE')
        if time.monotonic()-start>o.budget_s:raise TimeoutError('build budget exhausted')
    workers=getattr(o,'workers',1)
    if workers not in (1,2,3,4):raise ValueError('workers must be 1..4')
    guard();identity=check_release();selected=selection(getattr(o,'producers',None),getattr(o,'metrics',None))
    store_root=getattr(o,'store_root',None)
    if store_root is not None:
        from store_policy_v2 import preflight as store_preflight
        store_root=store_preflight(store_root,o.day,selected)
    needed=required_families(selected);streams=required_streams(selected)
    requested=getattr(o,'coin_binding',None)
    rosters=getattr(o,'rosters',None)
    native,binding=resolve_coins(o.coins,rosters=rosters,day=o.day)
    if requested is not None and requested!=binding:raise ValueError('roster binding changed since period preflight')
    preflight(o.day,o.coins,o.out,o.cols_root,streams,rosters)
    o.coins=native
    o.out.mkdir(parents=True,exist_ok=False)
    old=signal.signal(signal.SIGALRM,guard);signal.setitimer(signal.ITIMER_REAL,.5,.5)
    try:
        pa.set_cpu_count(1);pa.set_io_thread_count(1)
        d0=R.PX.day0_us(o.day);prev=(dt.datetime.strptime(o.day,'%Y%m%d')-dt.timedelta(days=1)).strftime('%Y%m%d')
        tables={};mans={};sources={};t=time.monotonic()
        for day in (prev,o.day):
            for stream,columns,coins in [('fills',R.FILLS,o.coins),('positions',R.POSITIONS,None)]:
                if stream not in streams:tables[day,stream]=None;mans[day,stream]=None;continue
                folder=o.cols_root/stream/('day='+day);mp=folder/'manifest.json'
                if day==prev and (day<'20250901' or not mp.exists()):tables[day,stream]=None;mans[day,stream]=None;continue
                m=json.loads(mp.read_text());validate_manifest(m,day,stream);mans[day,stream]=m
                reader=getattr(o,'input_cache',None)
                read=reader.read if reader is not None else R.HN.read
                # Listing absence requires the entire D-1 positions day, not just
                # the arithmetic warmup tail. Still one authenticated read.
                lower=input_start(day,o.day,stream)
                tables[day,stream]=read(day,stream,columns,coins,root=str(o.cols_root),from_us=lower,to_us=min(d0+86_400_000_000,R.PX.day0_us(day)+86_400_000_000))
                if stream=='positions':tables[day,stream]=position_projection(tables[day,stream],o.coins)
                sources[str(mp)]=hashlib.sha256(mp.read_bytes()).hexdigest()[:16];sources[str(folder/'part.parquet')]=m['part_sha16']
        if getattr(o,'source_map',None):
            from stage_hl_v2 import stable_sources
            sources=stable_sources(sources,o.source_map,guard)
        phases['read_s']=time.monotonic()-t;t=time.monotonic()
        ft=tables[o.day,'fills'];pt=tables[o.day,'positions'];pf=tables[prev,'fills'];pp=tables[prev,'positions']
        m=mans[o.day,'fills'];pm=mans[prev,'fills'];prev_built=pf is not None
        ph=pm['hole_hours'] if pm else [];coin_map={c:c for c in o.coins}
        from calculation_jobs_v2 import calculate,compute
        if workers>1 and len(o.coins)>1:
            outputs,previous,position_state,calculation_jobs,kernel_times=compute(o.day,o.coins,needed,ft,pt,pf,pp,m,pm,workers=workers,gate=gate,deadline=start+o.budget_s)
        else:
            outputs,previous,kernel_times,position_state=calculate(o.day,o.coins,needed,ft,pt,pf,pp,m,pm)
            calculation_jobs=[]
        price=outputs.get('HLPX',{});forced=outputs.get('HLLIQX',{});flow=outputs.get('HLFLOWX',{});minute=outputs.get('HLPOSM',{})
        spans=[]
        for x,d in [(m,d0),(pm,d0-86_400_000_000)]:
            if x and not x['tail_complete']:
                last=x['own_last_block_time_us'];spans.append((d if last is None else int(last)+1,d+86_400_000_000))
        phases['compute_s']=time.monotonic()-t;t=time.monotonic()
        jobs=[]
        if 'HLPX' in needed:jobs.append(('HLPX',lambda: R.PX.raw_check(o.day,price,ft,pf,m['hole_hours'],coin_map,prev_built)))
        if 'HLLIQX' in needed:jobs.append(('HLLIQX',lambda: R.LIQ.raw_check(o.day,forced,R.arrays(ft),R.arrays(pf) if pf is not None else None,m,pm,coin_map)))
        if 'HLFLOWX' in needed:jobs.append(('HLFLOWX',lambda: R.FLOW.raw_check(o.day,flow,ft,pf,m['hole_hours'],coin_map,positions=pt,prev_built=prev_built,prev_hole_hours=ph)))
        if 'HLPOSX' in needed:jobs.append(('HLPOSX',lambda: R.POS.raw_check(o.day,outputs['HLPOSX'],pt,pp,coin_map,pp is not None)))
        if 'HLPOSM' in needed:jobs.append(('HLPOSM',lambda: R.PM.raw_check(o.day,minute,pt,pp,ft,pf,coin_map,prev_built and pp is not None,hole_hours=m['hole_hours'],prev_hole_hours=ph,missing_spans=spans,prepared_positions=position_state)))
        from validation_policy_v2 import basic,admit,POLICY
        level=getattr(o,'validation_level','full')
        basic_start=time.monotonic()
        daily_check=basic(o.day,outputs,o.coins,needed)
        basic_seconds=time.monotonic()-basic_start
        checks,admission_seconds=admit(level,[(name,fn,(),{}) for name,fn in jobs],guard)
        validation=dict(policy=POLICY,level=level,full_day=getattr(o,'validation_full_day',o.day),
            full_receipt=getattr(o,'validation_full_receipt',str(o.out/'COMPLETE.json')),
            basic=daily_check,basic_seconds=basic_seconds,
            arithmetic='CHECKED' if level=='full' and all(c['ok'] for c in checks.values()) else 'NOT_CHECKED_TODAY')
        phases['admission_s']=time.monotonic()-t
        (o.out/'ADMISSION.json').write_text(json.dumps(checks,indent=2)+'\n')
        (o.out/'VALIDATION.json').write_text(json.dumps(validation,indent=2)+'\n')
        if level=='full' and not all(c['ok'] for c in checks.values()):raise ValueError('producer admission failed; see ADMISSION.json; no values written')
        # Every family has finite valued cells and declared empty reasons before any write.
        coverage={}
        for family,out in outputs.items():
            coverage[family]={}
            for coin,data in out.items():
                coverage[family][coin]={}
                for name,reason in data['empty_reason'].items():
                    good=reason==''
                    if not np.isfinite(data[name][good]).all():raise ValueError('nonfinite valued output '+family+'.'+name)
                    coverage[family][coin][name]=dict(valued=int(good.sum()),empty=int((~good).sum()))
        for family,part in outputs.items():
            outputs[family]={binding['native_to_output'][c]:value for c,value in part.items()}
        for family,part in previous.items():
            previous[family]={binding['native_to_output'][c]:value for c,value in part.items()}
        t=time.monotonic()
        from metric_runtime.parallel import run_jobs
        root=store_root if store_root is not None else o.out/'store'
        if store_root is not None:store_preflight(store_root,o.day,selected)
        root.mkdir(exist_ok=store_root is not None);W._format(root)
        jobs=[(o.day,family,outputs[family],root,sources,previous.get(family),names) for family,names in selected.items()]
        weights=[len(output)*len(next(iter(output.values()))['u_us'])*(len(names) if names is not None else len(next(iter(output.values()))['empty_reason'])) for _,_,output,_,_,_,names in jobs]
        write_jobs=run_jobs(write_job,jobs,workers=workers,weights=weights,gate=gate,deadline=start+o.budget_s)
        phases['write_s']=time.monotonic()-t
        receipt=dict(status='COMPLETE_OWNER_BUILD_REVIEW_PENDING' if store_root is not None else 'COMPLETE_UNSIGNED_PROOF',store_root=str(root),day=o.day,coins=binding['requested'],coin_binding=binding,seconds=time.monotonic()-start,phases=phases,
            validation=validation,admission_seconds=admission_seconds,workers=workers,calculation_jobs=calculation_jobs,write_jobs=write_jobs,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,preparation_cache=dict(prepared.stats),kernel_seconds=kernel_times,sources=sources,coverage=coverage,release=identity,selected={f:sorted(n) if n is not None else 'ALL' for f,n in selected.items()},
            limitations=['No release approval or research adoption','Missing preceding source stays unknown; new prior-account cohort readings declare first-minute HOLE','Native units retained under explicit alias mapping'],
            code_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in R.HERE.glob('*v2.py')})
        (o.out/'COMPLETE.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
    except BaseException as e:
        (o.out/'FAILED.json').write_text(json.dumps(dict(status='INCOMPLETE',error=str(e),seconds=time.monotonic()-start,phases=phases,kernel_seconds=locals().get('kernel_times',{}),preparation_cache=dict(prepared.stats)))+'\n');raise
    finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)

def main():
    p=argparse.ArgumentParser();p.add_argument('--day',required=True);p.add_argument('--coins',default='BTC')
    p.add_argument('--rosters',type=Path,help='roster directory or forensics root; use ROSTER:AUTO for dated membership')
    p.add_argument('--cols-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--budget-s',type=float,default=60)
    o=p.parse_args();o.coins=o.coins.split(',');r=execute(o);print(json.dumps({k:r[k] for k in ('status','seconds','phases','peak_rss_bytes')}))
if __name__=='__main__':main()
