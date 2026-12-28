"""Measured serial admission. Checks remain independent of producer formulas."""
import time

def run_checks(jobs,guard=lambda:None):
    reports={};seconds={}
    for name,fn,args,kwargs in jobs:
        if name in reports:raise ValueError('duplicate admission check '+name)
        guard();start=time.monotonic();report=fn(*args,**kwargs);guard()
        if not isinstance(report,dict) or type(report.get('ok')) is not bool:
            raise ValueError('admission check must report explicit boolean ok: '+name)
        reports[name]=report;seconds[name]=time.monotonic()-start
    return reports,seconds
