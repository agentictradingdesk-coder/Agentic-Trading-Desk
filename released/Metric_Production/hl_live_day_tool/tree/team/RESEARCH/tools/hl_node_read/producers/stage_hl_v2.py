"""Named HL converted bundles; addon_raw B6 lifecycle with full hash checks.
Tardis naming remains in addon_raw_v1. Originals are never removed here.
"""
import hashlib,json,os,shutil
from pathlib import Path

def digest(path,guard=lambda:None):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        while True:
            guard();b=f.read(4*1024*1024)
            if not b:break
            h.update(b)
    return h.hexdigest()

class Stage:
    def __init__(self,source,root,guard):
        self.source=Path(source).resolve();self.root=Path(root).resolve();self.guard=guard;self.entries={}
        if self.root==self.source or self.root.is_relative_to(self.source) or self.source.is_relative_to(self.root):raise ValueError('source and stage must be separate')
        self.root.mkdir(parents=True,exist_ok=False)
        (self.root/'OWNED_STAGE.json').write_text(json.dumps({'source':str(self.source),'root':str(self.root)}))

    def prepare(self,days,streams=('fills','positions')):
        for day,required in days:
            for stream in streams:
                rel=Path(stream)/('day='+day);mp=self.source/rel/'manifest.json'
                if not mp.exists() and not required:continue
                m=json.loads(mp.read_text())
                if m['day']!=day or m['stream']!=stream:raise ValueError('wrong input identity')
                for name in ('manifest.json','part.parquet'):
                    src=self.source/rel/name;dst=self.root/rel/name
                    if str(dst) in self.entries:continue
                    if src.is_symlink() or not src.is_file():raise ValueError('plain source file required')
                    before=src.stat();want=digest(src,self.guard)
                    if name=='part.parquet' and want[:16]!=m['part_sha16']:raise ValueError('part differs from source manifest')
                    if shutil.disk_usage(self.root).free < before.st_size+2*1024**3:raise OSError('staging reserve insufficient')
                    dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_suffix(dst.suffix+'.partial')
                    with src.open('rb') as r,tmp.open('xb') as w:
                        while True:
                            self.guard();b=r.read(4*1024*1024)
                            if not b:break
                            w.write(b)
                        w.flush();os.fsync(w.fileno())
                    if digest(tmp,self.guard)!=want or digest(src,self.guard)!=want:raise ValueError('source changed or copy corrupt')
                    tmp.rename(dst)
                    self.entries[str(dst)]=dict(source=str(src),sha256=want,day=day,bytes=before.st_size)
        self.record()

    def record(self):
        (self.root/'STAGED.json').write_text(json.dumps(self.entries,indent=2)+'\n')

    def release(self,keep_days=()):
        victims=[(Path(p),e) for p,e in self.entries.items() if e['day'] not in keep_days]
        for p,e in victims:
            src=Path(e['source'])
            if p.is_symlink() or not p.resolve().is_relative_to(self.root) or src.is_symlink() or os.path.samefile(src,p):raise ValueError('unsafe staging cleanup')
            if digest(src,self.guard)!=e['sha256'] or digest(p,self.guard)!=e['sha256']:raise ValueError('changed original/copy; retain staging')
        removed=[]
        for p,e in victims:
            self.guard();p.unlink();del self.entries[str(p)];removed.append(dict(path=str(p),**e))
        self.record();return removed

def stable_sources(sources,mapping,guard=lambda:None):
    out={}
    for path,sha in sources.items():
        e=mapping[path]
        if e['sha256'][:16]!=sha or digest(path,guard)!=e['sha256'] or digest(e['source'],guard)!=e['sha256']:raise ValueError('unverified source translation')
        out[e['source']]=sha
    return out
