"""Reuse an authenticated immutable converted day across adjacent day builds.

Only the canonical reader can populate the cache; it still checks the full hash.
Stat identity of both manifest and part must remain unchanged on every reuse.
Any change refuses reuse, including content replacement with the same size/mtime
(inode or ctime differs). This is an invocation-local optimization, not a stored
trust receipt. The caller retains only the next day's required lookback.
"""
from collections import OrderedDict
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc

def fingerprint(root,day,stream):
    folder=Path(root)/stream/('day='+day)
    out=[]
    for name in ('manifest.json','part.parquet'):
        p=folder/name
        if p.is_symlink():raise ValueError('cache requires plain converted inputs')
        s=p.stat();out.append((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
    return tuple(out)

class ConvertedInputs:
    def __init__(self,reader,max_bytes=2<<30):
        if max_bytes<0:raise ValueError('negative input cache budget')
        self.reader=reader;self.max_bytes=max_bytes;self.entries=OrderedDict();self.bytes=0
        self.stats=dict(reads=0,reuses=0,evictions=0,peak_bytes=0,trimmed_rows=0)
    def read(self,day,stream,columns=None,coins=None,*,root,from_us=None,to_us=None):
        key=(str(Path(root).resolve()),day,stream,tuple(columns or ()),tuple(sorted(coins)) if coins is not None else None)
        now=fingerprint(root,day,stream)
        if key in self.entries:
            table,seen,lo,hi=self.entries[key]
            if now!=seen:raise ValueError('cached converted input changed; refuse')
            covers=(lo is None or from_us is not None and lo<=from_us) and (hi is None or to_us is not None and to_us<=hi)
            if covers:
                self.stats['reuses']+=1;self.entries.move_to_end(key)
                mask=None
                if from_us is not None:mask=pc.greater_equal(table['block_time_us'],from_us)
                if to_us is not None:
                    upper=pc.less(table['block_time_us'],to_us);mask=upper if mask is None else pc.and_(mask,upper)
                return table.filter(mask) if mask is not None else table
            self.bytes-=table.nbytes;del self.entries[key]
        table=self.reader(day,stream,columns,coins,root=str(root),from_us=from_us,to_us=to_us)
        self.stats['reads']+=1
        if fingerprint(root,day,stream)!=now:raise ValueError('converted input changed during read')
        if table.nbytes<=self.max_bytes:
            while self.entries and self.bytes+table.nbytes>self.max_bytes:
                _,(old,*_)=self.entries.popitem(last=False);self.bytes-=old.nbytes;self.stats['evictions']+=1
            self.entries[key]=(table,now,from_us,to_us);self.bytes+=table.nbytes
            self.stats['peak_bytes']=max(self.stats['peak_bytes'],self.bytes)
        return table
    def retain(self,days,from_us=None,full_streams=()):
        for key in list(self.entries):
            if key[1] not in days:
                self.bytes-=self.entries[key][0].nbytes;del self.entries[key]

            elif from_us is not None and key[2] not in full_streams:
                table,seen,lo,hi=self.entries[key]
                if lo is None or lo<from_us:
                    tail=table.filter(pc.greater_equal(table['block_time_us'],from_us))
                    self.bytes+=tail.nbytes-table.nbytes
                    self.stats['trimmed_rows']+=table.num_rows-tail.num_rows
                    self.entries[key]=(tail,seen,from_us,hi)
