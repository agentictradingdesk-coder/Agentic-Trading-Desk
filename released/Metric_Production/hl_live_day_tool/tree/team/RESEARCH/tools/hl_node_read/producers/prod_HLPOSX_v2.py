"""Unsigned HLPOSX successor. Contract: ARCH_SUCCESSOR_V2.md and
HO1_V3, HO2_V3, HO3_V3, HO4_V3, PRODUCER_HLPOSX_V3.
Historical releases remain unchanged; modeled availability is not observed arrival.
"""
import numpy as np
import prod_HLPOSM_v2 as PM

GROUP, EDITION = 'HLPOSX', 2
NAMES = tuple('S%02d' % i for i in range(1, 13))

def compute_day(day, positions, prev_positions, coin_map, px, prev_built=True, prepared_positions=None):
    u=PM.grid(day)
    tabs=[t for t in (prev_positions if prev_built else None,positions) if PM._n(t)]
    tk,bk,snaps,_,accounts=prepared_positions if prepared_positions is not None else PM._tables(tabs,[],list(coin_map))
    kin=np.searchsorted(tk+PM.DELAY_US,u,side='right')-1
    have=kin>=0
    age=np.where(have,u-(tk[np.maximum(kin,0)]+PM.DELAY_US),-1) if len(tk) else np.full(len(u),-1)
    base=np.where(~have,'NO_HISTORY' if prev_built else 'HOLE',np.where(age>PM.MAX_AGE_US,'STALE_SNAPSHOT',''))
    # Funding stays attached to its account and block; nulls remain missing.
    from metric_runtime import column,dictionary
    from metric_runtime.grouping import grouped_indices
    funding={}
    for t in tabs:
        kinds=PM._get(t,'coin_kind') if PM._has(t,'coin_kind') else np.repeat('PERP',PM._n(t))
        cc,cd=dictionary(t,'coin');bn=column(t,'block_number')
        keep=(kinds=='PERP') & np.isin(cd,list(coin_map))[cc]
        account=column(t,'account');size=column(t,'szi')
        rate=column(t,'funding_rate') if PM._has(t,'funding_rate') else None
        amount=column(t,'funding_amount') if PM._has(t,'funding_amount') else None
        for (code,b),ix in grouped_indices(cc,bn,mask=keep):
            c=str(cd[code]);acc=account[ix].astype('U')
            if len(np.unique(acc))!=len(acc) or (c,int(b)) in funding:
                raise ValueError('duplicate account or repeated snapshot block')
            funding[c,int(b)]=(size[ix].astype(float),rate[ix].astype(float) if rate is not None else np.full(len(ix),np.nan),
                amount[ix].astype(float) if amount is not None else np.full(len(ix),np.nan))
    out={}
    for hl,ours in sorted(coin_map.items()):
        if ours is None: continue
        S={n:np.full(len(u),np.nan) for n in NAMES}; R={n:base.astype(object).copy() for n in NAMES}
        flags=np.full(len(u),'',object)
        sk={}
        price_times=((tk+PM.DELAY_US)//PM.PX.STEP_US)*PM.PX.STEP_US
        pv,pr=PM._px_at(px.get(ours),price_times)
        for k in range(len(tk)):
            a,p=snaps[hl][k]
            live=np.abs(p)>=PM.ZERO; a,p=a[live],p[live]
            if len(np.unique(a))!=len(a): raise ValueError('duplicate snapshot accounts')
            v={}; e={n:'' for n in NAMES}
            if not len(p):
                e={n:'NO_POSITIONS' for n in NAMES}
            else:
                long=float(p[p>0].sum()); short=float(-p[p<0].sum()); gross=float(np.abs(p).sum())
                v.update(S01=long,S02=short,S05=float((p>0).sum()),S06=float((p<0).sum()),S07=PM._top_share(p,a))
                rank=np.lexsort((a,-np.abs(p)))
                v['S10']=float(np.abs(p[rank[:10]]).sum()/gross)
                if pr[k]!='':
                    for n in ('S03','S04','S08','S09'):e[n]='NO_PRICE'
                else:
                    v.update(S03=long*pv[k],S04=short*pv[k],S08=float(p[np.abs(p)*pv[k]>=PM.BIG_USD].sum()))
                if k==0 or tk[k]-tk[k-1]>PM.MAX_AGE_US:
                    e['S09']='NO_PREVIOUS'
                elif e['S08'] or sk[k-1][1]['S08']:
                    e['S09']='NO_PRICE'
                else:v['S09']=v['S08']-sk[k-1][0]['S08']
                p0,rate,amount=funding[hl,int(bk[k])]
                if not np.isfinite(rate).all(): e['S11']='MISSING_FUNDING'
                else:
                    v['S11']=float(np.median(rate))
                    if len(np.unique(rate))>1:flags[kin==k]='RATE_SPLIT'
                if not np.isfinite(amount[p0>0]).all():e['S12']='MISSING_FUNDING'
                else:v['S12']=float(-amount[p0>0].sum())
            sk[k]=(v,e)
            at=(kin==k)&(base=='')
            for n in NAMES:
                R[n][at]=e[n]
                if not e[n]:S[n][at]=v[n]
        out[ours]=dict(u_us=u,empty_reason=R,flags=flags,
            stale=((age>PM.STALE_US)&have).astype(np.int8),snapshot_age_s=np.where(have,age/1e6,np.nan),**S)
    # Globally observed snapshots distinguish absent listing from missing source.
    for hl,ours in coin_map.items():
        if ours is None or ours not in out:continue
        if prev_built and prev_positions is not None and len(tk) and not any(len(a) for a,p in snaps.get(hl,())):
            for name,reason in out[ours]['empty_reason'].items():
                reason[:]='NOT_LISTED';out[ours][name][:]=np.nan
    return out


def raw_check(day, out, positions, prev_positions, coin_map, prev_built=True):
    """Independent input sums/counts, funding split and carried-clock admission.

    No compute_day call. Numerical fallback is stricter than an unknown instrument
    quantum; RATE_SPLIT is named, never silently treated as a uniform rate.
    """
    tabs=[t for t in (prev_positions if prev_built else None,positions) if PM._n(t)]
    from metric_runtime import column
    from metric_runtime.grouping import grouped_indices
    checks=[];named=[];ok=True
    snapshots={}
    for table in tabs:
        coin=column(table,'coin');block=column(table,'block_number')
        clock=np.maximum(column(table,'funding_time_us'),column(table,'block_time_us'))+PM.DELAY_US
        kind=column(table,'coin_kind') if PM._has(table,'coin_kind') else np.repeat('PERP',len(coin))
        sizes=column(table,'szi').astype(float);accounts=column(table,'account')
        rates=column(table,'funding_rate').astype(float) if PM._has(table,'funding_rate') else np.full(len(coin),np.nan)
        for (c,b),ix in grouped_indices(coin,block,mask=(kind=='PERP')&np.isin(coin,list(coin_map))):
            live=ix[np.abs(sizes[ix])>=PM.ZERO];q=sizes[live]
            lo=float(q[q>0].sum());sh=float(-q[q<0].sum())
            valid=len(np.unique(accounts[ix]))==len(ix) and abs(lo-sh)<=1e-9*max(lo,sh)+1e-12
            key=(str(c),int(b));known=int(clock[ix].max())
            if key in snapshots:valid=False
            snapshots[key]=(known,lo,sh,int((q>0).sum()),int((q<0).sum()),rates[ix])
            checks.append(dict(coin=str(c),block=int(b),known_at_us=known,balance=lo-sh,accounts=len(live),ok=bool(valid)))
            ok &= valid
    global_clocks=sorted({int(t) for table in tabs for t in np.unique(np.maximum(column(table,'funding_time_us'),column(table,'block_time_us'))+PM.DELAY_US)})
    for (hl,b),(known,lo,sh,nlo,nsh,rates) in snapshots.items():
        ours=coin_map[hl]
        if ours is None:continue
        o=out[ours];u=o['u_us'];next_clock=next((t for t in global_clocks if t>known),2**63-1)
        window=(u>=known)&(u<next_clock)&(u-known<=PM.MAX_AGE_US)
        if nlo+nsh:
            for name,expected in [('S01',lo),('S02',sh),('S05',nlo),('S06',nsh)]:
                valid=(o['empty_reason'][name][window]=='') & np.isclose(o[name][window],expected,rtol=1e-9,atol=1e-12)
                if not valid.all():ok=False;named.append(ours+' '+name+' raw snapshot/output mismatch')
        if len(np.unique(rates[np.isfinite(rates)]))>1:
            named.append(ours+' RATE_SPLIT block='+str(b))
            if not np.all(o['flags'][window]=='RATE_SPLIT'):ok=False
    for ours,o in out.items():
        for name,reason in o['empty_reason'].items():
            good=reason=='';age=o['snapshot_age_s']
            if np.any(good & (~np.isfinite(age)|(age<0)|(age>PM.MAX_AGE_US/1e6))):ok=False;named.append(ours+' carry beyond availability/age limit')
    return dict(ok=bool(ok),snapshots=checks,named=named,status='CHECKED' if snapshots else 'NOT_CHECKED_NO_SNAPSHOTS')
