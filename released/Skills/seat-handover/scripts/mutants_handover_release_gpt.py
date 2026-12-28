#!/usr/bin/env python3
"""Behavioral mutation checks for the independent handover regressions.
Only a recorded failure of the named safety assertion counts as KILLED.
A syntax/import/harness error never counts. All copies and fixtures are retained.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,tempfile,time
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--tool',default=os.environ.get('HANDOVER_TOOL',str(D/'handover_v1.py')));p.add_argument('--out');p.add_argument('--baseline');a=p.parse_args()
TOOL=Path(a.tool).resolve();TEST=D/'test_handover_release_gpt.py';OUT=Path(a.out).resolve() if a.out else Path(tempfile.mkdtemp(prefix='handover_gpt_mutants_',dir=os.environ.get('TMPDIR')));OUT.mkdir(parents=True,exist_ok=True)
src=TOOL.read_text();codehash=hashlib.sha256(TOOL.read_bytes()).hexdigest();UTC=subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip();start=time.monotonic()
if a.baseline:baseline=Path(a.baseline).resolve()
else:
 q=subprocess.run([sys.executable,'-B',str(TEST),'--tool',str(TOOL),'--out',str(OUT/'baseline')],capture_output=True,text=True,timeout=60);(OUT/'baseline_output.txt').write_text(q.stdout+q.stderr);baseline=OUT/'baseline/RESULT.json'
b=json.loads(baseline.read_text());assert b['tool_sha256']==codehash and not b.get('harness_errors') and len(b['cases'])>=22 and all(c['requirement_pass'] for c in b['cases']),'baseline is not complete clean PASS of exact candidate'
M=[
 ('directory barrier swallowed','primary','F4_directory_fsync_swallowed',"        os.fsync(fd)\n    finally:\n        os.close(fd)\n\n\ndef sync_existing", "        os.fsync(fd)\n    except OSError:\n        pass\n    finally:\n        os.close(fd)\n\n\ndef sync_existing"),
 ('intent fsync omitted','primary','F8_action_before_durable_intent',"        write_all(fd, buf.getvalue().encode())\n        os.fsync(fd)","        write_all(fd, buf.getvalue().encode())\n        pass"),
 ('gate journal omitted','supplement','F10_gate_ignores_unrecovered_event',"        bad = [x for x in log_problems(seat) if not x.startswith('no ' + EVENTS)]","        bad = []"),
 ('existing stop ignored','primary','F1_preexisting_unresolved_stop',("        bad += ['unresolved stop or hold: ' + q['id'] for q in pending\n                if STOPWORDS.search(q['text']) and (diag is None or forbids_diagnostics(q['text']))]" if "diag is None or forbids_diagnostics" in src else "        bad += ['unresolved stop or hold: ' + q['id'] for q in pending if STOPWORDS.search(q['text'])]"),"        pass"),
 ('approved replacement not rebound','policy','N5_approved_policy_replacement_invalidates_token',"        if tk.get('policy') != policy:","        if False:"),
 ('unknown runner exempted','primary','F3_readonly_flag_allows_mutation',("        if jobs is None and diag is None:\n            bad.append('runner UNKNOWN" if "if jobs is None and diag is None:" in src else "        if jobs is None:\n            bad.append('runner UNKNOWN"), "        if False:\n            bad.append('runner UNKNOWN"),
 ('shared action identity ignored','supplement','F9_readback_reissues_used_token',"        if any(x['id'] == oid for x in rows(seat, 'OPS.tsv')):","        if False:"),
 ('pipeline status masked','primary','F6_pipeline_failure_masked',"'bash -o pipefail -c ' + shlex.quote(st['smoke']['command'])", "'bash -c ' + shlex.quote(st['smoke']['command'])"),
 ('local module dependency omitted','primary','F7_module_dependency_not_bound',"            names.update(found)","            pass"),
]
old=src[src.index('def rows(seat, name):'):src.index('def fence(seat):')]
new="def rows(seat, name):\n    p = os.path.join(home(seat), name)\n    return list(csv.DictReader(open(p), delimiter='\\t')) if os.path.exists(p) else []\n\n\n"
M.append(('malformed table accepted','torn','N4_torn_ops_header_retry_executes',old,new))
checks=[]
for i,(name,group,target,old,new) in enumerate(M,1):
 assert src.count(old)==1,(name,src.count(old))
 d=OUT/('M%02d'%i);d.mkdir(exist_ok=False);tool=d/'handover_v1.py';tool.write_text(src.replace(old,new))
 q=subprocess.run([sys.executable,'-B',str(TEST),'--tool',str(tool),'--group',group,'--out',str(d/'run')],capture_output=True,text=True,timeout=60);(d/'OUTPUT.txt').write_text(q.stdout+q.stderr)
 try:r=json.loads((d/'run/RESULT.json').read_text())
 except (OSError,ValueError):r={'cases':[],'harness_errors':['no parseable result']}
 failures=[c['id'] for c in r['cases'] if not c['requirement_pass']]
 killed=not r.get('harness_errors') and target in failures
 status='KILLED' if killed else ('INVALID' if r.get('harness_errors') else 'SURVIVED')
 checks.append({'name':name,'group':group,'target':target,'status':status,'returncode':q.returncode,'failures':failures,'harness_errors':r.get('harness_errors'),'mutant_sha256':hashlib.sha256(tool.read_bytes()).hexdigest()});print(name,status,target,flush=True)
r={'utc':UTC,'seconds':round(time.monotonic()-start,3),'tool_sha256':codehash,'test_sha256':hashlib.sha256(TEST.read_bytes()).hexdigest(),'baseline':str(baseline),'checks':checks};out=OUT/'MUTANTS.json';assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n');print('RESULT',sum(c['status']=='KILLED' for c in checks),'KILLED',sum(c['status']=='SURVIVED' for c in checks),'SURVIVED',sum(c['status']=='INVALID' for c in checks),'INVALID',str(out))
raise SystemExit(0 if all(c['status']=='KILLED' for c in checks) else 1)
