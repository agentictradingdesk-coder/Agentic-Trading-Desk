"""N3/N4 computed during the existing minute replay, without a second replay."""
import numpy as np

class MinuteExtensions:
    def __init__(self,u,names,hl,tabs,pv,pr,spans,price_threshold):
        self.u,self.names,self.pv,self.pr=u,names,pv,pr
        self.threshold=price_threshold
        self.values={n:np.full(len(u),np.nan) for n in ('S07','S08','S09')}
        self.reasons={n:np.full(len(u),'HOLE',object) for n in self.values}
        self.prev=None;self.last=-2
        self.hole=np.zeros(len(u),bool)
        for a,z in spans:self.hole|=(u-1_000_000>=a)&(u-61_000_000<z-1)
        parts=[];self.missing=False
        for t in tabs:
            if t is None:continue
            if hasattr(t,'column_names'):
                if 'is_liquidated_account' not in t.column_names:self.missing=True;continue
                from metric_runtime import column
                from metric_runtime.prepared import select_where
                t=select_where(t,('coin','block_time_us','account','side','is_liquidated_account'),{'is_liquidated_account':True})
                g=lambda k:column(t,k)
            else:
                if 'is_liquidated_account' not in t:self.missing=True;continue
                g=lambda k:np.asarray(t[k])
            keep=(g('coin')==hl)&g('is_liquidated_account').astype(bool)
            if keep.any():parts.append((g('block_time_us')[keep],g('account')[keep].astype('U'),g('side')[keep]))
        self.hits=tuple(np.concatenate([x[i] for x in parts]) for i in range(3)) if parts else (np.array([],np.int64),np.array([],dtype='U'),np.array([],dtype='U'))

    def observe(self,m,indices,pos):
        # Only this coin's accounts participate. The global sorted address ids
        # remain the join key; never allocate the entire venue population/minute.
        indices=np.asarray(indices);pos=np.asarray(pos)
        if self.last==m-1:
            previous_indices,before=self.prev
            if self.pr[m-1]=='':
                cohort=np.abs(before)*self.pv[m-1]>=self.threshold
                wanted=previous_indices[cohort]
                at=np.searchsorted(indices,wanted);have=at<len(indices)
                if len(indices):have &= indices[np.minimum(at,len(indices)-1)]==wanted
                current=np.zeros(len(wanted));current[have]=pos[at[have]]
                self.values['S09'][m]=float((current-before[cohort]).sum())
                self.reasons['S09'][m]=''
            else:self.reasons['S09'][m]='NO_PRICE'
            for n,side,sign in (('S07','A',1),('S08','B',-1)):
                q=np.maximum(before*sign,0.);den=q.sum()
                if self.hole[m]:reason='HOLE'
                elif self.missing:reason='MISSING_INPUT'
                elif den==0:reason='NO_POSITIONS'
                else:
                    t,a,s=self.hits
                    active=(t>self.u[m]-61_000_000)&(t<=self.u[m]-1_000_000)&(s==side)
                    # names is the sorted unique account dictionary from PM._tables.
                    # Search the few hit addresses, never sort the entire account universe per minute.
                    hit=np.unique(a[active])
                    ix=np.searchsorted(self.names,hit)
                    valid=ix<len(self.names)
                    if len(self.names):valid &= self.names[np.minimum(ix,len(self.names)-1)]==hit
                    ix=ix[valid];at=np.searchsorted(previous_indices,ix);valid=at<len(previous_indices)
                    if len(previous_indices):valid &= previous_indices[np.minimum(at,len(previous_indices)-1)]==ix
                    self.values[n][m]=float(q[at[valid]].sum()/den);reason=''
                self.reasons[n][m]=reason
        self.prev=(indices.copy(),pos.copy());self.last=m

    def finish(self,output):
        base=output['empty_reason']['S01']
        for name in self.reasons:
            # A known zero current stock is not missing prior-cohort evidence:
            # fully closing 200 coins can yield a hit share of 1 and delta -200.
            bad=np.isin(base,['HOLE','NO_HISTORY','STALE_SNAPSHOT','NOT_LISTED'])
            self.reasons[name][bad]=base[bad]
            self.values[name][bad]=np.nan
            # A valid current state after a gap still has an unavailable predecessor.
            missing=(self.reasons[name][1:]=='HOLE') & ~bad[1:] & bad[:-1]
            self.reasons[name][1:][missing]=base[:-1][missing]
        output.update(self.values);output['empty_reason'].update(self.reasons)
        return output
