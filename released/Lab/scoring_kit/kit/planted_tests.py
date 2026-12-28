"""Known-answer tests. Run with python -B planted_tests.py NEW_DIRECTORY."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

from release_support import HOME, Refusal, canonical, digest, dump, new_output, read_run
import shutil
from scorecards.onset import budget_cut,decision_ledger
from scorecards.onset_labels import H,MULT,PROBS,clocks_to_labels,load_inputs
from scoring_kit_v0_3 import run as score

HERE=Path(__file__).resolve().parent

SEAL_MONTH=int(pd.Timestamp("2025-09-01",tz="UTC").timestamp())


def same(actual,expected):
    if not np.allclose(actual,expected,rtol=0,atol=1e-9,equal_nan=True):
        raise AssertionError((actual,expected))


def write(df,path):
    if path.exists(): raise FileExistsError(path)
    df.to_parquet(path,index=False)
    return path


def fixtures():
    events=[];tape=[];forecasts=[]
    # Exact 3% full bar; signed unit paths supplied below as an independent answer key.
    need=300/(1.5*MULT)
    for m in (11,12):
        start=int(pd.Timestamp(f"2025-{m}-01",tz="UTC").timestamp())
        for i in range(40):
            a=start+7200*i; eid=f"M{m}-{i:02}"
            coin=("A","B")[i%2]
            onset=None if i>=20 else [1,3,5,12,20,25,42,59,10,15][i%10]
            hit=min(60,onset+2) if onset is not None else None
            events.append((eid,coin,a,a,a+3600,need,.4,a))
            x=np.zeros(61)
            if onset is not None:
                if onset>=8:
                    x[2:4]=.48  # abortive excursion, followed by a return to zero
                x[onset:hit]=np.linspace(.22,.8,num=hit-onset)
                x[hit:]=1.08 if i%3 else 1.21
                x*=(-1)**i
            elif i%5==0:
                x[8:12]=.52
            else:
                x[5:7]=.03
            for t,level in enumerate(x):
                tape.append((eid,t,a+60*t,a+60*t,100*(1+.03*level)))
            for t in range(hit or H):
                truth=[float(onset is not None and 0<onset-t<=k) for k in (1,3,5,10)]
                forecasts.append((eid,t,a+60*t,a+60*t,a+60*t,SEAL_MONTH,*truth))
    from scorecards.onset_labels import EVENT,TAPE,PRED
    return pd.DataFrame(events,columns=EVENT),pd.DataFrame(tape,columns=TAPE),pd.DataFrame(forecasts,columns=PRED)


def top(path):
    x=pd.read_csv(path,sep="\t")
    return x[(x.month=="ALL")&(x.coin=="ALL")]


def anchor_closure_checks(out, config, checks):
    # Two balanced months, identical probability/label pairs in each. An
    # independent first-order optimality check verifies the declared L2 fit.
    rows = []
    for month in ("2025-11", "2025-12"):
        start = int(pd.Timestamp(month + "-01", tz="UTC").timestamp())
        for i in range(24):
            t = start + 60 * (i + 1)
            real = i % 2
            rows.append(dict(case_id=f"{month}-{i}", month=month, coin="A", h=30,
                             anchor_t=t, decision_ts=t, known_ts=t+1800, history_end=start-60,
                             cls=real, first_hit=4.0 if real else np.nan, visible=np.nan,
                             predictable=0, path_complete=1, deadline_left=0,
                             fresh_left=0, warn_at=np.nan))
    cases = pd.DataFrame(rows)
    case_file = write(cases, out/"calibration_cases.parquet")
    truth = cases.cls.to_numpy(float)
    near = np.where(truth, .9, .1)
    near[::3] = .5
    for name, p in (("perfect", truth), ("inverse", 1-truth), ("shared", near)):
        forecast = cases[["case_id","decision_ts"]].rename(columns={"decision_ts":"asof_ts"}).assign(p=p)
        pred_file = write(forecast, out/f"cal_{name}.parquet")
        target = out/f"cal_{name}"
        score("anchor", case_file, pred_file, target, config=config)
        ledger = pd.read_parquet(target/"DECISIONS.parquet")
        assert ledger.calibrated_p.iloc[:24].isna().all()
        fitted = ledger.calibrated_p.iloc[24:].to_numpy()
        assert np.isfinite(fitted).all()
        clipped = np.clip(p[:24], 1e-6, 1-1e-6)
        z = np.log(clipped / (1-clipped))
        logits = np.log(fitted / (1-fitted))
        slope = (logits[z.argmax()] - logits[z.argmin()]) / np.ptp(z)
        error = fitted - truth[:24]
        same([error.mean(), np.mean(z*error) + 1e-4*slope], [0,0])
        card = top(target/"SCORES.tsv").set_index("cut")
        if name != "shared":
            expected = 0. if name == "perfect" else 1.
            same(card.brier, expected)
            same(card.money, expected * .8)
            same(card.fair, expected * .8)
        same(card.calibrated_windows, 24)
        checks["prior Platt " + name] = {"warmup_empty":24, "calibrated":24,
                                         "slope":float(slope), "raw_brier":float(card.brier.iloc[0])}

    # One minute before, exactly at, and one minute after the fresh endpoint.
    anchors = config["seal"] - 45*60 + np.array([-60, 0, 60])
    edge = cases.iloc[:3].copy()
    date = pd.to_datetime(anchors, unit="s", utc=True)
    edge = edge.assign(anchor_t=anchors, decision_ts=anchors, known_ts=anchors+1800,
                       month=date.strftime("%Y-%m"), history_end=[int(t.replace(day=1,hour=0,minute=0).timestamp())-60 for t in date],
                       cls=0, first_hit=np.nan, warn_at=3., deadline_left=0, fresh_left=1)
    pred = edge[["case_id","decision_ts"]].rename(columns={"decision_ts":"asof_ts"}).assign(p=.5)
    target = out/"seal_edge"
    score("anchor", write(edge,out/"edge_cases.parquet"), write(pred,out/"edge_pred.parquet"),
          target, config=config)
    ledger = pd.read_parquet(target/"DECISIONS.parquet")
    same(ledger.fresh_left, [1., np.nan, np.nan])
    same(ledger.deadline_left, [0,0,0])
    result = top(target/"SCORES.tsv").iloc[0]
    same([result.n, result.fresh_positive, result.recheck_fresh_missing], [3,.4,.8])
    checks["fresh endpoint before at and after seal"] = {"cases":3,"available":1,"empty":2}


def selftest(out, config):
    SEAL = config["seal"]
    def run(card,c,p,d,tape=None):
        return score(card,c,p,d,tape,config=config)
    def load(e,p,t):
        return load_inputs(e,p,t,SEAL)
    def cli(*args):
        return [sys.executable,"-I","-B",str(HERE/"scoring_kit_v0_3.py"),
                "--settings",str(config["path"]),*map(str,args)]
    def rejected(cmd, code):
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 2 or not result.stderr.strip().startswith("REFUSED "+code+" "):
            raise AssertionError((cmd, result.returncode, result.stderr[-400:]))

    new_output(out)
    checks={}
    def done(name,expected,actual):
        same(actual,expected)
        checks[name]={"expected":expected,"observed":float(actual)}
    def command(card,c,p,d,tape=None):
        cmd=cli("run","--card",card,"--cases",c,"--pred",p,"--out",d)
        if tape:cmd+=["--tape",str(tape)]
        result=subprocess.run(cmd,capture_output=True,text=True)
        if result.returncode: raise AssertionError(result.stderr[-500:])
    # Reuse original synthetic fixture and its frozen scoreboard.
    source=HERE/"fixtures";c=source/"cases.parquet";p=source/"p.parquet"
    command("anchor",c,p,out/"anchor_random")
    a=top(out/"anchor_random/SCORES.tsv").iloc[0]
    done("anchor balanced random fair",.4,a.fair);done("anchor random all loss",.4,a.money)
    ac=pd.read_parquet(c);ap=pd.read_parquet(p);early=ac.first_hit.le(4);late=ac.first_hit.gt(15)
    for name,ch,expected,money in [("early",np.where(early,.9,.1),0,2/9),("attack",np.where(early,1,np.where(late,0,.5)),.625,.5)]:
        file=write(ap.assign(p=ch),out/f"anchor_{name}.parquet")
        run("anchor",c,file,out/("anchor_"+name))
        z=top(out/f"anchor_{name}/SCORES.tsv").iloc[0]
        done("anchor "+name+" fair",expected,z.fair);done("anchor "+name+" all loss",money,z.money)
    events,tape,pr=fixtures()
    e=write(events,out/"events.parquet");t=write(tape,out/"tape.parquet");p=write(pr,out/"perfect.parquet")
    command("onset",e,p,out/"perfect",t)
    ev,grid=load(e,p,t)
    intended=np.tile([1,3,5,12,20,25,42,59,10,15],4)
    same(ev.start.dropna().values,intended)
    checks["all forty hand-defined starts"]={"count":40}
    row=top(out/"perfect/SCORES.tsv").query("k==5 and policy=='follower' and mode=='cap_5pct'").iloc[0]
    done("perfect available timely warnings",36,row.useful);done("perfect never warned",0,row.never_warned)
    done("perfect false events",0,row.false_event);done("perfect useful among possible",1,row.useful_if_possible)
    done("perfect all-start useful lead",(4*3+32*5)/40,row.lead_per_start)
    prob=top(out/"perfect/PROBABILITY.tsv").query("k==5 and policy=='follower'").iloc[0]
    done("perfect all probability windows",0,prob.brier_k)
    done("perfect hazard clipped log loss",-np.log(1-1e-6),prob.hazard_logloss)
    done("forward warmup excluded from actions",40,top(out/"perfect/SCORES.tsv").query("k==5 and policy=='follower' and mode=='prior_5pct'").iloc[0].supported_events)
    paired_prob=top(out/"perfect/PAIRED_PROBABILITY.tsv").query("k==5")
    same(paired_prob.scored_minutes,[1584]*3)
    same(paired_prob.complete_events,[40]*3)
    checks["paired probability metrics share exactly the supported histories"]={"months":1,"events":40,"risk_minutes":1584}
    literal_unavailable=top(out/"perfect/SCORES.tsv").query("k==5 and policy=='follower' and mode=='matched_literal'").iloc[0]
    done("unattainable literal budget cannot supply comparison",0,literal_unavailable.supported_events)
    assert pd.isna(literal_unavailable.lead_per_start)
    # Independent label edge: exact quiet floor belongs to the quiet period; mirror prices agree.
    hand=np.ones((3,61))*100
    hand[0,1:5]=[100.5,101.2,100.1,100.68];hand[0,5:]=103.3
    hand[1]=200-hand[0];hand[2,-1]=103.3
    roots=pd.DataFrame({"need_bp":np.full(3,300/(1.5*MULT))})
    clocks_to_labels(roots,hand);same(roots.start,[4,4,60]);same(roots.hit,[5,5,60])
    checks["quiet-boundary mirror and terminal jump"]={"start":[4,4,60],"hit":[5,5,60]}
    # Change only the future: past action score cannot use the eventual start as a feature.
    changed=hand.copy();changed[0,4:]=100
    r2=roots[["need_bp"]].copy();clocks_to_labels(r2,changed)
    assert np.isnan(r2.start[0]) and np.array_equal(hand[0,:4],changed[0,:4])
    checks["identical prefix opposite outcome"]={"last_common_minute":3}
    # Fixtures share the identical input admission and report writer.
    def variant(name,ch):
        f=pr.copy()
        for col in PROBS:f[col]=ch
        pp=write(f,out/f"{name}.parquet")
        run("onset",e,pp,out/name,t)
        return top(out/name/"SCORES.tsv").query("k==5 and policy=='follower' and mode=='cap_5pct'").iloc[0]
    quiet=variant("silent",0.)
    done("silent misses every start",40,quiet.never_warned);done("silent gains zero lead",0,quiet.lead_per_start)
    # The fixed anchor and price baselines both support at least 5% negative-event attention.
    flat=variant("constant",.3)
    done("sixty tied updates cannot inflate event false rate",.05,flat.false_event_rate)
    done("fractional flat policy expected warned positives",2,flat.positive_alert)
    late_points=pr.merge(ev[["event_id","start"]],on="event_id",validate="many_to_one")
    late=variant("late_only",(late_points.minute>=late_points.start).astype(float).values)
    done("late-only charged at onset",40,late.at_or_after_start);done("late-only timely",0,late.useful)
    # A balanced random assignment: one of 20 IDs per outcome per month receives a first alert at +0.
    # Independent membership shares within positives and negatives are exactly 5%.
    num=pr.event_id.str.split("-").str[-1].astype(int)
    random_ch=((num%20==2)&(pr.minute==0)).astype(float)
    rnd=variant("balanced_independent",random_ch)
    done("independent balanced negative spend",.05,rnd.false_event_rate)
    done("independent balanced positive coverage",2,rnd.positive_alert);done("independent useful warnings",2,rnd.useful)
    # Focused first-alert semantics on one event: a premature notification consumes the one slot.
    g=grid[grid.event_id=="M11-04"];v=np.where(g.minute.isin([1,16,17,20]),.9,0.)
    ledger=decision_ledger(g,v,.5,0,5).iloc[0]
    done("first premature cannot reclaim credit",1,ledger.premature)
    done("later repeated signals suppressed",3,ledger.repeat_signals);done("duplicate credit",0,ledger.useful)
    # Correct, confident forecast with flipped probabilities should lose under both proper lines.
    true=pr[PROBS].to_numpy()
    inverted=np.repeat((1-true[:,2])[:,None],4,axis=1)
    v=pr.copy();v[PROBS]=inverted
    vv=write(v,out/"inverse.parquet");run("onset",e,vv,out/"inverse",t)
    ip=top(out/"inverse/PROBABILITY.tsv").query("k==5 and policy=='follower'").iloc[0]
    done("deliberately inverse five-minute Brier",1,ip.brier_k)
    def bad(table,name):
        file=write(table,out/f"bad_{name}.parquet")
        return lambda: rejected(cli("run","--card","onset","--cases",e,"--pred",file,"--tape",t,"--out",out/("refused_"+name)), "INPUT")
    for name,col,val in [("nan","p5",np.nan),("infinite","p5",np.inf),("negative","p5",-1),
                         ("too_large","p5",1.1),("future_feature","feature_asof_ts",pr.decision_ts[0]+60),
                         ("future_forecast","asof_ts",pr.decision_ts[0]+60),("future_fit","fit_end_ts",pr.decision_ts[0]),
                         ("sealed","asof_ts",SEAL)]:
        f=pr.copy();f.loc[0,col]=val;bad(f,name)(); checks[name]={"refused":True}
    bad(pr.iloc[1:],"missing_row")(); checks["missing forecast"]={"refused":True}
    bad(pd.concat([pr,pr.iloc[:1]]),"duplicate")(); checks["duplicate forecast"]={"refused":True}
    f=pr.copy();f.loc[0,["p1","p3","p5","p10"]]=[.1,.6,.2,.8]
    bad(f,"incoherent")(); checks["nonmonotone chances"]={"refused":True}
    f=pr.copy();i=f[f.minute.eq(59)].index[0];f.loc[i,PROBS]=[.1,.2,.3,.4]
    bad(f,"terminal")(); checks["terminal chances disagree"]={"refused":True}
    maybe=pr.merge(ev[["event_id","start"]],on="event_id")
    f=maybe[maybe.start.isna()|(maybe.minute<maybe.start)][pr.columns]
    bad(f,"oracle_stop")(); checks["hindsight-based stopping"]={"refused":True}
    badt=write(tape.iloc[:-1],out/"missing_tape.parquet");rejected(cli("run","--card","onset","--cases",e,"--pred",p,"--tape",badt,"--out",out/"incomplete_run"),"INPUT"); checks["incomplete tape"]={"refused":True}
    late_tape=tape.copy();late_tape.loc[2,"asof_ts"]+=60
    badt=write(late_tape,out/"late_tape.parquet");rejected(cli("run","--card","onset","--cases",e,"--pred",p,"--tape",badt,"--out",out/"late_run"),"INPUT"); checks["price publication clock"]={"refused":True}
    bad_e=write(events.assign(known_ts=SEAL),out/"sealed_events.parquet")
    rejected(cli("run","--card","onset","--cases",bad_e,"--pred",p,"--tape",t,"--out",out/"sealed_run"),"INPUT"); checks["sealed outcome"]={"refused":True}
    rejected(cli("run","--card","onset","--cases",e,"--pred",p,"--tape",t,"--out",out/"perfect"),"OUTPUT_EXISTS"); checks["overwrite complete run"]={"refused":True}
    literal=top(out/"perfect/SCORES.tsv").query("k==5 and mode=='literal'").iloc[0]
    done("literal one-third negative rate",.2,literal.false_event_rate)
    # All methods on a nondegenerate matched operating point use the same number of false events.
    line=top(out/"constant/SCORES.tsv").query("k==5 and mode=='matched_5pct'")
    same(line.false_event_rate,[.05]*3)
    detached=top(out/"constant/SCORES.tsv").query("k==5 and mode=='matched_literal'")
    same(detached.false_event_rate,[.2]*2)
    checks["two equal-burden comparisons"]={"primary":.05,"literal":.2}
    matrices = {name:top(out/name/"SCORES.tsv").query("k==5 and mode=='matched_5pct'").set_index("policy")
                for name in ("silent","perfect","constant")}
    for name in ("silent","perfect"):
        table = matrices[name]
        same(table.loc["follower","supported_events"],0)
        for ref in ("price_amplitude","minute_zero"):
            same(table.loc[ref,["false_event_rate","supported_events"]].astype(float),[.05,80])
            same(table.loc[ref,["lead_credit","false_event","useful","never_warned"]].astype(float),matrices["constant"].loc[ref,["lead_credit","false_event","useful","never_warned"]].astype(float))
    for name, support in (("silent",0),("perfect",0),("constant",80)):
        paired=top(out/name/"SCORES.tsv").query("k==5 and mode=='paired_5pct'")
        same(paired.supported_events,[support]*3)
    checks["silent candidate preserves both reference budgets"]={"reference_rates":[.05,.05],"reference_events":80}
    done("perfect retains under-budget lead",4.3,row.lead_per_start)
    rejected(cli("run","--card","../onset","--cases",e,"--pred",p,"--out",out/"bad_card"),"CARD_NAME")
    checks["invalid card name"]={"refused":True}
    # Exercise the public CLI's mismatch handler with a misbehaving card, without editing the kit.
    script = """import runpy,sys
from pathlib import Path
root=Path(sys.argv[1]); sys.path.insert(0,str(root)); sys.argv=sys.argv[1:]
from scorecards import anchor
original=anchor.evaluate
def broken(*args):
    scores,tables,meta,cols=original(*args)
    meta['question']='A different decision?'
    return scores,tables,meta,cols
anchor.evaluate=broken
runpy.run_path(str(root/'scoring_kit_v0_3.py'),run_name='__main__')"""
    broken_cmd = [sys.executable,"-I","-B","-c",script,str(HERE),*cli("run","--card","anchor","--cases",c,"--pred",source/"p.parquet","--out",out/"wrong_question")[4:]]
    failure = subprocess.run(broken_cmd, capture_output=True, text=True)
    assert failure.returncode == 3 and "FAILED RuntimeError CARD_QUESTION" in failure.stderr
    checks["card question mismatch"]={"exit":3}
    broken_cmd[4] = script.replace("scores,tables,meta,cols=original(*args)",
                                    "raise ValueError('injected calibration failure')")
    failure = subprocess.run(broken_cmd, capture_output=True, text=True)
    assert failure.returncode == 3 and "FAILED ValueError injected calibration failure" in failure.stderr
    checks["internal numerical failure exits three"]={"exit":3}
    command("anchor",c,source/"p.parquet",out/"anchor_repeat")
    first = read_run(out/"anchor_random")
    assert digest(out/"anchor_random"/"COMPLETE.json") == digest(out/"anchor_repeat"/"COMPLETE.json")
    for file, file_sha in first["outputs"].items():
        assert digest(out/"anchor_repeat"/file)==file_sha
    checks["repeat output bytes"]={"files":len(first["outputs"])+1}
    # Retain a narrowed settings fixture, with the same gate/interpreter as the caller.
    import datetime as dt
    narrowed = out/"narrow.env"
    boundary = dt.datetime.fromtimestamp(int(ac.known_ts.min()),dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    narrowed.write_text("PYTHON="+sys.executable+"\nSEAL_UTC="+boundary+"\nREPLAY_ROOT=\nRECORDER_STATE="+str(config["gate"] or "")+"\n")
    cmd=cli("run","--card","anchor","--cases",c,"--pred",source/"p.parquet","--out",out/"narrow_run")
    cmd[cmd.index("--settings")+1]=str(narrowed)
    rejected(cmd,"INPUT")
    checks["sealed configurable clock"]={"refused":True}
    rejected(cli("read","--out",out/"absent_run"),"INCOMPLETE")
    checks["incomplete receipt refused"]={"refused":True}
    altered=out/"changed_output"; altered.mkdir()
    for f in (out/"anchor_random").iterdir():
        if f.name=="REPORT.md":
            (altered/f.name).write_bytes(f.read_bytes()+b"changed")
        else:
            shutil.copyfile(f,altered/f.name)
    rejected(cli("read","--out",altered),"OUTPUT_HASH")
    checks["output change refused"]={"refused":True}
    assert first["modules_sha256"]["numerics"]==digest(HERE/"numerics.py")
    assert first["settings_sha256"]==digest(config["path"])
    assert first["input_sha256"]["cases"]==digest(c)
    checks["identity binds dependency and settings"]={"verified":True}
    command("onset",e,p,out/"perfect_repeat",t)
    assert digest(out/"perfect"/"COMPLETE.json")==digest(out/"perfect_repeat"/"COMPLETE.json")
    checks["onset byte repeat"]={"files":len(read_run(out/"perfect")["outputs"])+1}
    short=out/"short_receipt.json"
    dump(short,{"checks":51,"passed":51,"results":{}})
    rejected(cli("replay","--out",out/"bad_replay","--plants",short),"PLANT_RECEIPT")
    checks["incomplete plant roster refuses replay"]={"refused":True}
    anchor_closure_checks(out, config, checks)
    names=json.loads((HERE/"plant_roster.json").read_text())
    assert set(checks)==set(names) and len(checks)==len(names),set(checks)^set(names)
    receipt=dict(release_sha256=digest(HERE/"RELEASE.json"),settings_sha256=config["sha256"],
                 checks=len(checks),passed=len(checks),results=checks,
                 runs={p.parent.name:digest(p) for p in sorted(out.glob("*/COMPLETE.json"))
                       if p.parent.name!="changed_output"})
    receipt["receipt_sha256"]=canonical(receipt)
    dump(out/"PLANTED_RECEIPT.json",receipt)
    print(len(checks),"planted checks passed")
