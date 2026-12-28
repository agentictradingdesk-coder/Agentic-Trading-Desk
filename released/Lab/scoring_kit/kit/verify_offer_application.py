"""Replay the nine pinned publications after verifying this edition's plant evidence."""
import json
from pathlib import Path
import os
import subprocess
import sys
import time
import pandas as pd

from release_support import HOME, Refusal, canonical, digest, dump, gate, new_output, read_run


def verify_plants(path, config):
    proof=json.loads(path.read_text())
    roster=json.loads((HOME/"plant_roster.json").read_text())
    run_names={"anchor_random","anchor_repeat","anchor_early","anchor_attack","perfect","silent",
               "constant","late_only","balanced_independent","inverse","perfect_repeat",
               "cal_perfect","cal_inverse","cal_shared","seal_edge"}
    valid=(proof.get("checks")==proof.get("passed")==len(roster)
           and set(proof.get("results",{}))==set(roster)
           and proof.get("release_sha256")==digest(HOME/"RELEASE.json")
           and proof.get("settings_sha256")==config["sha256"]
           and set(proof.get("runs",{}))==run_names
           and proof.get("receipt_sha256")==canonical({k:v for k,v in proof.items() if k!="receipt_sha256"}))
    if not valid:
        raise Refusal("PLANT_RECEIPT","complete named checks for this edition and settings required")
    for run, pin in proof["runs"].items():
        root=path.parent/run
        read_run(root)
        if pin!=digest(root/"COMPLETE.json"):
            raise Refusal("PLANT_RECEIPT","plant run receipt changed")


def replay(out,plants,config):
    verify_plants(plants,config)
    source=config["replay"]
    if source is None:
        raise Refusal("REPLAY_SOURCE","set REPLAY_ROOT to the published nine-table bundle")
    roster=json.loads((HOME/"replay_roster.json").read_text())
    new_output(out)
    records=[]
    for name, reference_sha in roster.items():
        gate(config)
        h, arm=name.split("_",1)
        old=source/"FINAL"/name/"SCORES.tsv"
        if digest(old)!=reference_sha:
            raise Refusal("REFERENCE_HASH",name)
        target=out/name
        cmd=[sys.executable,"-I","-B",str(HOME/"scoring_kit_v0_3.py"),"--settings",str(config["path"]),
             "run","--card","anchor","--cases",str(source/h/"CASES.parquet"),
             "--pred",str(source/h/("PRED_"+arm+".parquet")),"--out",str(target)]
        start=time.monotonic()
        with (out/(name+".log")).open("xb") as log:
            child=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT)
            _,status,usage=os.wait4(child.pid,0)
            child.returncode=os.waitstatus_to_exitcode(status)
        elapsed=time.monotonic()-start
        if child.returncode:
            detail = (out/(name+".log")).read_text()[-500:]
            if child.returncode == 2:
                raise Refusal("REPLAY_RUN", detail)
            raise RuntimeError(f"replay {name} failed ({child.returncode}): {detail}")
        actual=target/"SCORES.tsv"
        a=pd.read_csv(old,sep="\t"); b=pd.read_csv(actual,sep="\t")
        pd.testing.assert_frame_equal(a.isna(),b.isna())
        pd.testing.assert_frame_equal(a,b,check_dtype=False,atol=1e-12,rtol=1e-12)
        receipt=read_run(target)
        records.append(dict(name=name,units=receipt["units"],rows=len(b),columns=len(b.columns),
                            reference_sha256=reference_sha,actual_sha256=digest(actual),
                            byte_equal=digest(actual)==reference_sha,complete_sha256=digest(target/"COMPLETE.json"),
                            elapsed_s=elapsed,peak_rss_bytes=usage.ru_maxrss*(1 if sys.platform=="darwin" else 1024),
                            writes_bytes=sum(f.stat().st_size for f in target.iterdir())))
    dump(out/"REPLAY_RECEIPT.json",dict(edition=digest(HOME/"RELEASE.json"),plants=digest(plants),
                                       passed=len(records),score_rows=sum(r["rows"] for r in records),records=records))
    print(len(records),"published tables matched")
