"""Small independent card oracle. Never imports converter or producer arithmetic.

Input: dictionaries of canonical raw-field arrays; assumes declared complete sampled
interval. This reference is deliberately row-oriented and intended for short checks.
"""
from collections import defaultdict
import numpy as np

MARKET={'Open Long','Open Short','Close Long','Close Short','Long > Short','Short > Long',
 'Liquidated Cross Long','Liquidated Isolated Long','Liquidated Cross Short','Liquidated Isolated Short','Auto-Deleveraging'}

def records(a):
    if not a:return []
    keys=list(a)
    return [dict(zip(keys,values)) for values in zip(*(a[k] for k in keys))]

class Reference:
    def __init__(self,fills,positions,coin):
        self.coin=coin
        self.f=[r for r in records(fills) if r['coin']==coin and r.get('coin_kind','PERP')=='PERP']
        self.p=[r for r in records(positions) if r.get('coin_kind','PERP')=='PERP']
        self.snaps=sorted({(max(int(r['funding_time_us']),int(r['block_time_us'])),int(r['block_number'])) for r in self.p})
        self.by={b:[r for r in self.p if int(r['block_number'])==b and r['coin']==coin] for _,b in self.snaps}

    def price(self,t):
        rows=[r for r in self.f if r['side']=='B' and r['dir'] in MARKET and r['block_time_us']<=t-1_000_000]
        if not rows:return np.nan,'NO_HISTORY'
        last=max(enumerate(rows),key=lambda z:(z[1]['block_number'],z[0]))[1]
        return (float(last['px']),'') if t-int(last['block_time_us'])<=60_000_000 else (np.nan,'STALE_PRICE')

    def stock(self,t,replay):
        eligible=[(tk,b) for tk,b in self.snaps if tk+1_000_000<=t]
        if not eligible:return {},None,'NO_HISTORY'
        tk,b=eligible[-1]
        if t-tk-1_000_000>3_900_000_000:return {},(tk,b),'STALE_SNAPSHOT'
        p=defaultdict(float)
        for r in self.by[b]:p[str(r['account'])]+=float(r['szi'])
        if replay:
            for r in self.f:
                if r['block_number']>=b and r['block_time_us']<=t-1_000_000:
                    p[str(r['account'])]+=float(r['sz'])*(1 if r['side']=='B' else -1)
        return {a:q for a,q in p.items() if abs(q)>=1e-9},(tk,b),''

    @staticmethod
    def summary(p,price):
        long=sum(q for q in p.values() if q>0);short=-sum(q for q in p.values() if q<0)
        top=sorted(p,key=lambda a:(-abs(p[a]),a))[:100]
        den=sum(abs(p[a]) for a in top)
        return long,short,sum(max(p[a],0) for a in top)/den if den else np.nan,

    def at(self,u,minute=True):
        ans={}
        def put(f,n,v,reason=''):ans[f'X1.{f}.S{n:02}']=(float(v),reason)
        five=[r for r in self.f if u-6_000_000<r['block_time_us']<=u-1_000_000]
        sixty=[r for r in self.f if u-61_000_000<r['block_time_us']<=u-1_000_000]
        usd=lambda r:float(r['px'])*float(r['sz'])
        buys=[r for r in five if r['side']=='B' and r['dir'] in MARKET];amt=sum(usd(r) for r in buys);qty=sum(float(r['sz']) for r in buys)
        v,reason=self.price(u);put('HLPX',1,v,reason);put('HLPX',2,amt/qty if qty else np.nan,'' if qty else 'NO_TRADE')
        put('HLPX',3,len(buys));put('HLPX',4,amt)
        liq5=[r for r in five if r['is_liquidated_account']];liq60=[r for r in sixty if r['is_liquidated_account']]
        put('HLLIQX',1,sum(usd(r) for r in liq5 if r['side']=='A'));put('HLLIQX',2,sum(usd(r) for r in liq5 if r['side']=='B'))
        put('HLLIQX',3,len({r['tid'] for r in liq5}));put('HLLIQX',4,len({r['account'] for r in liq5}))
        tids=defaultdict(float)
        for r in liq60:tids[r['tid']]+=usd(r)
        put('HLLIQX',5,max(tids.values(),default=0))
        total=sum(usd(r) for r in liq60)
        put('HLLIQX',6,sum(usd(r) for r in liq60 if r['liq_method']=='backstop')/total if total else np.nan,'' if total else 'NO_LIQUIDATION')
        for side,n in [('A',7),('B',8)]:
            accounts=defaultdict(float)
            for r in liq60:
                if r['side']==side:accounts[r['account']]+=usd(r)
            den=sum(accounts.values())
            put('HLLIQX',n,max(accounts.values())/den if den else np.nan,'' if den else 'NO_LIQUIDATION')
            put('HLLIQX',n+2,sum((x/den)**2 for x in accounts.values()) if den else np.nan,'' if den else 'NO_LIQUIDATION')
        cp={i:0. for i in range(11,15)};bad=False
        for tid in tids:
            pair=[r for r in sixty if r['tid']==tid]
            if len(pair)!=2 or len({r['account'] for r in pair})!=2 or {r['side'] for r in pair}!={'A','B'} or any(pair[0][k]!=pair[1][k] for k in ('px','sz','block_time_us')):
                bad=True;continue
            forced=[r for r in pair if r['is_liquidated_account']]
            if len(forced)==2:continue
            other=next(r for r in pair if not r['is_liquidated_account'])
            q=float(other['sz']);p0=float(other['start_position']);closed=min(q,max(-p0 if other['side']=='B' else p0,0.))
            n=11 if forced[0]['side']=='A' else 13;cp[n]+=(q-closed)*other['px'];cp[n+1]+=closed*other['px']
        for n,v in cp.items():put('HLLIQX',n,np.nan if bad else v,'UNKNOWN_PAIR' if bad else '')
        for side,n in [('B',1),('A',2)]:put('HLFLOWX',n,sum(usd(r) for r in five if r['side']==side and r['taker']))
        net=[0.]*4;transition=[0.]*4
        for r in sixty:
            if r['taker']:
                magnitude=abs(r['start_position'])*r['px'];group=0 if magnitude<1e4 else 1 if magnitude<1e5 else 2 if magnitude<1e6 else 3
                net[group]+=usd(r)*(1 if r['side']=='B' else -1)
            if r['dir'] in MARKET:
                p0=float(r['start_position']);p1=p0+r['sz']*(1 if r['side']=='B' else -1)
                vals=[max(max(p1,0)-max(p0,0),0),max(max(-p1,0)-max(-p0,0),0),max(max(p0,0)-max(p1,0),0),max(max(-p0,0)-max(-p1,0),0)]
                transition=[a+b*r['px'] for a,b in zip(transition,vals)]
        for n,v in enumerate(net,3):put('HLFLOWX',n,v)
        for n,v in enumerate(transition,7):put('HLFLOWX',n,v)
        total=sum(transition);put('HLFLOWX',11,sum(transition[:2])/total if total else np.nan,'' if total else 'NO_TRADE')
        put('HLFLOWX',12,len({r['tid'] for r in sixty if r['taker'] and usd(r)>=1e6}));put('HLFLOWX',13,len({r['account'] for r in sixty}))
        if not minute:return ans
        for family,replay in [('HLPOSX',False),('HLPOSM',True)]:
            p,k,why=self.stock(u,replay);count=12 if family=='HLPOSX' else 9
            if why or (not p and family=='HLPOSX'):
                for n in range(1,count+1):put(family,n,np.nan,why or 'NO_POSITIONS')
                continue
            long,short,top=self.summary(p,0)
            put(family,1,long);put(family,2,short)
            if family=='HLPOSX':
                tk,b=k;pt=((tk+1_000_000)//5_000_000)*5_000_000;price,pr=self.price(pt)
                put(family,3,long*price,'NO_PRICE' if pr else '');put(family,4,short*price,'NO_PRICE' if pr else '')
                put(family,5,sum(q>0 for q in p.values()));put(family,6,sum(q<0 for q in p.values()));put(family,7,top)
                big=sum(q for q in p.values() if abs(q)*price>=1e6)
                put(family,8,big if not pr else np.nan,'NO_PRICE' if pr else '')
                previous=[x for x in self.snaps if x<k]
                if not previous or tk-previous[-1][0]>3_900_000_000:put(family,9,np.nan,'NO_PREVIOUS')
                else:
                    oldt,oldb=previous[-1];oldpx,opr=self.price(((oldt+1_000_000)//5_000_000)*5_000_000)
                    oldnet=sum(r['szi'] for r in self.by[oldb] if abs(r['szi'])*oldpx>=1e6)
                    old_live=any(abs(r['szi'])>=1e-9 for r in self.by[oldb])
                    put(family,9,big-oldnet if not (pr or opr or not old_live) else np.nan,'NO_PRICE' if pr or opr or not old_live else '')
                ranked=sorted(p,key=lambda a:(-abs(p[a]),a));gross=sum(abs(x) for x in p.values())
                put(family,10,sum(abs(p[a]) for a in ranked[:10])/gross)
                rates=[r['funding_rate'] for r in self.by[b]];amount=[r['funding_amount'] for r in self.by[b] if r['szi']>0]
                for n,values,v in [(11,rates,np.median(rates)),(12,amount,-sum(amount))]:
                    valid=np.isfinite(values).all();put(family,n,v if valid else np.nan,'' if valid else 'MISSING_FUNDING')
            else:
                price,pr=self.price(u);put(family,3,top);put(family,4,sum(q for q in p.values() if abs(q)*price>=1e6) if not pr else np.nan,'NO_PRICE' if pr else '')
                if not p:
                    for n in range(1,5):put(family,n,np.nan,'NO_POSITIONS')
                old,_,oldwhy=self.stock(u-60_000_000,True);opx,opr=self.price(u-60_000_000)
                for side,n,sign in [('A',5,1),('B',6,-1)]:
                    den=sum(max(sign*q,0) for q in old.values());liq=sum(usd(r) for r in liq60 if r['side']==side)
                    why='STALE_SNAPSHOT' if oldwhy else 'NO_PRICE' if opr else 'NO_POSITIONS' if not den else ''
                    put(family,n,liq/(den*opx) if not why else np.nan,why)
                    hit={r['account'] for r in liq60 if r['side']==side}
                    why='HOLE' if oldwhy else 'NO_POSITIONS' if not den else ''
                    put(family,n+2,sum(max(sign*q,0) for a,q in old.items() if a in hit)/den if not why else np.nan,why)
                cohort={a for a,q in old.items() if abs(q)*opx>=1e6}
                why='HOLE' if oldwhy else 'NO_PRICE' if opr else ''
                put(family,9,sum(p.get(a,0)-old[a] for a in cohort) if not why else np.nan,why)
        return ans
