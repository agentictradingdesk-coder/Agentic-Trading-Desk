"""Declared producer dependencies; selection never means hidden whole-stack work."""
DEPENDENCIES={'HLPX':(), 'HLLIQX':(), 'HLFLOWX':(), 'HLPOSM':('HLPX','HLLIQX'), 'HLPOSX':('HLPX',)}
STREAMS={'HLPX':('fills',),'HLLIQX':('fills',),'HLFLOWX':('fills','positions'),
         'HLPOSM':('fills','positions'),'HLPOSX':('fills','positions')}

def required_families(selected):
    result=set()
    def add(name):
        if name not in DEPENDENCIES:raise ValueError('unknown producer '+name)
        if name in result:return
        result.add(name)
        for dep in DEPENDENCIES[name]:add(dep)
    for name in selected:add(name)
    return frozenset(result)

def required_streams(selected):
    return frozenset(s for f in required_families(selected) for s in STREAMS[f])
