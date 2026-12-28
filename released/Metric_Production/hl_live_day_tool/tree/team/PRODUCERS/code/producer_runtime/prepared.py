"""Invocation-scoped array reuse. Never a persistent source-authentication cache.

The canonical reader authenticates files first. Entries hold their input object,
so Python id reuse cannot alias another table. Cached arrays are read-only.
One bounded LRU per context; exit drops references even on exceptions.
"""
from collections import OrderedDict
from contextvars import ContextVar
import numpy as np

_scope = ContextVar('metric_prepared_inputs', default=None)

def _bytes(value):
    if isinstance(value, tuple):return sum(_bytes(v) for v in value)
    if isinstance(value, np.ndarray):
        # Conservative charge for materialized string/None objects as well as references.
        return value.nbytes + (value.size*128 if value.dtype.hasobject else 0)
    return getattr(value,'nbytes',0)

class PreparedInputs:
    def __init__(self, max_bytes=1<<30):
        if max_bytes < 0:raise ValueError('negative cache budget')
        self.max_bytes=max_bytes;self.entries=OrderedDict();self.bytes=0
        self.stats=dict(hits=0,misses=0,evictions=0,peak_bytes=0)
    def __enter__(self):
        self.token=_scope.set(self);return self
    def __exit__(self,*exc):
        _scope.reset(self.token);self.entries.clear();self.bytes=0
    def get(self,table,key,build):
        k=(id(table),key)
        if k in self.entries:
            self.stats['hits']+=1;self.entries.move_to_end(k);return self.entries[k][1]
        self.stats['misses']+=1;value=build();size=_bytes(value)
        if size>self.max_bytes:return value
        while self.entries and self.bytes+size>self.max_bytes:
            _,(_,_,old)=self.entries.popitem(last=False);self.bytes-=old;self.stats['evictions']+=1
        for v in value if isinstance(value,tuple) else (value,):
            if isinstance(v,np.ndarray):v.flags.writeable=False
        self.entries[k]=(table,value,size);self.bytes+=size
        self.stats['peak_bytes']=max(self.stats['peak_bytes'],self.bytes)
        return value

def _reuse(table,key,build):
    s=_scope.get()
    # Mutable planted dicts are deliberately uncached; only immutable Arrow tables.
    return s.get(table,key,build) if s is not None and hasattr(table,'column') else build()

def column(table,name):
    return _reuse(table,('column',name),lambda: table.column(name).to_numpy(zero_copy_only=False)
                  if hasattr(table,'column') else np.asarray(table[name]))

def dictionary(table,name):
    def build():
        if hasattr(table,'column'):
            d=table.column(name).combine_chunks().dictionary_encode()
            return d.indices.to_numpy(zero_copy_only=False).astype(np.int64),np.asarray(d.dictionary.to_pylist(),dtype='U')
        values,codes=np.unique(np.asarray(table[name]).astype('U'),return_inverse=True)
        return codes.astype(np.int64),values
    return _reuse(table,('dictionary',name),build)

def words(table,name,default=None):
    """Nullable repeated text, one dictionary expansion per immutable source."""
    def build():
        if name not in table.column_names:return np.full(table.num_rows,default,object)
        d=table.column(name).combine_chunks().dictionary_encode()
        labels=np.asarray(d.dictionary.to_pylist()+[None],object)
        codes=d.indices.fill_null(len(labels)-1).to_numpy(zero_copy_only=False)
        return labels[codes]
    return _reuse(table,('words',name,default),build)

def codes_for(table,name,mapping,default=-1):
    """Map distinct source labels once, preserving null as an explicit key."""
    def build():
        d=table.column(name).combine_chunks().dictionary_encode()
        labels=d.dictionary.to_pylist()+[None]
        lookup=np.asarray([mapping.get(v,default) for v in labels],np.int64)
        return lookup[d.indices.fill_null(len(labels)-1).to_numpy(zero_copy_only=False)]
    return _reuse(table,('codes_for',name,tuple(mapping.items()),default),build)

def select_where(table,columns,equals):
    """One immutable Arrow filter shared by all metrics/coins in this invocation."""
    import pyarrow.compute as pc
    key=('select',tuple(columns),tuple(sorted(equals.items())))
    def build():
        mask=None
        for name,value in sorted(equals.items()):
            part=pc.equal(table[name],value)
            mask=part if mask is None else pc.and_(mask,part)
        projected=table.select(list(columns))
        return projected.filter(mask) if mask is not None else projected
    return _reuse(table,key,build)
