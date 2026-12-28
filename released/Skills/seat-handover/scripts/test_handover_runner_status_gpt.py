#!/usr/bin/env python3
"""Independent metadata-only runner status checks. All jobs/queues are synthetic; no dispatch."""
from pathlib import Path
import argparse,datetime,hashlib,importlib.util,json,os,subprocess,tempfile,time
p=argparse.ArgumentParser();p.add_argument('--tool',required=True);p.add_argument('--out');a=p.parse_args();TOOL=Path(a.tool).resolve();OUT=Path(a.out).resolve() if a.out else Path(tempfile.mkdtemp(prefix='handover_status_',dir=os.environ.get('TMPDIR')));OUT.mkdir(parents=True,exist_ok=True);UTC=subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip();OLD=(datetime.datetime.strptime(UTC,'%Y-%m-%dT%H:%M:%SZ')-datetime.timedelta(days=3)).strftime('%Y-%m-%dT%H:%M:%SZ');cases=[];start=time.monotonic()
def put(path,text):path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists(),path;path.write_text(text)
def fixture(name,old=False,status=None,legacy=None,extra_status=None):
 r=OUT/name;rr=r/'orch1_20260817/runner';h=r/'team/TST';h.mkdir(parents=True)
 put(r/'team/SKILLS/seat-handover/SEATS.tsv','seat\tkind\thome\tboard\nTST\treviewer\tteam/TST\thb/TST.txt\n');put(r/'hb/TST.txt','')
 put(rr/'job_claims/J100.claim','TST_lane\t'+(OLD if old else UTC)+'\n');put(rr/'Q_TEST/RUN/100_exact.job.sh','# synthetic only\n')
 if status is not None:put(rr/'Q_TEST/logs/100_exact.status',status)
 if legacy is not None:put(rr/'Q_TEST/logs/100_exact.log',legacy)
 if extra_status is not None:put(rr/'Q_OTHER/RUN/100_other.job.sh','# synthetic duplicate\n');put(rr/'Q_OTHER/logs/100_other.status',extra_status)
 spec=importlib.util.spec_from_file_location('status_candidate',TOOL);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.root=lambda:str(r)
 return m,m.runner_jobs('TST'),m.live_now('TST')[2]
def record(name,observed,expected,ok):cases.append({'id':name,'observed':observed,'expected':expected,'requirement_pass':bool(ok)});print(name,'PASS' if ok else 'FAIL',flush=True)
valid='job=100_exact\nexit=0\nstarted=1\nended=2\n'
m,j,l=fixture('valid_keyed',status=valid);record('S1_valid_keyed_stale_RUN',{'jobs':j,'live':l},'valid exact terminal receipt overrides stale RUN label without queue edits','rc 0 VERIFIED' in j[0][3] and 'STALE QUEUE' in j[0][3] and not l)
for name,status in [('missing_newline',valid.rstrip('\n')),('wrong_job',valid.replace('100_exact','100_foreign')),('duplicate_exit',valid+'exit=0\n'),('bad_exit',valid.replace('exit=0','exit=success')),('reversed_times',valid.replace('started=1\nended=2','started=3\nended=2')),('zero_started',valid.replace('started=1','started=0')),('missing_ended',valid.replace('ended=2\n',''))]:
 m,j,l=fixture(name,status=status);record('S2_'+name,{'jobs':j,'live':l},'invalid keyed status cannot terminate the live job',l==['100'] and not j[0][3].startswith('rc '))
m,j,l=fixture('negative_exit',status=valid.replace('exit=0','exit=-9'));record('S3_negative_exit',{'jobs':j,'live':l},'negative terminal exit is failed, never successful/live','rc -9 FAILED' in j[0][3] and not l)
m,j,l=fixture('recent_legacy_conflict',status=valid,legacy='job 100 rc 2\n');record('S4_recent_legacy_conflict',j,'contradictory failed legacy receipt wins over keyed success','FAILED' in j[0][3] and 'CONFLICT' in j[0][3])
m,j,l=fixture('old_legacy_conflict',old=True,status=valid,legacy='job 100 rc 2\n');record('S5_old_legacy_conflict',j,'old-claim fallback uses same contradictory receipt logic','FAILED' in j[0][3] and 'CONFLICT' in j[0][3])
m,j,l=fixture('old_keyed_conflict',old=True,status=valid,extra_status='job=100_other\nexit=7\nstarted=1\nended=2\n');record('S6_old_multiple_keyed_conflict',j,'old-claim fallback collects all exact job-id terminal receipts','FAILED' in j[0][3] and 'CONFLICT' in j[0][3])
m,j,l=fixture('old_keyed_success',old=True,status=valid);record('S7_old_keyed_success',{'jobs':j,'live':l},'old valid exact success appears with stale placement, not live','rc 0 VERIFIED' in j[0][3] and 'STALE QUEUE' in j[0][3] and not l)
m,j,l=fixture('old_invalid_keyed',old=True,status=valid.replace('100_exact','100_foreign'));record('S8_old_invalid_remains_live',{'jobs':j,'live':l},'old invalid status remains unresolved live',l==['100'] and not j[0][3].startswith('rc '))
result={'utc':UTC,'seconds':round(time.monotonic()-start,3),'tool_sha256':hashlib.sha256(TOOL.read_bytes()).hexdigest(),'cases':cases};p=OUT/'STATUS_CHECKS.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print('RESULT',len(cases),'cases',result['seconds'],'seconds',p);raise SystemExit(0 if all(c['requirement_pass'] for c in cases) else 1)
