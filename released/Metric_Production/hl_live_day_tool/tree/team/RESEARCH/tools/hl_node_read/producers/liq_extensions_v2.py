"""N1/N2: extensions of HLLIQX, with no new raw reader or storage engine."""
import numpy as np

NAMES=tuple('S%02d'%i for i in range(7,15))

def add(day,out,fills,prev_fills,manifest,prev_manifest,coin_map,core):
    d0=core.day0_us(day); u=core.grid(day); step=core.STEP_US
    tabs=[x for x in (fills,prev_fills if prev_manifest is not None else None) if x is not None and len(x['block_time_us'])]
    required=('block_time_us','coin','account','tid','px','sz','side','start_position','is_liquidated_account')
    missing=any(any(k not in t for k in required) for t in tabs)
    A={k:np.concatenate([np.asarray(t[k]) for t in tabs]) for k in required} if tabs and not missing else None
    h=core._hole_points(day,manifest,prev_manifest,61_000_000); nh=core._no_history(day,61_000_000)
    for hl,ours in coin_map.items():
        if ours is None:continue
        o=out[ours]; base=np.where(nh,'NO_HISTORY',np.where(h,'HOLE','')).astype(object)
        S={n:np.zeros(len(u)) for n in NAMES}; bad=np.zeros(len(u),bool); both=np.zeros(len(u),bool)
        for n in ('S07','S08','S09','S10'):S[n][:]=np.nan
        if A is not None:
            keep=(A['coin']==hl)&(A['block_time_us']>d0-61_000_000)&(A['block_time_us']<=u[-1]-core.DELAY_US)
            a={k:v[keep] for k,v in A.items()}; liq=a['is_liquidated_account'].astype(bool)
            kbin=-((-(a['block_time_us'].astype(np.int64)-d0+core.DELAY_US))//step)
            usd=a['px'].astype(float)*a['sz'].astype(float)
            for side,topn,hhin in (('A','S07','S09'),('B','S08','S10')):
                take=liq&(a['side']==side)
                if not take.any():continue
                _,ac=np.unique(a['account'][take].astype('U'),return_inverse=True)
                points=(kbin[take,None]+np.arange(12)).ravel()
                ids=np.repeat(ac,12); weights=np.repeat(usd[take],12)
                valid=(points>=0)&(points<len(u)); points,ids,weights=points[valid],ids[valid],weights[valid]
                key,inv=np.unique(np.c_[points,ids],axis=0,return_inverse=True)
                x=np.bincount(inv,weights=weights); totals=np.bincount(key[:,0],weights=x,minlength=len(u))
                mx=np.zeros(len(u)); np.maximum.at(mx,key[:,0],x)
                sq=np.bincount(key[:,0],weights=x*x,minlength=len(u)); good=totals>0
                S[topn][good]=mx[good]/totals[good]; S[hhin][good]=sq[good]/totals[good]**2
            # Join only ids containing a liquidated account, sorted once; loop is over liquidation trades.
            order=np.argsort(a['tid'],kind='stable'); tids=a['tid'][order]
            for tid in np.unique(a['tid'][liq]):
                l,r=np.searchsorted(tids,tid,'left'),np.searchsorted(tids,tid,'right'); ix=order[l:r]
                start=int(kbin[ix].max()); pts=np.arange(max(0,start),min(len(u),start+12))
                valid=(len(ix)==2 and len(np.unique(a['account'][ix]))==2 and set(a['side'][ix])=={'A','B'}
                       and a['px'][ix[0]]==a['px'][ix[1]] and a['sz'][ix[0]]==a['sz'][ix[1]]
                       and a['block_time_us'][ix[0]]==a['block_time_us'][ix[1]])
                if not valid:
                    # Each observed fragment taints its entire eligible window, including before its later mate.
                    for j in ix:bad[max(0,int(kbin[j])):min(len(u),int(kbin[j])+12)]=True
                    continue
                if liq[ix].sum()==2:
                    both[pts]=True;continue
                forced=ix[liq[ix]][0]; cp=ix[~liq[ix]][0]
                p0=float(a['start_position'][cp]); qty=float(a['sz'][cp]); price=float(a['px'][cp])
                if not np.isfinite(p0) or qty<0 or not np.isfinite(price):bad[pts]=True;continue
                buy=a['side'][cp]=='B'; close=min(qty,max(-p0 if buy else p0,0.)); opened=qty-close
                op,cl=('S11','S12') if a['side'][forced]=='A' else ('S13','S14')
                S[op][pts]+=opened*price; S[cl][pts]+=close*price
        for n in NAMES:
            reason=base.copy()
            if missing:reason[reason=='']='MISSING_INPUT'
            elif n in ('S07','S08','S09','S10'):reason[(reason=='')&np.isnan(S[n])]='NO_LIQUIDATION'
            else:reason[(reason=='')&bad]='UNKNOWN_PAIR'
            o[n]=np.where(reason=='',S[n],np.nan);o['empty_reason'][n]=reason
        o['pair_quality']=np.where(bad,'UNKNOWN_PAIR',np.where(both,'BOTH_LIQUIDATED','')).astype(object)
    return out
