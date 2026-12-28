"""Should I skip this minute?"""
import fair_score_v0_3 as scorer
from input_contract import chance, parquet

QUESTION = __doc__
INPUTS = {"cases": (scorer.COLUMNS, ["known_ts","decision_ts","anchor_t","history_end"]),
          "pred": (scorer.PRED, ["asof_ts"])}
FORMATS = {"DECISIONS": "parquet"}

def evaluate(cases, pred, tape, seal):
    c = parquet(cases, *INPUTS["cases"], seal)
    p = parquet(pred, *INPUTS["pred"], seal)
    chance(p.p)
    d, scores = scorer.score(c, p, seal)
    return scores, {"DECISIONS":d}, {"question":QUESTION,"horizon":int(d.h.iloc[0]),
        "units":len(d),"selection":"Use the existing V6 section 3g judge and its registered evidence."}, ["cut","n","real","missed","money","fair","calibrated_brier"]
