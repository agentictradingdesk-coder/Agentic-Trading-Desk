#!/usr/bin/env python3
"""Synthetic package integrity checks; retains every fixture, no seat operations."""
import hashlib, importlib.util, json, os, subprocess, tempfile
from pathlib import Path
SPEC=importlib.util.spec_from_file_location('v',Path(__file__).with_name('verify_bundle.py'));V=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(V)
UTC=subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()
OUT=Path(tempfile.mkdtemp(prefix='bundle_check_',dir=os.environ.get('TMPDIR')));results=[];seq=0
REQUIRED=['SKILL.md','SEATS.tsv','scripts/handover_v1.py','scripts/test_handover_v1.py','scripts/verify_bundle.py','prompts/TAKEOVER_V2.md','prompts/HANDOVER_V2.md']
def put(p,data):
 global seq
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():seq+=1;Path(str(p)+'.pre_TEST_'+str(seq)).write_bytes(p.read_bytes())
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def dump(p,obj):put(p,json.dumps(obj,sort_keys=True)+'\n')
def fixture(n):
 r=OUT/n;r.mkdir()
 for x in REQUIRED:put(r/x,'synthetic fixture '+x+'\n')
 m={'kind':'HANDOVER_PAYLOAD_V1','version':'1.5','scope':'synthetic fixture only','files':[{'path':x,'bytes':len((r/x).read_bytes()),'sha256':V.digest((r/x).read_bytes())} for x in REQUIRED]};dump(r/'BUNDLE_PAYLOAD.json',m)
 b={'kind':'HANDOVER_BUNDLE_V1','version':'1.5','status':'CANDIDATE','payload_sha256':V.digest((r/'BUNDLE_PAYLOAD.json').read_bytes())};dump(r/'BUNDLE.json',b);return r,m,b
def approve(r,b,**kw):
 a={'kind':'HANDOVER_RELEASE_ACCEPTANCE_V1','verdict':'RELEASE_OK','payload_sha256':b['payload_sha256'],'reviewer':'GPT','scope':'synthetic fixture only'};a.update(kw);dump(r/'ACCEPTANCE.json',a);h=V.digest((r/'ACCEPTANCE.json').read_bytes());b.update(status='RELEASE_OK',acceptance_sha256=h);dump(r/'BUNDLE.json',b);return h
def expect(name,fn,status=None):
 try:
  v=fn();ok=status is not None and v['status']==status;detail=v
 except (V.Refused,ValueError,OSError,TypeError) as e:ok=status is None;detail=str(e)
 results.append({'id':name,'pass':ok,'detail':detail})
r,m,b=fixture('candidate');expect('candidate_integrity',lambda:V.verify(r,True),'CANDIDATE_INTEGRITY_ONLY');expect('candidate_not_approval',lambda:V.verify(r))
h=approve(r,b);expect('accepted_with_external_pin',lambda:V.verify(r,False,h),'RELEASE_OK');expect('no_external_pin',lambda:V.verify(r));expect('wrong_external_pin',lambda:V.verify(r,False,'0'*64))
put(r/'SKILL.md','tampered\n');expect('payload_file_changed',lambda:V.verify(r,False,h))
r,m,b=fixture('wrong_receipt');h=approve(r,b,payload_sha256='0'*64);expect('wrong_payload_receipt',lambda:V.verify(r,False,h))
r,m,b=fixture('wrong_scope');h=approve(r,b,scope='different');expect('wrong_scope',lambda:V.verify(r,False,h))
r,m,b=fixture('wrong_reviewer');h=approve(r,b,reviewer='BUILDER');expect('wrong_reviewer',lambda:V.verify(r,False,h))
r,m,b=fixture('revoked');h=approve(r,b);b['status']='REVOKED';dump(r/'BUNDLE.json',b);expect('revoked_candidate_mode',lambda:V.verify(r,True))
r,m,b=fixture('duplicate');m['files'].append(m['files'][0]);dump(r/'BUNDLE_PAYLOAD.json',m);b['payload_sha256']=V.digest((r/'BUNDLE_PAYLOAD.json').read_bytes());dump(r/'BUNDLE.json',b);expect('duplicate_path',lambda:V.verify(r,True))
r,m,b=fixture('path_escape');m['files'][0]['path']='../outside';dump(r/'BUNDLE_PAYLOAD.json',m);b['payload_sha256']=V.digest((r/'BUNDLE_PAYLOAD.json').read_bytes());dump(r/'BUNDLE.json',b);expect('path_escape',lambda:V.verify(r,True))
r,m,b=fixture('symlink');p=r/'SKILL.md';p.rename(r/'SKILL.preserved');p.symlink_to(r/'SKILL.preserved');expect('symlink_refused',lambda:V.verify(r,True))
r,m,b=fixture('duplicate_json_key');raw=(r/'BUNDLE.json').read_text();put(r/'BUNDLE.json',raw.replace('{','{"status":"RELEASE_OK",',1));expect('duplicate_json_key',lambda:V.verify(r,True))
r,m,b=fixture('no_scope');m.pop('scope');dump(r/'BUNDLE_PAYLOAD.json',m);b['payload_sha256']=V.digest((r/'BUNDLE_PAYLOAD.json').read_bytes());dump(r/'BUNDLE.json',b);expect('missing_scope',lambda:V.verify(r,True))
(OUT/'RESULT.json').write_text(json.dumps({'utc':UTC,'source_sha256':V.digest(Path(V.__file__).read_bytes()),'cases':results},indent=2)+'\n');print(json.dumps({'pass':sum(x['pass'] for x in results),'fail':sum(not x['pass'] for x in results),'receipt':str(OUT/'RESULT.json')}));raise SystemExit(0 if all(x['pass'] for x in results) else 1)
