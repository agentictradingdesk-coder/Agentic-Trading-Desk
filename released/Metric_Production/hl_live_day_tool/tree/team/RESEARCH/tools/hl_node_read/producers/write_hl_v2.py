"""Canonical HL output adapter; no second value format or publication protocol.

Q01 is categorical WORD JSON; Q02-Q05 are numeric age/count diagnostics.
Continuous values never enter the bounded WORD dictionary. A proof_window marks
every unobserved cell NOT_IN_PROOF; a short acceptance run cannot masquerade as
a complete produced day. Multi-family publication is not atomic.
"""
import json,sys
from pathlib import Path
import numpy as np
F=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(F/'team/LAB3/code'))
import metric_runtime  # establish the shared runtime path
from producer_runtime.canonical import writer as W

COUNTS={'HLPX':{'S03'},'HLLIQX':{'S03','S04'},'HLFLOWX':{'S12','S13'},'HLPOSX':{'S05','S06'}}
QUALITY={'Q02':('snapshot_age_s','age_s'),'Q03':('unmapped','unmapped_dir'),'Q04':('dir_disagree',),'Q05':('accounts',)}

def names_for(o):
    return sorted(o['empty_reason'])+['Q01']+[n for n,fields in QUALITY.items() if any(k in o for k in fields)]

def stale_for(o,family,name):
    if family=='HLPX' and name!='S01' or family=='HLPOSM' and name not in ('S01','S02','S03','S04'):
        return np.zeros(len(o['u_us']),np.int64)
    return np.asarray(o.get('stale',np.zeros(len(o['u_us']))),np.int64)

def rows(day,o,family,name,proof_window=None):
    u=np.asarray(o['u_us'],np.int64);k=len(u);quality=name=='Q01';numeric_quality=name in QUALITY
    reason=np.full(k,'',object) if quality or numeric_quality else np.asarray(o['empty_reason'][name],object).copy()
    if numeric_quality:
        field=next(f for f in QUALITY[name] if f in o);values=np.asarray(o[field],np.float64)
        reason[~np.isfinite(values)]='NO_SOURCE_AGE' if name=='Q02' else 'MISSING_INPUT'
        source='S03' if family=='HLPX' and name=='Q03' else 'S07' if name in ('Q03','Q04') else 'S01'
        sr=o.get('empty_reason',{}).get(source)
        if name!='Q02' and sr is not None:
            bad=(sr!='')&(sr!='NO_POSITIONS');reason[bad]=sr[bad]
    if proof_window is not None:reason[(u<proof_window[0])|(u>=proof_window[1])]='NOT_IN_PROOF'
    valid=reason=='';bits=np.full(k,None,object);txt=np.full(k,None,object)
    if quality:
        flags=o.get('flags')
        texts={}
        for i in np.flatnonzero(valid):
            q={'flags':str(flags[i]) if flags is not None else ''}
            for key in ('pair_quality',):
                if key in o:
                    v=o[key][i]
                    q[key]=float(v) if np.issubdtype(np.asarray(v).dtype,np.number) and np.isfinite(v) else None if np.issubdtype(np.asarray(v).dtype,np.number) else str(v)
            key=tuple(sorted(q.items()))
            if key not in texts:texts[key]=json.dumps(q,sort_keys=True,allow_nan=False,separators=(',',':'))
            txt[i]=texts[key]
        kinds=np.where(valid,3,0)
    else:
        if not numeric_quality:values=np.asarray(o[name],np.float64)
        if not np.isfinite(values[valid]).all():raise ValueError('valued output must be finite: '+family+'.'+name)
        count=name in COUNTS.get(family,set()) or name in ('Q03','Q04','Q05')
        if count and np.any((values[valid]!=np.floor(values[valid]))|(values[valid]<0)):raise ValueError('invalid count')
        bits[valid]=values[valid].view(np.uint64).tolist();kinds=np.where(valid,2 if count else 1,0)
    return dict(day=np.full(k,int(day),np.int64),as_of_us=u,known_at_us=u,value_kind=kinds,
                value_bits=bits,value_txt=txt,empty_reason=reason,stale=np.zeros(k,np.int64) if quality or numeric_quality else stale_for(o,family,name))

def previous_boundary(o):
    """The complete current grid dominates older rows; retain the prior boundary.

    Keep no_prev semantics unchanged and still pass the canonical writer. This
    does not trim source lookback or change calculation history.
    """
    n=len(o['u_us'])
    def trim(v):
        if isinstance(v,dict):return {k:trim(x) for k,x in v.items()}
        if isinstance(v,np.ndarray) and v.ndim and len(v)==n:return v[-1:]
        return v
    return trim(o)

def write_family(day,family,output,root,sources,previous=None,proof_window=None,selected_names=None):
    from input_policy_v2 import check_day
    check_day(str(day))
    step=60 if family in ('HLPOSX','HLPOSM') else 5
    coins=sorted(output);codes={};catalog={};names=names_for(next(iter(output.values())))
    if selected_names is not None:
        if not set(selected_names)<=set(names):raise ValueError('unknown selected reading')
        names=[n for n in names if n in selected_names or n.startswith('Q')]
    for n in names:
        code='X1.'+family+'.'+n;per={}
        for coin in coins:
            o=output[coin]
            if len(o['u_us'])!=86400//step or np.any(np.diff(o['u_us'])!=step*1_000_000):raise ValueError('invalid full grid')
            parts=([rows(W._prev(int(day)),previous_boundary(previous[coin]),family,n)] if previous is not None else [])+[rows(day,o,family,n,proof_window)]
            per[coin]={k:np.concatenate([a[k] for a in parts]) for k in parts[0]}
        codes[code]=dict(step=step,kind='WORD' if n=='Q01' else 'NUMBER',rows=per,no_prev=previous is None)
        catalog[code]=dict(kind='CLOCK',clock=step,scope='coin',exact_k=True)
    seal='OWNER_AUTHORIZED_BUILD; independent review pending' if Path(root)==Path('${HOME_DIR}/volat_store/lab_days') else 'ISOLATED CANDIDATE PROOF; unreviewed; no research adoption'
    return W.write_part(str(root),int(day),'X1.'+family,codes,coins,catalog=catalog,sources=sources,seal=seal)


def write_job(day,family,output,root,sources,previous,names):
    """One disjoint canonical part; return small telemetry, never a second store."""
    import resource,time
    began=time.monotonic()
    write_family(day,family,output,root,sources,previous=previous,selected_names=names)
    return dict(family=family,seconds=time.monotonic()-began,
                peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
