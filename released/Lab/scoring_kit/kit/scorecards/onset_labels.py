"""Given an alarm or fall at minute 0 and no real move yet, will the real move START within the next k minutes?"""
import numpy as np
import pandas as pd

from input_contract import chance, integers, numbers, parquet, require, unique

H = 60
MULT = 1.4142136
KS = (3, 5, 10)
PROBS = ["p1","p3","p5","p10"]
EVENT = ["event_id","coin","event_t","event_asof_ts","known_ts","need_bp","anchor_p","anchor_asof_ts"]
TAPE = ["event_id","minute","observed_ts","asof_ts","mid"]
PRED = ["event_id","minute","decision_ts","asof_ts","feature_asof_ts","fit_end_ts",*PROBS]


def load_inputs(events_file, predictions_file, tape_file, seal):
    require(tape_file is not None, "onset requires the evaluator's full minute tape")
    ev = parquet(events_file, EVENT, ["event_t","event_asof_ts","known_ts","anchor_asof_ts"], seal)
    px = parquet(tape_file,TAPE,["observed_ts","asof_ts"], seal)
    pr = parquet(predictions_file,PRED,["decision_ts","asof_ts","feature_asof_ts","fit_end_ts"], seal)
    unique(ev,["event_id"])
    for frame in (px,pr):
        unique(frame,["event_id","minute"])
        integers(frame.minute)
        require(set(frame.event_id)==set(ev.event_id), "event roster mismatch")
    require(ev.coin.map(lambda x:isinstance(x,str) and bool(x.strip()) and x!="ALL").all(),"invalid coin")
    require(ev.event_id.map(lambda x:isinstance(x,str) and bool(x.strip())).all(),"invalid event ID")
    require(((ev.event_t%60==0)&(ev.known_ts>=ev.event_t+60*H)&(ev.event_asof_ts<=ev.event_t)
             &(ev.anchor_asof_ts<=ev.event_t)).all(),"event, bar, anchor or label clock")
    chance(ev.anchor_p)
    require((numbers(ev.need_bp)>0).all(),"invalid need_bp")
    require((numbers(px.mid)>0).all(),"missing/invalid price")
    for c in PROBS:
        chance(pr[c])
    ev=ev.sort_values("event_id").reset_index(drop=True)
    px=px.sort_values(["event_id","minute"]).reset_index(drop=True)
    require(len(px)==len(ev)*(H+1) and np.array_equal(px.minute,np.tile(np.arange(H+1),len(ev))),
            "each event needs all 61 evaluator prices")
    origin=np.repeat(ev.event_t.to_numpy(),H+1)
    require(((px.observed_ts==origin+60*px.minute)&(px.asof_ts==px.observed_ts)).all(),
            "tape not observable at the decision close")
    ev["month"]=pd.to_datetime(ev.event_t,unit="s",utc=True).dt.strftime("%Y-%m")
    ev["day"]=pd.to_datetime(ev.event_t,unit="s",utc=True).dt.strftime("%Y-%m-%d")
    clocks_to_labels(ev,px.mid.to_numpy().reshape(-1,H+1))
    # Require emissions to the observable close, even after a retrospective onset.
    px["progress"]=np.abs(px.mid/np.repeat(px.mid.to_numpy()[::H+1],H+1)-1)*1e4 / np.repeat(ev.need_bp.to_numpy(),H+1) / (1.5*MULT)
    grid=px[["event_id","minute","observed_ts","progress"]].merge(ev,on="event_id",validate="many_to_one")
    grid=grid[grid.minute < grid.hit.fillna(H)].copy()
    require(len(pr)==len(grid),"missing or extra forecast minutes")
    d=grid.merge(pr,on=["event_id","minute"],how="left",validate="one_to_one",indicator=True)
    require(d["_merge"].eq("both").all(),"prediction grid differs from observable grid")
    mstart=pd.to_datetime(d.month+"-01",utc=True).map(lambda t:int(t.timestamp()))
    require(((d.decision_ts==d.observed_ts)&(d.feature_asof_ts<=d.asof_ts)&
             (d.asof_ts<=d.decision_ts)&(d.fit_end_ts<mstart)&(d.fit_end_ts<=d.asof_ts)).all(),
            "future feature, forecast or model fit")
    probs=d[PROBS].to_numpy()
    require((np.diff(probs,axis=1)>=0).all(),"incoherent horizon chances")
    horizons=np.minimum(H-d.minute.to_numpy()[:,None],[1,3,5,10])
    require((np.abs(np.diff(probs,axis=1)[np.diff(horizons,axis=1)==0])<=1e-12).all(),
            "different chances for identical terminal deadlines")
    d["at_risk"]=d.start.isna()|(d.minute<d.start)
    for k in (1,*KS):
        d[f"y{k}"]=(d.start>d.minute)&(d.start<=d.minute+k)
    return ev,d.drop(columns="_merge")


def clocks_to_labels(events, prices):
    """Evaluator only. start/visible/hit are one-based minute offsets. NaN = no qualified offer."""
    starts=[];hits=[];visible=[]
    for path,need in zip(prices,events.need_bp):
        bars=(path/path[0]-1)*1e4/need
        hit=np.flatnonzero(np.abs(bars)>=1.5*MULT)
        if not len(hit):
            starts.append(np.nan);hits.append(np.nan);visible.append(np.nan)
            continue
        j=int(hit[0])
        toward=np.sign(bars[j])*bars[:j+1]/(1.5*MULT)
        start=int(np.flatnonzero(toward[:j]<=1/6+1e-12)[-1]+1)
        # D050 sensitivity uses its inclusive floor through confirmation.
        suffix=np.minimum.accumulate(toward[::-1])[::-1]
        vis=int(np.flatnonzero((toward>=1/3-1e-12)&(suffix>=1/6-1e-12))[0])
        starts.append(start);hits.append(j);visible.append(vis)
    events["start"]=starts;events["hit"]=hits;events["stable_third"]=visible
