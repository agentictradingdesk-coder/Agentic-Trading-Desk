"""Internal HL range adapter for LAYERS chains_v9; no competing public CLI."""
import argparse,datetime as dt,json,time
from pathlib import Path
import build_hl_day_v2 as D
from exact_release_v2 import check
from stage_hl_v2 import Stage,digest
from metric_runtime import required_streams
from metric_runtime.inputs import ConvertedInputs
from validation_policy_v2 import plan as validation_plan

def days(first,last):
    a=dt.datetime.strptime(first,'%Y%m%d').date();b=dt.datetime.strptime(last,'%Y%m%d').date()
    D.check_day(first);D.check_day(last)
    if a>b:raise ValueError('BAD_DAY: ordered BUILD dates required')
    return [(a+dt.timedelta(days=i)).strftime('%Y%m%d') for i in range((b-a).days+1)]

def verify_store(root,day,guard=lambda:None,parts=None):
    from lab3.days import Days
    rd=Days(str(root),'check');files={};codes=[]
    for p in sorted((root/('day='+day)).glob('X1.*')):
        if parts is not None and p.name not in parts:continue
        index=json.loads((p/'index.json').read_text())
        for code in index['readings']:
            for field in ('k','o','e','w' if code.endswith('.Q01') else 'v'):
                guard();rd.read(code,field,[day],index['coins'])
            codes.append(code)
        for f in p.rglob('*'):
            if f.is_file():files[str(f)]=digest(f,guard)
    if not codes:raise ValueError('no output readings')
    return dict(codes=codes,files=files)

def execute(o):
    gate=Path(__import__('os').environ['CTXG_GATE'])
    def guard():
        if gate.read_text().splitlines()[0]!='RUN':raise RuntimeError('gate PAUSE')
    guard();identity=check();period=days(o.first,o.last)
    validation=validation_plan(period,getattr(o,'validation','weekly'))
    rosters=getattr(o,'rosters',None)
    bindings={day:D.resolve_coins(o.coins,rosters=rosters,day=day)[1] for day in period}
    selected=D.selection(getattr(o,'producers',None),getattr(o,'metrics',None))
    if o.out.exists():raise FileExistsError('preserve earlier period attempt; choose a new output root')
    # Refuse missing inputs before starting a partial range.
    streams=required_streams(selected)
    for day in period:D.preflight(day,o.coins,o.out/('day='+day),o.cols_root,streams,rosters)
    store_root=getattr(o,'store_root',None)
    if store_root is not None:
        from store_policy_v2 import preflight as store_preflight
        for day in period:store_preflight(store_root,day,selected)
    o.out.mkdir(parents=True,exist_ok=False);completed=[];day=None;stage=None
    inputs=ConvertedInputs(D.R.HN.read)
    try:
        stage_root=getattr(o,'stage_root',None)
        if stage_root is not None:
            allowed=[D.DATA.resolve(),Path('${DATA_DRIVE}/judge_scratch/work_OX-DATA').resolve()]
            if not any(Path(stage_root).resolve().is_relative_to(a) for a in allowed):raise ValueError('stage must be an owned DATA or OX-DATA scratch directory')
            stage=Stage(o.cols_root,stage_root,guard)
        for i,day in enumerate(period):
            guard();t=time.monotonic();prev=(dt.datetime.strptime(day,'%Y%m%d')-dt.timedelta(days=1)).strftime('%Y%m%d')
            if stage:stage.prepare([(prev,False),(day,True)],streams)
            args=argparse.Namespace(day=day,coins=o.coins,rosters=rosters,cols_root=stage.root if stage else o.cols_root,out=o.out/('day='+day),budget_s=o.budget_s,
                producers=getattr(o,'producers',None),metrics=getattr(o,'metrics',None),source_map=stage.entries if stage else None,input_cache=inputs,workers=getattr(o,'workers',1),coin_binding=bindings[day])
            policy=validation[day]
            args.validation_level=policy['level'];args.validation_full_day=policy['full_day']
            args.store_root=store_root
            args.validation_full_receipt=str(o.out/('day='+policy['full_day'])/'COMPLETE.json')
            if policy['level']=='basic' and policy['full_day'] not in [d['day'] for d in completed]:
                raise ValueError('weekly full validation must complete before basic days')
            receipt=D.execute(args);guard()
            verified=verify_store(Path(store_root),day,guard,parts={'X1.'+f for f in selected}) if store_root is not None else verify_store(args.out/'store',day,guard)
            check()
            keep=[day] if i+1<len(period) else []
            inputs.retain(keep,from_us=D.R.PX.day0_us(day)+86_400_000_000-7_261_000_000 if keep else None,full_streams=('positions',))
            cleaned=stage.release(keep) if stage else []
            completed.append(dict(day=day,receipt=str(args.out/'COMPLETE.json'),seconds=receipt['seconds'],total_seconds=time.monotonic()-t,verified=verified,removed_verified_copies=cleaned))
            (o.out/'PROGRESS.json').write_text(json.dumps(dict(completed=completed,total_days=len(period)),indent=2)+'\n')
        check()
        common=bindings[period[0]]
        if any(b!=common for b in bindings.values()):common=None
        result=dict(status='COMPLETE_UNSIGNED_PERIOD',first=o.first,last=o.last,coins=list(dict.fromkeys(c for b in bindings.values() for c in b['requested'])),coin_binding=common,coin_bindings=bindings,release=identity,input_cache=inputs.stats,selected={k:sorted(v) if v else 'ALL' for k,v in selected.items()},days=completed)
        result['validation_plan']=validation
        result['store_root']=str(store_root) if store_root is not None else None
        if store_root is not None:result['status']='COMPLETE_OWNER_BUILD_REVIEW_PENDING'
        (o.out/'PERIOD_COMPLETE.json').write_text(json.dumps(result,indent=2)+'\n');return result
    except BaseException as e:
        (o.out/'PERIOD_FAILED.json').write_text(json.dumps(dict(status='INCOMPLETE',failed_day=day,error=str(e),completed=completed,staging_retained=str(stage.root) if stage else None),indent=2)+'\n')
        raise

if __name__=='__main__':raise SystemExit('Use team/LAYERS/scripts/producers_v6/chains_v9.py launch')
