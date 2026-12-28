#!/usr/bin/env python3
"""union_cover_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): the nightly layer-0 job's union receipt check (its inline
UCOVER, V34), unchanged, as a file of this home: a UNION_<from>_<to>.tsv receipt in the Tardis union root must cover A to P.
  python3 -B union_cover_v1.py <union root> <A> <P>      exit 0 covered (prints UNION COVER ...); 1 not covered"""
import hashlib,os,re,sys
d,a,p=sys.argv[1:4]
ok=sorted(f for f in os.listdir(d) if re.match(r"^UNION_[0-9]{8}_[0-9]{8}[.]tsv$",f) and f[6:14]<=a and f[15:23]>=p)
h=lambda f: hashlib.sha256(open(os.path.join(d,f),"rb").read()).hexdigest()[:16]
print("UNION COVER %s to %s: %s" % (a,p,", ".join("%s %s" % (f,h(f)) for f in ok[:3]) or "NONE"))
sys.exit(0 if ok else 1)
