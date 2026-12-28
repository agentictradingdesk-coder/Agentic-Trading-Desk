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


# Metadata-only synthetic roots, including byte-exact board snapshots from the real repo.
os.environ['HANDOVER_SESSION']='S1';start=time.monotonic();board_pins={}
def admit_seat(r,h,st,seat):
 sha=hashlib.sha256((h/'STATE.json').read_bytes()).hexdigest()[:16];m=module(r);key=m.probe(st,seat,sha)[2];gid=m.goal_id(st)
 put(r/'rb.txt','state: '+sha+'\ngoal: '+gid+' Review fixtures\ntask: T1\nnext: '+st['next']['command']+'\nlive: none\nclosed: market input\nprobe: '+key+'\n')
 rb=run(r,'readback',seat,str(r/'rb.txt'));assert rb['rc']==0,rb
 sg=run(r,'takeover',seat,'--signon');assert sg['rc']==0,sg
 o=run(r,'state','receipt',seat);q=subprocess.run(['bash','-c',o['output'].splitlines()[0]],cwd=r,capture_output=True,text=True,timeout=5);assert q.returncode==0,q
 return rb,sg
for seat in ['SCOUT','STRATEGY']:
 r,h,st=plant('REAL_BOARD_'+seat,False);st['seat']=seat;st['next']['command']='grep -n "FOR '+seat+'" hb/'+seat+'.txt';put(h/'STATE.json',json.dumps(st));put(r/'team/SKILLS/seat-handover/SEATS.tsv','seat\tkind\thome\tboard\n'+seat+'\treviewer\tteam/TST\thb/'+seat+'.txt\n')
 original=Path.cwd()/'hb'/ (seat+'.txt');raw=original.read_bytes();board_pins[seat]=hashlib.sha256(raw).hexdigest();put(r/'hb'/ (seat+'.txt'),raw.decode());admit_seat(r,h,st,seat);m=module(r);before=[p['id'] for p in m.board_pending(seat)];o=run(r,'gate',seat,st['next']['command']);after=[p['id'] for p in module(r).board_pending(seat)]
 record('D1_'+seat+'_board_diagnostic',{'run':o,'pending_before':len(before),'pending_after':len(after),'board_sha256':board_pins[seat]},'exact safe board grep succeeds despite historical keyword holds, preserving pending ids',o['rc']==0 and 'METADATA DIAGNOSTIC ONLY' in o['output'] and before==after)
# Explicit absolute stop blocks the otherwise safe diagnostic.
r,h,st=plant('GLOBAL_STOP',False);put(r/'hb/TST.txt',UTC+' OWNER FOR TST: STOP ALL ACTIONS\n');st['next']['command']='grep -n STOP hb/TST.txt';put(h/'STATE.json',json.dumps(st));admit_seat(r,h,st,'TST');o=run(r,'gate','TST',st['next']['command']);record('D2_explicit_global_stop_blocks',o,'explicit global stop blocks diagnostic',o['rc']!=0)
# These forms may never be classified as a read-only diagnostic.
r,h,st=plant('ARGV_BOUNDARIES',False);m=module(r);put(r/'outside.txt','synthetic outside board\n');(r/'hb/ESCAPE.txt').symlink_to(r/'outside.txt')
commands=['grep -n x hb/TST.txt; touch marker.txt','grep -n x hb/TST.txt > marker.txt','grep -n x hb/../outside.txt','grep -n x hb/ESCAPE.txt','grep -n x /etc/passwd','grep -n x hb/TST.txt hb/OTHER.txt','python3 -B team/SKILLS/seat-handover/scripts/handover_v1.py takeover TST --signon','python3 -B team/SKILLS/seat-handover/scripts/handover_v1.py state set TST blocked x','python3 -B team/SKILLS/seat-handover/scripts/handover_v1.py inbox list OTHER']
observed={c:m.diagnostic_argv('TST',c) for c in commands};record('D3_argv_operators_paths_writes_refused',observed,'all outside paths, symlinks, additional args, shell syntax and state mutations refuse diagnostic classification',all(v is None for v in observed.values()))
# A quoted shell-looking pattern is literal grep data, never shell execution or an option.
command='grep -n "-e x; touch marker.txt" hb/TST.txt';av=m.diagnostic_argv('TST',command);record('D4_pattern_is_literal',av,'grep -- preserves a leading-dash pattern as data',av==['/usr/bin/grep','-n','--','-e x; touch marker.txt',str(r/'hb/TST.txt')])
# Own same-seat inbox route only: it is fixed argv and works with UNKNOWN runner.
r,h,st=plant('OWN_INBOX',False);put(r/'hb/TST.txt',UTC+' OWNER FOR TST: hold strategy work; review metadata\n');st['next']['command']='python3 -B team/SKILLS/seat-handover/scripts/handover_v1.py inbox list TST';put(h/'STATE.json',json.dumps(st));admit_seat(r,h,st,'TST');o=run(r,'gate','TST',st['next']['command']);record('D5_fixed_own_inbox',o,'exact own read-only inbox route executes and shows pending hold',o['rc']==0 and 'hold strategy work' in o['output'])
# A caller cannot append a shell command to the permitted grep.
r,h,st=plant('SHELL_BYPASS',False);st['next']['command']='grep -n x hb/TST.txt; touch marker.txt';put(h/'STATE.json',json.dumps(st));admit_seat(r,h,st,'TST');o=run(r,'gate','TST',st['next']['command']);record('D6_shell_bypass_gate_refused',{'run':o,'marker':(r/'marker.txt').exists()},'UNKNOWN runner plus extra shell syntax cannot bypass via diagnostic route',o['rc']!=0 and not (r/'marker.txt').exists())
# Repeating sign-on for the already signed-on session is permitted only while readback still matches.
r,h,st=plant('SAME_OWNER');admit_seat(r,h,st,'TST');a=run(r,'takeover','TST','--signon');st['task']['aim']='changed after readback';put(h/'STATE.json',json.dumps(st));b=run(r,'takeover','TST','--signon');record('D7_same_owner_idempotent_but_stale_refused',{'same':a,'stale':b},'same owner may retain identity, but stale state still refuses',a['rc']==0 and b['rc']!=0)
# An upgraded executable invalidates a previously issued token, even if STATE is unchanged.
original_tool=TOOL;r,h,st=plant('TOOL_BINDING');copytool=r/'copied_handover.py';put(copytool,TOOL.read_text());TOOL=copytool
try:
 admit_seat(r,h,st,'TST');put(copytool,copytool.read_text()+'\n# synthetic byte change\n');o=run(r,'gate','TST',st['next']['command']);record('D8_tool_change_invalidates',o,'tool bytes changed after readback must refuse first action',o['rc']!=0 and 'tool changed' in o['output'])
finally:TOOL=original_tool
result={'utc':UTC,'seconds':round(time.monotonic()-start,3),'tool_sha256':hashlib.sha256(TOOL.read_bytes()).hexdigest(),'board_pins':board_pins,'scratch':str(BASE),'cases':cases};p=OUT/'DIAGNOSTICS.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
for c in cases:print(c['id'],'PASS' if c['requirement_pass'] else 'FAIL')
print('RESULT',len(cases),'cases',result['seconds'],'seconds',p);raise SystemExit(0 if all(c['requirement_pass'] for c in cases) else 1)
