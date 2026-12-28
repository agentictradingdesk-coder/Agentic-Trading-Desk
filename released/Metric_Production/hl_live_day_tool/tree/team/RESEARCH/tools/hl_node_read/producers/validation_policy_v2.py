"""Owner policy: full arithmetic once per requested ISO week; basic checks daily.

No persisted trust cache. Each invocation validates its first requested date in
every week, so partial weeks and changed releases cannot inherit a stale pass.
Single-day callers default to full. 'Full' means the existing producer admission
suite, not an independent replay of every raw archive record or human approval.
"""
import datetime as dt
import json
import time
from pathlib import Path
import numpy as np

POLICY='HL_WEEKLY_VALIDATION_V1'

def plan(days, policy='weekly'):
    if policy not in ('weekly','full'):raise ValueError('validation must be weekly or full')
    if list(days)!=sorted(set(days)):raise ValueError('validation days must be unique and increasing')
    first={};result={}
    for day in days:
        date=dt.datetime.strptime(day,'%Y%m%d').date();year,week,_=date.isocalendar()
        key=f'{year}-W{week:02d}';first.setdefault(key,day)
        full_day=day if policy=='full' else first[key]
        result[day]=dict(level='full' if day==full_day else 'basic',full_day=full_day,week=key,policy=POLICY)
    return result

def basic(day, outputs, coins, needed):
    """Cheap structural checks; never an independent arithmetic PASS."""
    from write_hl_v2 import COUNTS
    bindings=json.loads((Path(__file__).parent/'CARD_BINDINGS_V2.json').read_text())
    expected={f:{c.split('.')[2] for c in bindings if c.split('.')[1]==f} for f in needed}
    d0=int(dt.datetime.strptime(day,'%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp())*1_000_000
    if set(outputs)!=set(needed):raise ValueError('basic: missing or unexpected family')
    cells=0
    for family,part in outputs.items():
        if set(part)!=set(coins):raise ValueError('basic: missing or unexpected coin')
        step=60 if family in ('HLPOSM','HLPOSX') else 5
        grid=d0+np.arange(86400//step,dtype=np.int64)*step*1_000_000
        for coin,o in part.items():
            if not np.array_equal(o['u_us'],grid):raise ValueError('basic: invalid output clock/grid')
            if set(o['empty_reason'])!=expected[family]:raise ValueError('basic: missing or unexpected reading')
            for name,reason in o['empty_reason'].items():
                reason=np.asarray(reason);value=np.asarray(o[name])
                if reason.shape!=grid.shape or value.shape!=grid.shape:raise ValueError('basic: invalid output shape')
                if any(not isinstance(r,str) or r and (r!=r.upper() or not r.replace('_','').isalnum()) for r in set(reason)):
                    raise ValueError('basic: invalid empty reason')
                good=reason=='';v=value[good]
                if not np.isfinite(v).all():raise ValueError('basic: nonfinite valued output')
                if name in COUNTS.get(family,set()) and np.any((v<0)|(v!=np.floor(v))):raise ValueError('basic: invalid count')
                cells+=len(value)
    return dict(ok=True,status='BASIC_STRUCTURE_CHECKED',cells=cells,arithmetic='NOT_CHECKED_BY_BASIC')

def admit(level, jobs, guard):
    from producer_runtime.checks import run_checks
    if level=='full':return run_checks(jobs,guard)
    if level!='basic':raise ValueError('invalid validation level')
    guard()
    return ({name:dict(ok=None,status='NOT_RUN_WEEKLY_POLICY') for name,_,_,_ in jobs}, {})
