"""Stable numeric-key grouping: one sort, no whole-table scan per group."""
import numpy as np

def signed_group_sums(keys,values):
    """Separate positive/negative sums, preserving within-group summation order.

    This replaces repeated scans, not numerical accumulation with a cumulative
    sum. In particular it preserves NumPy's pairwise sum on each original group.
    """
    keys=np.asarray(keys);values=np.asarray(values)
    if len(keys)!=len(values):raise ValueError('group keys and values differ')
    labels=[];positive=[];negative=[]
    for (key,),ix in grouped_indices(keys):
        v=values[ix];labels.append(key)
        positive.append(v[v>0].sum());negative.append(-v[v<0].sum())
    return np.asarray(labels,dtype=keys.dtype),np.asarray(positive),np.asarray(negative)

def unique_pairs(a,b):
    """Lexicographic integer pair dictionary/inverse, without structured sorting."""
    a=np.asarray(a);b=np.asarray(b)
    if a.ndim!=1 or b.ndim!=1 or len(a)!=len(b):raise ValueError('pair keys differ in shape')
    if a.dtype.kind not in 'iu' or b.dtype.kind not in 'iu':raise ValueError('integer pair keys required')
    if not len(a):return np.empty((0,2),dtype=np.result_type(a,b)),np.empty(0,np.int64)
    order=np.lexsort((b,a));aa=a[order];bb=b[order]
    first=np.r_[True,(aa[1:]!=aa[:-1])|(bb[1:]!=bb[:-1])]
    inverse=np.empty(len(a),np.int64);inverse[order]=np.cumsum(first)-1
    return np.column_stack((aa[first],bb[first])),inverse

def grouped_indices(*keys,mask=None):
    if not keys:raise ValueError('at least one grouping key required')
    keys=[np.asarray(k) for k in keys];n=len(keys[0])
    if any(len(k)!=n for k in keys):raise ValueError('grouping keys differ in length')
    indices=np.arange(n,dtype=np.int64) if mask is None else np.flatnonzero(mask)
    if not len(indices):return
    order=np.lexsort(tuple(k[indices] for k in reversed(keys)))
    indices=indices[order]
    changes=np.zeros(max(0,len(indices)-1),bool)
    for key in keys:changes |= key[indices[1:]]!=key[indices[:-1]]
    boundaries=np.r_[0,np.flatnonzero(changes)+1,len(indices)]
    for a,z in zip(boundaries[:-1],boundaries[1:]):
        yield tuple(k[indices[a]] for k in keys),indices[a:z]
