"""Given an alarm or fall at minute 0 and no real move yet, will the real move START within the next k minutes?"""
import numpy as np
import pandas as pd

from input_contract import groups, ratio
from scorecards.onset_labels import EVENT, TAPE, PRED, H, KS, load_inputs

QUESTION = __doc__
INPUTS = {"cases": (EVENT, ["event_t","event_asof_ts","known_ts","anchor_asof_ts"]),
          "tape": (TAPE, ["observed_ts","asof_ts"]),
          "pred": (PRED, ["decision_ts","asof_ts","feature_asof_ts","fit_end_ts"])}
FORMATS = {"EVENTS":"parquet", "MINUTES":"parquet", "PROBABILITY":"tsv", "PAIRED_PROBABILITY":"tsv"}
BUDGET = .05
TAGS = ["month","coin","day","event_id","start","hit","stable_third"]
COUNT = ["offered","negative","any_alert","repeat_signals","false_event","never_warned",
         "no_advance","premature","at_or_after_start","valid","useful","unavoidable_short",
         "lead_credit","sensitivity_useful","positive_alert"]


def budget_cut(maxima, budget):
    """One uniform tie decision per event, shared across all its threshold touches."""
    if not len(maxima):
        return None
    ordered=np.sort(np.asarray(maxima))[::-1]
    n=len(ordered)
    cut=ordered[max(0,min(n-1,int(np.ceil(budget*n))-1))]
    above=np.sum(ordered>cut); ties=np.sum(ordered==cut)
    return float(cut),float(np.clip((budget*n-above)/ties,0,1)) if cut>0 else 0.


def first_notifications(grid,values,take,k):
    mask=take(values)
    seen=grid.loc[mask].groupby("event_id").minute.agg(["min","count"])
    e=grid[TAGS].drop_duplicates("event_id").set_index("event_id")
    first=seen["min"].reindex(e.index);issued=first.notna()
    count=seen["count"].reindex(e.index,fill_value=0)
    pos=e.start.notna()
    lead=e.start-first
    before=issued & lead.gt(0)
    useful=lead.between(3,k)
    detail=pd.DataFrame(index=e.index)
    detail["offered"]=pos; detail["negative"]=~pos
    detail["any_alert"]=issued;detail["repeat_signals"]=(count-1).clip(lower=0)
    detail["false_event"]=~pos & issued;detail["positive_alert"]=pos & issued
    detail["never_warned"]=pos & ~issued;detail["no_advance"]=pos & ~before
    detail["premature"]=lead.gt(k);detail["at_or_after_start"]=issued & lead.le(0)
    detail["valid"]=lead.between(1,k);detail["useful"]=useful;detail["unavoidable_short"]=e.start.lt(3)
    detail["lead_credit"]=lead.where(useful,0.)
    detail["sensitivity_useful"]=(e.stable_third-first).between(3,k)
    return first,detail.astype(float)


def decision_ledger(grid,values,cut,tie,k):
    # Mix whole-event histories; assigning a fresh tie lottery each minute inflates false alarms.
    strict,cs=first_notifications(grid,values,lambda x:x>cut,k)
    inclusive,ci=first_notifications(grid,values,lambda x:x>=cut,k)
    table=cs*(1-tie)+ci*tie
    table["strict_first"]=strict;table["inclusive_first"]=inclusive
    table["tie_weight"]=tie;table["cut"]=cut
    return table


def attach_probabilities(d):
    # Score the actual 1/3 rule as an action. Estimate its probabilistic benchmark
    # separately from matured history at the same age and observable price state.
    d=d.copy()
    d["third"]=d.progress.ge(1/3-1e-12)
    for k in (1,*KS):
        d[f"anchor{k}"]=1-(1-d.anchor_p)**(np.minimum(k,H-d.minute)/H)
        d[f"price{k}"]=np.nan
    for mo in sorted(d.month.unique()):
        boundary=int(pd.Timestamp(mo+"-01",tz="UTC").timestamp())
        history=d[(d.known_ts<boundary)&d.at_risk]
        if history.empty:
            continue
        ys=[f"y{k}" for k in (1,*KS)]
        predcols=[f"price{k}" for k in (1,*KS)]
        def estimate(group):
            return (group[ys].sum()+.5)/(len(group)+1)
        for (t,flag),idx in d[d.month.eq(mo)].groupby(["minute","third"]).groups.items():
            age=history[history.minute.eq(t)]
            matched=age[age.third.eq(flag)]
            if len(age):
                d.loc[idx,predcols]=estimate(matched if len(matched) else age).to_numpy()
    return d


def losses(d):
    out=[]
    for k in KS:
        for name,stem in [("follower","p"),("minute_zero","anchor"),("price_state","price")]:
            risk=d[d.at_risk]
            for tag,g in groups(risk):
                prob=g[f"{stem}{k}"];ok=prob.notna()
                x=prob[ok]; y=g.loc[ok,f"y{k}"].astype(float)
                q=x.clip(1e-6,1-1e-6)
                h=g.loc[ok,f"{stem}1"].clip(1e-6,1-1e-6)
                y1=g.loc[ok,"y1"].astype(float)
                ll1=-y1*np.log(h)-(1-y1)*np.log1p(-h)
                # Event likelihood is available only if every at-risk step of that event has a forecast.
                complete=g.assign(ok=ok).groupby("event_id").ok.all()
                valid_ids=complete.index[complete]
                full=g.loc[ok,"event_id"].isin(valid_ids)
                out.append(dict(**tag,k=k,policy=name,open_minutes=len(g),scored_minutes=int(ok.sum()),
                    complete_events=len(valid_ids),onsets_next_min=int(y1.sum()),expected_next_min=g.loc[ok,f"{stem}1"].sum() if len(h) else np.nan,
                    future_k_positives=int(y.sum()),expected_k=x.sum() if len(x) else np.nan,
                    brier_k=((x-y)**2).mean(),logloss_k=(-y*np.log(q)-(1-y)*np.log1p(-q)).mean(),
                    hazard_logloss=ll1.mean(),survival_nll_per_event=ratio(ll1[full].sum(),len(valid_ids))))
    return pd.DataFrame(out)


def evaluate(cases,pred,tape,seal):
    ev,d=load_inputs(cases,pred,tape,seal)
    d=attach_probabilities(d)
    ledgers=[]
    for k in KS:
        streams={"follower":d[f"p{k}"],"price_amplitude":d.progress,"minute_zero":d.anchor_p}
        event_max={key:values.groupby(d.event_id).max() for key,values in streams.items()}
        for mo,grid in d.groupby("month",sort=True):
            boundary=int(pd.Timestamp(mo+"-01",tz="UTC").timestamp())
            now=ev[ev.month.eq(mo)]
            neg=now.loc[now.hit.isna(),"event_id"]
            earlier=ev[(ev.known_ts<boundary)&ev.hit.isna()]
            historical=earlier.event_id
            literal_rate=event_max["price_amplitude"].reindex(neg).ge(1/3-1e-12).mean() if len(neg) else np.nan
            paired_eligible = bool(len(neg)) and all(
                m.reindex(neg).gt(0).mean() >= BUDGET for m in event_max.values())
            def add(policy,mode,values,threshold,ncal,requested):
                meta=now[TAGS].set_index("event_id")
                if threshold is None:
                    for col in COUNT+["strict_first","inclusive_first","tie_weight","cut"]:
                        meta[col]=np.nan
                else:
                    meta=meta.join(decision_ledger(grid,values,*threshold,k),validate="one_to_one")
                ledgers.append(meta.reset_index().assign(policy=policy,mode=mode,k=k,calibration_negatives=ncal,target_false_rate=requested))
            for name,values in streams.items():
                v=values.loc[grid.index]
                maxima = event_max[name].reindex(neg)
                cap_cut = budget_cut(maxima, BUDGET)
                add(name,"cap_5pct",v,cap_cut,len(neg),BUDGET)
                exact_cut = cap_cut if len(neg) and maxima.gt(0).mean() >= BUDGET else None
                add(name,"matched_5pct",v,exact_cut,len(neg),BUDGET)
                add(name,"paired_5pct",v,exact_cut if paired_eligible else None,len(neg),BUDGET)
                add(name,"prior_5pct",v,budget_cut(event_max[name].reindex(historical),BUDGET),len(historical),BUDGET)
                if name!="price_amplitude":
                    negative_scores=event_max[name].reindex(neg)
                    attainable=negative_scores.gt(0).mean()
                    literal_cut=budget_cut(negative_scores,literal_rate) if literal_rate<=attainable else None
                    add(name,"matched_literal",v,literal_cut,len(neg),literal_rate)
                else:
                    add("price_one_third","literal",v,(1/3-1e-12,1.),0,literal_rate)
    logs=pd.concat(ledgers,ignore_index=True)
    rows=[]
    for (k,name,mode),part in logs.groupby(["k","policy","mode"],sort=False):
        for tag,g in groups(part):
            ok=g.offered.notna()
            counts=g.loc[ok,COUNT].sum(min_count=1).to_dict()
            n=counts["offered"]; neg=counts["negative"]
            rows.append(dict(**tag,k=k,policy=name,mode=mode,events=len(g),supported_events=int(ok.sum()),
                total_starts=int(g.start.notna().sum()),
                requested_false_events=(g.loc[ok,"target_false_rate"]*g.loc[ok,"negative"]).sum(min_count=1),**counts,
                false_event_rate=ratio(counts["false_event"],neg),
                never_warned_rate=ratio(counts["never_warned"],n),
                useful_rate=ratio(counts["useful"],n),lead_per_start=ratio(counts["lead_credit"],n),
                useful_if_possible=ratio(counts["useful"],n-counts["unavoidable_short"])))
    scores=pd.DataFrame(rows)
    # A baseline is unavailable before its first historical calibration cohort.
    # Compare probabilities on identical event histories, with every at-risk minute present.
    risk=d.loc[d.at_risk]
    complete=risk["price1"].notna().groupby(risk.event_id).all()
    paired=d[d.event_id.isin(complete.index[complete])]
    all_probs=losses(d)
    paired_probs=losses(paired) if len(paired) else all_probs.iloc[:0].copy()
    return scores,{"EVENTS":logs,"PROBABILITY":all_probs,"PAIRED_PROBABILITY":paired_probs,"MINUTES":d}, dict(question=QUESTION,
         units=len(ev),decision_minutes=len(d),k_primary=5,budget=BUDGET,
         selection="Measurement only. The repeated-warning keep variant needs independent selection evidence."), [
         "k","policy","mode","supported_events","offered","never_warned","useful","false_event_rate","lead_per_start"]
