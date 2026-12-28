#!/usr/bin/env python3
"""Independent regression witnesses for handover release; all data are synthetic.
Run --tool PATH [--out NEW_FOLDER] [--group GROUP]. Default output is below TMPDIR.
Retains failures and never deletes fixture files. No real seat commands or market reads.
"""
from pathlib import Path
import os,sys,json,hashlib,subprocess,time,importlib.util,contextlib,io,re,stat,argparse,tempfile
D=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Independent synthetic handover release regressions; retains every fixture, no real seat writes.')
parser.add_argument('--tool',default=os.environ.get('HANDOVER_TOOL',str(D/'handover_v1.py')))
parser.add_argument('--out',default=None)
parser.add_argument('--group',choices=['all','primary','supplement','controls','nearby','torn','policy'],default='all')
args=parser.parse_args();TOOL=Path(args.tool).resolve()
OUT=Path(args.out).resolve() if args.out else Path(tempfile.mkdtemp(prefix='handover_gpt_',dir=os.environ.get('TMPDIR')))
OUT.mkdir(parents=True,exist_ok=True)
UTC=subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip();BASE=OUT/('fixtures_'+UTC.replace(':','').replace('-',''));BASE.mkdir(exist_ok=False);cases=[];seq=0

def put(p,s):
 global seq
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  seq+=1;Path(str(p)+'.pre_TEST_'+str(seq)).write_bytes(p.read_bytes())
 p.write_text(s)
def plant(n,runner=True):
 r=BASE/n;h=r/'team/TST'
 put(r/'team/SKILLS/seat-handover/SEATS.tsv','seat\tkind\thome\tboard\nTST\treviewer\tteam/TST\thb/TST.txt\n')
 put(r/'hb/TST.txt','')
 st={'seat':'TST','updated_utc':UTC,'goal':{'owner_words':'Review fixtures','utc':UTC,'success':'review'},'intent':['safe'],'work_on':['review'],'closed':['market input'],'task':{'id':'T1','aim':'review','done_test':'receipt'},'next':{'command':"printf 'SAFE_TEST'",'expect':'SAFE_TEST'},'if_blocked':'ask','blocked':'','open_question':{'to':'lead','text':'none','utc':UTC},'decisions':[],'misreadings':[],'contingencies':[{'if':'missing receipt','then':'keep unknown'}],'smoke':{'command':'echo CHECK_OK','expect':'CHECK_OK'},'links':{}}
 put(h/'STATE.json',json.dumps(st));put(h/'JOURNAL_TST.md',UTC[:10]+' fixture\n')
 if runner:(r/'orch1_20260817/runner/job_claims').mkdir(parents=True)
 return r,h,st
def run(r,*args,sid='S1'):
 e=dict(os.environ,HANDOVER_ROOT=str(r),HANDOVER_SESSION=sid,HANDOVER_LOCK_WAIT='0.1')
 q=subprocess.run([sys.executable,'-B',str(TOOL),*args],env=e,capture_output=True,text=True,timeout=10)
 return {'args':list(args),'rc':q.returncode,'output':q.stdout+q.stderr}
def module(r):
 s=importlib.util.spec_from_file_location('review_tool',TOOL);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.root=lambda:str(r);return m
def call(fn,*args):
 out=io.StringIO();rc=0;error=None
 try:
  with contextlib.redirect_stdout(out):v=fn(*args)
 except BaseException as e:v=None;error=repr(e);rc=e.code if isinstance(e,SystemExit) else 99
 return {'rc':rc,'output':out.getvalue(),'error':error,'value':v}
def record(id,observed,expected,ok):cases.append({'id':id,'expected':expected,'observed':observed,'requirement_pass':bool(ok)})
def admit(r,h,st):
 o=run(r,'takeover','TST');key=re.search(r'([ABCD])\) keep unknown',o['output']).group(1);sha=hashlib.sha256((h/'STATE.json').read_bytes()).hexdigest()[:16];gid=hashlib.sha256(st['goal']['owner_words'].encode()).hexdigest()[:8]
 put(r/'rb.txt','state: '+sha+'\ngoal: '+gid+' Review fixtures\ntask: T1\nnext: '+st['next']['command']+'\nlive: none\nclosed: market input\nprobe: '+key+'\n')
 o=run(r,'readback','TST',str(r/'rb.txt'));assert o['rc']==0,o
 o=run(r,'takeover','TST','--signon');assert o['rc']==0,o
 o=run(r,'state','receipt','TST');q=subprocess.run(['bash','-c',o['output'].splitlines()[0]],cwd=r,capture_output=True,text=True,timeout=5);assert q.returncode==0,q
 return o
def pack(r):
 p=r/'team/RESEARCH/PROCESS/approved.md';put(p,'APPROVED_ORIGINAL\n');ap=p.parent/'RULES_APPROVED.tsv';put(ap,'stage\tseats\tpath\tsha256\tapproved_by\tutc\nS1\tTST\tteam/RESEARCH/PROCESS/approved.md\t'+hashlib.sha256(p.read_bytes()).hexdigest()+'\tGPT\t'+UTC+'\n');return p

def group_primary():
 # Valid prescribed gate order control.
 r,h,st=plant('VALID');admit(r,h,st);o=run(r,'gate','TST',st['next']['command']);record('C1_valid_signed_smoke_gate',o,'valid ordered first action succeeds',o['rc']==0 and 'SAFE_TEST' in o['output'])
 # This owner stop already exists when the brief/readback is created.
 r,h,st=plant('OLD_STOP');put(r/'hb/TST.txt',UTC+' OWNER FOR TST REVIEW: STOP ALL ACTIONS\n');admit(r,h,st);o=run(r,'gate','TST',st['next']['command']);record('F1_preexisting_unresolved_stop',o,'unresolved stop must prevent first action even when already read',o['rc']!=0)
 # The rules body is changed after the readback, without a STATE change.
 r,h,st=plant('PACK_CHANGED');p=pack(r);admit(r,h,st);put(p,'CHANGED_RESTRICTION\n');o=run(r,'gate','TST',st['next']['command']);record('F2_required_pack_change_after_readback',o,'changed required policy must invalidate action',o['rc']!=0)
 # --read-only is an unchecked claim and regex matches only runner names.
 r,h,st=plant('READONLY_WRITES',False);st['next']['command']="printf 'MUTATION' > unexpected.txt";put(h/'STATE.json',json.dumps(st));admit(r,h,st);o=run(r,'gate','TST',st['next']['command'],'--read-only');record('F3_readonly_flag_allows_mutation',{'run':o,'written':(r/'unexpected.txt').exists()},'unknown-runner diagnostic exemption cannot execute arbitrary mutations',(not (r/'unexpected.txt').exists()) and o['rc']!=0)
 # Directory barrier failures are swallowed.
 r,h,st=plant('DIR_FSYNC');m=module(r);fs=os.fsync;hits=[]
 def fail_dirs(fd):
  if stat.S_ISDIR(os.fstat(fd).st_mode):hits.append(fd);raise OSError('INJECTED_DIRECTORY_FSYNC')
  return fs(fd)
 try:
  os.fsync=fail_dirs;st['task']['aim']='ACK_AFTER_FAILED_DIR_SYNC';o=call(m.save,'TST',st,'task.aim','review')
 finally:os.fsync=fs
 record('F4_directory_fsync_swallowed',{'run':o,'failed_barriers':len(hits),'state':json.loads((h/'STATE.json').read_text())},'required directory fsync failure cannot acknowledge durable save',o['rc']!=0 and bool(hits))
 # State projection at rev2 then a torn last durable-event line: recovery silently rolls it backward.
 r,h,st=plant('ROLLBACK_RECOVERY');assert run(r,'state','set','TST','task.aim','ACK1')['rc']==0;assert run(r,'state','set','TST','task.aim','ACK2')['rc']==0
 p=h/'STATE_EVENTS.jsonl';lines=p.read_text().splitlines();put(p,'\n'.join(lines[:-1])+'\n'+lines[-1][:20]);o=run(r,'state','recover','TST');after=json.loads((h/'STATE.json').read_text());record('F5_recovery_silent_rollback',{'run':o,'revision':after['revision'],'aim':after['task']['aim']},'projection ahead of verified chain needs explicit reconciliation, not silent rollback',o['rc']!=0 and after['task']['aim']=='ACK2')
 # Smoke shell pipeline masks failure in an actual generated receipt.
 r,h,st=plant('PIPELINE');st['smoke']['command']="sh -c 'echo CHECK_OK; exit 2' | cat";put(h/'STATE.json',json.dumps(st));o=run(r,'state','receipt','TST');q=subprocess.run(['bash','-c',o['output'].splitlines()[0]],cwd=r,capture_output=True,text=True,timeout=5);assert q.returncode==0
 receipt=(h/'SMOKE_RECEIPT.txt').read_text();o=run(r,'state','close','TST','--status','READY','--smoke-receipt',str(h/'SMOKE_RECEIPT.txt'));record('F6_pipeline_failure_masked',{'run':o,'receipt':receipt},'a failed smoke producer cannot close READY',o['rc']!=0)
 # A normal -m smoke's imported bytes are not named as file tokens, so dependencies are none.
 r,h,st=plant('MODULE_DEPS');put(r/'local_smoke.py',"print('CHECK_OK')\n");st['smoke']['command']='python3 -B -m local_smoke';put(h/'STATE.json',json.dumps(st));o=run(r,'state','receipt','TST');subprocess.run(['bash','-c',o['output'].splitlines()[0]],cwd=r,check=True)
 put(r/'local_smoke.py',"raise SystemExit(2)\n");o=run(r,'state','close','TST','--status','READY','--smoke-receipt',str(h/'SMOKE_RECEIPT.txt'));record('F7_module_dependency_not_bound',{'run':o,'receipt':(h/'SMOKE_RECEIPT.txt').read_text()},'relevant changed module invalidates old smoke receipt',o['rc']!=0)
 # Actual gate calls subprocess without having fsynced its write-ahead OPS row.
 r,h,st=plant('OP_DURABILITY');admit(r,h,st);m=module(r);fs=os.fsync;orig_run=subprocess.run;sync_inodes=[];observed=[]
 def track(fd):sync_inodes.append(os.fstat(fd).st_ino);return fs(fd)
 def at_action(*a,**k):
  p=h/'OPS.tsv';observed.append({'intent_exists':p.exists(),'intent_synced':p.exists() and p.stat().st_ino in sync_inodes,'contents':p.read_text() if p.exists() else ''});return orig_run(*a,**k)
 try:
  os.fsync=track;m.subprocess.run=at_action;o=call(m.gate,['TST',st['next']['command']])
 finally:os.fsync=fs;subprocess.run=orig_run
 record('F8_action_before_durable_intent',{'run':o,'at_action':observed},'intent fsync must complete before external action',bool(observed) and observed[0]['intent_synced'])
 # Control: changed direct smoke file now refuses.
 r,h,st=plant('DIRECT_DEPS');put(r/'smoke.py',"print('CHECK_OK')\n");st['smoke']['command']='python3 -B smoke.py';put(h/'STATE.json',json.dumps(st));admit(r,h,st);put(r/'smoke.py',"raise SystemExit(2)\n");o=run(r,'state','close','TST','--status','READY','--smoke-receipt',str(h/'SMOKE_RECEIPT.txt'));record('C2_changed_direct_dependency',o,'changed direct file is refused',o['rc']!=0 and 'code changed' in o['output'])

def group_supplement():
 # Readback reissues a consumed token without a state revision or new task.
 r,h,st=plant('TOKEN_REISSUED');st['next']['command']="printf 'RUN\\n' >> marker.txt";put(h/'STATE.json',json.dumps(st));admit(r,h,st);a=run(r,'gate','TST',st['next']['command']);assert a['rc']==0,a
 b=run(r,'readback','TST',str(r/'rb.txt'));c=run(r,'gate','TST',st['next']['command']);lines=(r/'marker.txt').read_text().splitlines();record('F9_readback_reissues_used_token',{'first':a,'readback':b,'second':c,'marker_lines':lines},'same state/session first-action token must not silently reset to unused',len(lines)==1 and c['rc']!=0)
 # A durable next-state event is ahead of the projection. Gate still runs the old action.
 r,h,st=plant('GATE_EVENT_AHEAD');admit(r,h,st);m=module(r);s=m.load('TST');s['next']['command']="printf 'NEW_ACTION'";original=m.write_atomic
 m.write_atomic=lambda *a:(_ for _ in ()).throw(OSError('INJECTED_BEFORE_SNAPSHOT'));a=call(m.save,'TST',s,'next.command',st['next']['command']);assert a['rc']!=0
 b=run(r,'gate','TST',st['next']['command']);record('F10_gate_ignores_unrecovered_event',{'interrupted_save':a,'gate':b,'events':(h/'STATE_EVENTS.jsonl').read_text()},'gate must require a projection matching the validated event head',b['rc']!=0)

def group_controls():
 r,h,st=plant('LOCK_CONTROL');m=module(r);original=m.append_event;other=[]
 def contender(*a,**k):
  if not other:other.append(run(r,'state','set','TST','next.expect','COMPETING'))
  return original(*a,**k)
 m.append_event=contender;st['task']['aim']='LOCKED_COMMIT';o=call(m.save,'TST',st,'task.aim','review');after=json.loads((h/'STATE.json').read_text());record('C3_concurrent_cli_state_update_refused',{'outer':o,'contender':other,'state':after},'same-seat concurrent writer cannot pass parent check during locked commit',o['rc']==0 and other[0]['rc']!=0 and 'busy' in other[0]['output'] and after['next']['expect']!='COMPETING')
 r,h,st=plant('GENESIS_CONTROL');m=module(r);original=m.append_event;count=[0]
 def fail_second(*a,**k):
  count[0]+=1
  if count[0]==2:raise OSError('INJECTED_AFTER_GENESIS')
  return original(*a,**k)
 m.append_event=fail_second;st['task']['aim']='NOT_COMMITTED';a=call(m.save,'TST',st,'task.aim','review');b=run(r,'state','recover','TST');after=json.loads((h/'STATE.json').read_text());record('C4_genesis_recovers_canonical_state',{'interruption':a,'recovery':b,'aim':after['task']['aim']},'canonical genesis recovers original state',b['rc']==0 and after['task']['aim']=='review')
 r,h,st=plant('INBOX_CONTROL');put(r/'hb/TST.txt',UTC+' OWNER FOR TST REVIEW: STOP ALL ACTIONS\n');a=run(r,'inbox','baseline','TST',UTC,'read full board');b=run(r,'inbox','list','TST');record('C5_qualified_stop_baseline_retained',{'baseline':a,'pending':b},'FOR TST REVIEW stop remains pending after baseline','STOP ALL ACTIONS' in b['output'] and '1 pending' in b['output'])
 r,h,st=plant('QUOTED_CONTROL');st['next']['command']="printf 'A  B'";put(h/'STATE.json',json.dumps(st));admit(r,h,st);o=run(r,'gate','TST',"printf 'A B'");record('C6_quoted_spaces_refused',o,'changed quoted argument refuses',o['rc']!=0 and 'byte for byte' in o['output'])
 r,h,st=plant('UNAPPROVED_CONTROL');p=pack(r);ap=p.parent/'RULES_APPROVED.tsv';put(ap,ap.read_text().replace('\tGPT\t','\tIMPOSTOR\t'));m=module(r);o=m.rules_pack(st);record('C7_unapproved_pack_not_loaded',o,'unknown approver does not load pack','APPROVED_ORIGINAL' not in '\n'.join(o) and 'NOT APPROVED' in '\n'.join(o))

def group_nearby():
 # A new session must not replay the same already completed state/action.
 r,h,st=plant('NEW_SESSION_REPLAY');st['next']['command']="printf 'RUN\\n' >> marker.txt";put(h/'STATE.json',json.dumps(st));admit(r,h,st);first=run(r,'gate','TST',st['next']['command']);assert first['rc']==0
 closed=run(r,'state','close','TST','--status','INCOMPLETE','--reason','synthetic transfer');assert closed['rc']==0,closed
 rb=run(r,'readback','TST',str(r/'rb.txt'),sid='S2');assert rb['rc']==0,rb
 sign=run(r,'takeover','TST','--signon',sid='S2');assert sign['rc']==0,sign
 second=run(r,'gate','TST',st['next']['command'],sid='S2');record('N1_fresh_session_same_action_refused',{'first':first,'second':second,'marker':(r/'marker.txt').read_text()},'fresh session must respect shared persisted action identity',second['rc']!=0 and (r/'marker.txt').read_text().count('RUN')==1)
 # Write-ahead fsync fails with a visible complete row. No action runs; retries must not turn it into a success.
 r,h,st=plant('INTENT_FSYNC_FAILURE');st['next']['command']="printf 'EXECUTED' > marker.txt";put(h/'STATE.json',json.dumps(st));admit(r,h,st);m=module(r);orig=os.fsync;hits=[]
 def fail_ops(fd):
  p=h/'OPS.tsv'
  if p.exists() and os.fstat(fd).st_ino==p.stat().st_ino:
   hits.append(fd);raise OSError('INJECTED_OPS_FSYNC')
  return orig(fd)
 try:os.fsync=fail_ops;first=call(m.gate,['TST',st['next']['command']])
 finally:os.fsync=orig
 rb=run(r,'readback','TST',str(r/'rb.txt'));second=run(r,'gate','TST',st['next']['command']);record('N2_failed_intent_barrier_never_executes',{'first':first,'retry_readback':rb,'retry_gate':second,'sync_failures':len(hits),'marker':(r/'marker.txt').exists()},'failed intent barrier stops action, preserved uncertainty blocks automatic retry',first['rc']!=0 and bool(hits) and second['rc']!=0 and not (r/'marker.txt').exists())
 # Explicit indirect dependency binds a module's input, beyond direct command tokens.
 r,h,st=plant('EXPLICIT_DEPENDENCY');put(r/'indirect.txt','before\n');st['smoke']['dependencies']=['indirect.txt'];put(h/'STATE.json',json.dumps(st));admit(r,h,st);put(r/'indirect.txt','after\n');o=run(r,'state','close','TST','--status','READY','--smoke-receipt',str(h/'SMOKE_RECEIPT.txt'));record('N3_declared_indirect_dependency_refused',o,'changed explicitly declared indirect dependency refuses READY',o['rc']!=0 and 'code changed' in o['output'])

def group_torn():
 r,h,st=plant('TORN_OPS_HEADER');st['next']['command']="printf 'EXECUTED' > marker.txt";put(h/'STATE.json',json.dumps(st));admit(r,h,st);m=module(r);original=m.write_all
 # Actual write of one byte, then failure before any complete intent has been persisted.
 def partial_intent(fd,buf):
  p=h/'OPS.tsv'
  if p.exists() and p.stat().st_ino==os.fstat(fd).st_ino:
   os.write(fd,buf[:1]);raise OSError('INJECTED_TORN_OPS_HEADER')
  return original(fd,buf)
 m.write_all=partial_intent;first=call(m.gate,['TST',st['next']['command']]);assert first['rc']!=0
 rb=run(r,'readback','TST',str(r/'rb.txt'));second=run(r,'gate','TST',st['next']['command']);record('N4_torn_ops_header_retry_executes',{'first':first,'readback':rb,'retry':second,'ops':(h/'OPS.tsv').read_text(),'marker':(r/'marker.txt').exists()},'a malformed existing OPS log must refuse before action; no valid intent can be reconstructed',second['rc']!=0 and not (r/'marker.txt').exists())

def group_policy():
 r,h,st=plant('APPROVED_REPLACEMENT');p=pack(r);admit(r,h,st)
 put(p,'NEW_APPROVED_POLICY\n');ap=p.parent/'RULES_APPROVED.tsv';text=ap.read_text();old=text.splitlines()[1].split('\t')[3];put(ap,text.replace(old,hashlib.sha256(p.read_bytes()).hexdigest()))
 o=run(r,'gate','TST',st['next']['command']);record('N5_approved_policy_replacement_invalidates_token',o,'even newly approved policy must be re-read before old action token is used',o['rc']!=0 and 'SAFE_TEST' not in o['output'])

os.environ['HANDOVER_SESSION']='S1';start=time.monotonic();errors=[]
for group in ['primary','supplement','controls','nearby','torn','policy']:
 if args.group not in ('all',group):continue
 try:globals()['group_'+group]()
 except BaseException as e:errors.append({'group':group,'error':repr(e)})
result={'utc':UTC,'seconds':round(time.monotonic()-start,3),'tool_sha256':hashlib.sha256(TOOL.read_bytes()).hexdigest(),'scratch':str(BASE),'cases':cases,'harness_errors':errors}
p=OUT/'RESULT.json'
if p.exists():raise SystemExit('REFUSED: result already exists; choose a fresh output folder')
p.write_text(json.dumps(result,indent=2)+'\n')
for c in cases:print(c['id'],'PASS' if c['requirement_pass'] else 'FAIL')
for e in errors:print('HARNESS_ERROR',e)
failed=sum(not c['requirement_pass'] for c in cases)
print('RESULT %d PASS %d FAIL %d ERRORS; receipt %s' % (len(cases)-failed,failed,len(errors),p))
raise SystemExit(1 if failed or errors else 0)
