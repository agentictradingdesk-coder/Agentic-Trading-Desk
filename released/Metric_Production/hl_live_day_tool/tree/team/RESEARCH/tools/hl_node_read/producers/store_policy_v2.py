"""Explicit owner-authorized HL destination; never overwrite existing parts."""
from pathlib import Path

MAC_STORE=Path('${HOME_DIR}/volat_store/lab_days')

def preflight(root,day,selected):
    root=Path(root)
    if root!=MAC_STORE or root.resolve()!=MAC_STORE:
        raise ValueError('store-root must be the Mac lab_days home, not a link or another store')
    if not (root/'FORMAT.json').is_file():raise ValueError('existing canonical store FORMAT.json required')
    for family in selected:
        if family not in {'HLPX','HLLIQX','HLFLOWX','HLPOSM','HLPOSX'}:raise ValueError('not an HL family')
        part=root/('day='+day)/('X1.'+family)
        if part.exists():raise FileExistsError('preserve existing producer part: '+str(part))
    return root
