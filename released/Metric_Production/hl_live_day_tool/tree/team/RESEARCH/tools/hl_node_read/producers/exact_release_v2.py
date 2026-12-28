"""Single candidate identity, checked before public work; never an approval."""
import hashlib,importlib.metadata,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
F=HERE.parents[4]
sys.path.insert(0,str(F/'team/RESEARCH/tools'))
from labcore import release
MANIFEST=HERE/'RELEASE_hl_producers_V2_CANDIDATE.json'

def check():
    man=release.check(str(MANIFEST),root=str(F))
    for name,want in man.get('distributions',{}).items():
        actual=importlib.metadata.version(name)
        if actual!=want:raise release.ReleaseRefused(f'{name}: {actual}, candidate requires {want}')
    return dict(manifest=str(MANIFEST),sha256=hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),runtime=release.runtime(),status='IDENTITY_CHECKED_NOT_APPROVED')

if __name__=='__main__':print(json.dumps(check(),indent=2))
