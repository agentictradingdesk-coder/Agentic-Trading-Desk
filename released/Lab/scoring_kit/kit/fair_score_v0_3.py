"""Direction-free anchor scoring, portable edition. See OFFER_SCORING_STANDARD.md."""
import numpy as np
import pandas as pd
from scipy.special import logit
from input_contract import integers, require
from numerics import prior_platt, skips_by_month

QS = np.arange(30, 51, 2) / 100
KEY = "case_id"
COLUMNS = [KEY, "coin", "month", "decision_ts", "anchor_t", "known_ts", "h",
           "cls", "first_hit", "visible", "predictable", "warn_at", "history_end",
           "deadline_left", "fresh_left", "path_complete"]
PRED = [KEY, "asof_ts", "p"]


def validate(c, p, seal):
    for d, cols in [(c, COLUMNS), (p, PRED)]:
        require(set(cols).issubset(d) and len(d) and d[KEY].notna().all()
                and d[KEY].is_unique, "columns, empty table or duplicate/null ID")
    require(set(c[KEY]) == set(p[KEY]), "prediction roster mismatch")
    d = c[COLUMNS].merge(p[PRED], on=KEY, validate="one_to_one")
    for col in ["decision_ts","anchor_t","known_ts","asof_ts","history_end","h"]:
        x = integers(d[col])
        require(((x > 0) & (x < seal)).all(), col)
    require(d.h.nunique() == 1 and d.h.iloc[0] in (5,15,30,45,60), "registered horizon")
    h = int(d.h.iloc[0])
    require((d.known_ts == d.anchor_t + 60*h).all() and (d.anchor_t <= d.decision_ts).all()
            and (d.decision_ts < d.anchor_t + 60).all()
            and (d.asof_ts <= d.decision_ts).all(), "decision/label/forecast clocks")
    dt = pd.to_datetime(d.decision_ts, unit="s", utc=True)
    require((d.month == dt.dt.strftime("%Y-%m")).all() and d.coin.notna().all(), "month/coin")
    month_start = pd.to_datetime(d.month + "-01",utc=True).astype("int64") // 10**9
    require((d.history_end < month_start).all(), "benchmark uses current month")
    require((np.isfinite(d.p) & d.p.between(0,1)).all(), "invalid probability")
    require(d.cls.isin([-1,0,1]).all(), "unadmitted outcome")
    fresh_end = d.anchor_t + 60*(h+h//2)
    if fresh_end.ge(seal).any():
        d["fresh_left"] = d.fresh_left.mask(fresh_end.ge(seal))
    for col in ["path_complete","predictable","deadline_left","fresh_left"]:
        valid = d[col].dropna()
        require(valid.isin([0,1]).all(), col)
    require(d.path_complete.notna().all(), "missing completeness flag")
    for col in ["first_hit","visible","warn_at"]:
        x = d[col].dropna()
        if x.empty:
            continue
        require(pd.api.types.is_numeric_dtype(x), col)
        require((np.isfinite(x) & (x == np.floor(x)) & x.between(1,h)).all(),col)
    real = d.cls.eq(1)
    require((d.first_hit.notna() == real).all(), "label/first hit disagree")
    require((d.visible.isna() | (real & (d.visible <= d.first_hit))).all(), "visibility clock")
    require((d.warn_at.isna() | ((d.warn_at < h) & (~real | (d.warn_at < d.first_hit)))).all(),
            "warning arrives at/after hit")
    d["day"] = dt.dt.strftime("%Y%m%d")
    return d


def prepare(c, p, seal):
    d = validate(c,p,seal)
    h = int(d.h.iloc[0])
    k = h//2
    s = skips_by_month(d.p.to_numpy(), d.month.to_numpy(), QS)
    d["skip"] = s[:,5]
    d["band_skip"] = s.mean(axis=1)
    d["forward_skip"] = np.nan
    d["forward_band"] = np.nan
    d["calibrated_p"] = np.nan
    logits = logit(d.p.clip(1e-6,1-1e-6).to_numpy())
    for m in sorted(d.month.unique()):
        before = d.loc[d.month.lt(m)]
        if before.empty:
            continue
        prev = before.loc[before.month.eq(before.month.max()),"p"].to_numpy()
        test = d.month.eq(m)
        chances = d.loc[test,"p"].to_numpy()
        forward = np.empty((len(chances),len(QS)))
        for j, fraction in enumerate(QS):
            cut = np.quantile(prev, fraction, method="inverted_cdf")
            tie = np.clip((fraction*len(prev)-(prev<cut).sum())/(prev==cut).sum(),0,1)
            forward[:,j] = np.where(chances<cut,1,np.where(chances==cut,tie,0))
        d.loc[test,"forward_skip"] = forward[:,5]
        d.loc[test,"forward_band"] = forward.mean(axis=1)
        boundary = int(pd.Timestamp(m+"-01",tz="UTC").timestamp())
        train = d.month.lt(m) & d.known_ts.lt(boundary)
        truth = d.loc[train,"cls"].eq(1).to_numpy(float)
        if len(np.unique(truth)) == 2:
            # A constant input only identifies an intercept.
            if np.ptp(logits[train]) == 0:
                pred = np.full(test.sum(), truth.mean())
            else:
                intercept, slope = prior_platt(logits[train], truth)
                pred = 1 / (1 + np.exp(-(intercept + slope * logits[test])))
            d.loc[test,"calibrated_p"] = np.clip(pred,1e-6,1-1e-6)
    d["real"] = d.cls.eq(1)
    d["deferred"] = d.real & d.visible.gt(k) & d.predictable.eq(0) & d.path_complete.eq(1)
    d["open"] = d.first_hit.isna() | d.first_hit.gt(k)
    d["recheck"] = d.open & d.warn_at.le(k)
    return d


def rate(num,den):
    return float(num/den) if den else np.nan


def metrics(d, skip="skip"):
    x = d[skip]
    r = d.real
    a = r & ~d.deferred
    de = d.deferred
    non = ~r
    m = x[r].sum()
    accountable = rate(x[a].sum(),a.sum())
    # Standardize controls to the deferred coin-month mix. No control => no allowance.
    allowance = 0.
    unsupported = 0
    for _, g in d.groupby(["month","coin"],sort=False):
        n = g.deferred.sum()
        if n:
            controls = g.loc[~g.real,skip]
            if controls.empty:
                unsupported += n
            else:
                allowance += n*controls.mean()
    extra = max(0.,rate(x[de].sum()-allowance,de.sum())) if de.any() else 0.
    fair = max(accountable,extra) if a.any() else np.nan
    alert = d.recheck
    later = r & d.open
    live = x*d.open
    calls = x*alert
    rem = d.deadline_left
    fresh = d.fresh_left
    timely = d.warn_at.notna() & r
    valid = d.calibrated_p.notna()
    cal = d.loc[valid,"calibrated_p"]
    truth = r[valid].astype(float)
    cal_skip = x[valid]
    band = d.band_skip if skip=="skip" else d.forward_band
    def timed(lo,hi):
        mask = r & d.first_hit.between(lo,hi)
        return int(mask.sum()),x[mask].sum()
    bins = {}
    for lo,hi in [(1,5),(6,15),(16,30),(31,45),(46,60)]:
        bins[f"hits_{lo}_{hi}"],bins[f"missed_{lo}_{hi}"] = timed(lo,hi)
    return dict(**bins,calibrated_windows=int(valid.sum()),
                calibrated_brier=((cal-truth)**2).mean(),
                calibrated_logloss=(-truth*np.log(cal)-(1-truth)*np.log1p(-cal)).mean(),
                cal_skipped=cal_skip.sum(),cal_skip_expected=(cal_skip*cal).sum() if valid.any() else np.nan,
                cal_skip_actual=(cal_skip*truth).sum() if valid.any() else np.nan,
                unknown_attribution=int((r & (d.visible.isna()|d.predictable.isna()|d.path_complete.eq(0))).sum()),
                stable_after_half=int((r & d.visible.gt(int(d.h.iloc[0])//2)).sum()),
                prior_signal_real=int((r & d.predictable.eq(1)).sum()),
                nonreal_reference_available=int((non & d.predictable.notna()).sum()),
                nonreal_reference_alert=int((non & d.predictable.eq(1)).sum()),
                n=len(d),real=int(r.sum()),grey=int(d.cls.eq(-1).sum()),nothing=int(d.cls.eq(0).sum()),
                skipped=x.sum(),attended=len(d)-x.sum(),skip_share=x.mean(),missed=m,
                money=rate(m,r.sum()),accountable=int(a.sum()),accountable_misses=x[a].sum(),
                accountable_loss=accountable,deferred=int(de.sum()),deferred_misses=x[de].sum(),
                matched_allowance=allowance,no_control=int(unsupported),suppression_excess=extra,fair=fair,
                hit_only_loss=rate(x[r & d.first_hit.le(int(d.h.iloc[0])//2)].sum(),
                                   (r & d.first_hit.le(int(d.h.iloc[0])//2)).sum()),
                band=rate(band[r].sum(),r.sum()),brier=((d.p-r.astype(float))**2).mean(),
                prior_forecast_mean=d.p.mean(),observed_rate=r.mean(),false_attention=(1-x[non]).sum(),
                warning_nonreal=int((d.warn_at.notna() & non).sum()),nonreal=int(non.sum()),
                warning_false_rate=rate((d.warn_at.notna() & non).sum(),non.sum()),
                warning_before_hit=int(timely.sum()),lead_median=(d.first_hit-d.warn_at)[timely].median() if timely.any() else np.nan,
                open_skipped=live.sum(),later_original_misses=x[later].sum(),extra_attention=calls.sum(),
                recheck_false_original=calls[non].sum(),recheck_original_hit=calls[later].sum(),
                original_still_large=x[later & rem.eq(1)].sum(),
                strict_recovered=calls[later & rem.eq(1)].sum(),
                deferred_missed_still_large=x[de & rem.eq(1)].sum(),deferred_recovered=calls[de & rem.eq(1)].sum(),
                fresh_positive=calls[fresh.eq(1)].sum(),fresh_only_or_extension=calls[fresh.eq(1) & ~rem.eq(1)].sum(),
                recheck_fresh_missing=calls[fresh.isna()].sum(),deadline_missing=live[rem.isna()].sum(),
                net_original_misses=m-calls[later & rem.eq(1)].sum())


def score(c,p,seal):
    d = prepare(c,p,seal)
    records=[]
    for cols in [[],["month"],["coin"],["month","coin"]]:
        groups=d.groupby(cols,sort=True) if cols else [((),d)]
        for key,g in groups:
            key=key if isinstance(key,tuple) else (key,)
            tag={**{"month":"ALL","coin":"ALL"},**dict(zip(cols,key))}
            records.append(dict(**tag,cut="monthly_capacity",**metrics(g)))
            f=g[g.forward_skip.notna()]
            if len(f):
                records.append(dict(**tag,cut="prior_month",**metrics(f,"forward_skip")))
    return d,pd.DataFrame(records)
