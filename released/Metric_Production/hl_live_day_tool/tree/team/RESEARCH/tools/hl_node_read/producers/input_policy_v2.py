"""Shared HL selection and safety policy; law plus task authorization intersection."""
import csv,json,sys,datetime as dt
from pathlib import Path
HERE=Path(__file__).resolve().parent
F=HERE.parents[4]
sys.path.insert(0,str(F/'team/LAB3/code'))
sys.path.insert(0,str(F/'team/RESEARCH/tools'))
from lab3 import law
from labcore.ids import sha16_file
ROSTERS=F/'knowledge/roster'
DEFAULT_ROSTER='20261019'
# Native contract units are retained; aliases do not multiply quantity or price.
ALIASES={'PEPE':'kPEPE','SHIB':'kSHIB','BONK':'kBONK','FLOKI':'kFLOKI','LUNC':'kLUNC'}

def check_day(day):
    try:law._valid_day(day)
    except (ValueError,TypeError):raise ValueError('BAD_DAY: YYYYMMDD required') from None
    why=law.store_refusal('hl_node_cols',day,'research')
    if why:raise ValueError('STORE_REFUSED: '+why)
    # Explicit current owner authorization, not a replacement research law.
    if not '20250901'<=str(day)<='20260228':raise ValueError('STORE_REFUSED: BUILD dates Sep2025-Feb2026 only (A45 scope)')

def _roster(name,rosters=None):
    name=name.removeprefix('ROSTER_').removesuffix('.csv')
    if len(name)!=8 or not name.isdigit():raise ValueError('UNKNOWN_ROSTER: '+name)
    root=Path(rosters) if rosters is not None else ROSTERS
    if (root/'knowledge/roster').is_dir():root=root/'knowledge/roster'
    p=root/('ROSTER_'+name+'.csv')
    if not p.is_file():raise ValueError('UNKNOWN_ROSTER: '+name)
    with p.open() as f:coins=[r['coin'] for r in csv.DictReader(l for l in f if not l.startswith('#'))]
    return coins,p,sha16_file(p)

def resolve_coins(selection,*,rosters=None,day=None):
    if isinstance(selection,str):selection=selection.split(',')
    requested=list(selection)
    def week():
        if day is None:raise ValueError('UNKNOWN_ROSTER: dated selection requires a day')
        check_day(day)
        d=dt.datetime.strptime(day,'%Y%m%d').date()
        return (d-dt.timedelta(days=d.weekday())).strftime('%Y%m%d')
    if len(requested)==1 and requested[0].startswith('ROSTER:'):
        name=requested[0].split(':',1)[1]
        requested,p,sha=_roster(week() if name=='AUTO' else name,rosters)
    else:
        known,p,sha=_roster(week() if rosters is not None else DEFAULT_ROSTER,rosters)
        permitted=set(known)|{ALIASES.get(c,c) for c in known}
        unknown=[c for c in requested if c not in permitted]
        if unknown:raise ValueError('UNKNOWN_COIN: '+','.join(unknown))
    native=[ALIASES.get(c,c) for c in requested]
    if not native or len(set(native))!=len(native):raise ValueError('UNKNOWN_COIN: empty or duplicated native selection')
    return native,dict(requested=requested,native_to_output=dict(zip(native,requested)),roster=str(p),roster_sha16=sha,unit_policy='native quantities and prices; no rescaling')

def check_output(out,cols=None):
    out=Path(out).resolve()
    blocked=[Path('${HOME_DIR}/volat_store'),Path('/Volumes/SEAGATE8/volat_archive')]
    if cols is not None:blocked.append(Path(cols).resolve())
    if any(out==x or out.is_relative_to(x) or x.is_relative_to(out) for x in blocked):
        raise ValueError('OUT_IS_STORE: isolated proof output required')
    if out.exists():raise FileExistsError('output already exists; preserve the earlier attempt')
