"""Proven dense CLOCK specialization; None requests the unchanged general path.

Only a complete day grid, optionally preceded by one older boundary row, is
admitted. Every clock is checked. General late/tied/null/irregular rows retain
the original as-of implementation. No I/O or alternative format here.
"""
import numpy as np
import pyarrow as pa

def encode(c,coins,day,reasons,words,held,legacy):
    step,kind=c['step'],c['kind']
    if step not in legacy.STEPS or kind not in legacy.KINDS:return None
    if set(c['rows'])-set(coins):return None
    n=86400//step;d0=legacy.AS.day_start_us(day);ts=d0+step*legacy.US*np.arange(n,dtype=np.int64)
    prepared=[];no_prev=bool(c.get('no_prev'));previous=legacy._prev(day)
    # Validate the complete code before mutating shared dictionaries or held.
    for coin in coins:
        r=c['rows'].get(coin)
        if r is None:return None
        if any(k not in r for k in legacy.COLS):return None
        size=len(r['day']);offset=size-n
        if offset not in (0,1) or any(len(r[k])!=size for k in legacy.COLS):return None
        try:
            dd=np.asarray(r['day'],np.int64);u=np.asarray(r['as_of_us'],np.int64);kn=np.asarray(r['known_at_us'],np.int64)
            vk=np.asarray(r['value_kind'],np.int64);st=np.asarray(r['stale'])
        except (TypeError,ValueError):return None
        if not np.all(dd[offset:]==day) or not np.array_equal(u[offset:],ts) or not np.array_equal(kn[offset:],ts):return None
        if offset and (no_prev or dd[0]!=previous or u[0]>=d0 or kn[0]>d0):return None
        sl=slice(offset,None);vk=vk[sl];vb=np.asarray(r['value_bits'],object)[sl]
        vt=np.asarray(r['value_txt'],object)[sl];er=np.asarray(r['empty_reason'],object)[sl];st=st[sl]
        if kind=='NUMBER':
            if not np.isin(vk,[0,1,2]).all():return None
            valid=vk!=0
            if any(b is None for b in vb[valid]):return None
            try:
                values=np.full(n,np.nan);values[valid]=np.asarray(vb[valid].tolist(),np.uint64).view('<f8')
            except (TypeError,ValueError,OverflowError):return None
        else:
            if not np.isin(vk,[0,3,4]).all():return None
            values=None
        if not all(x is None or isinstance(x,str) for x in er):return None
        if kind=='WORD' and not all(x is None or isinstance(x,str) for x in vt):return None
        prepared.append((vk,vt,er,st,values))
    flds=legacy.FIELDS[kind]+(('k',) if c.get('exact_k') else ())
    arr={f:np.full((len(coins),n),legacy.DY.ABSENT[f],legacy.DY.DTYPE[f]) for f in flds}
    rix={s:i for i,s in enumerate(reasons)};wix={s:i for i,s in enumerate(words)}
    first=3600//step if no_prev else 0
    for ci,(vk,vt,er,st,values) in enumerate(prepared):
        if held is not None:held.append(coins[ci])
        if legacy.NO_ROW not in rix:rix[legacy.NO_ROW]=len(reasons);reasons.append(legacy.NO_ROW)
        # Arrow handles repeated strings once; preserve first-answer dictionary order.
        encoded=pa.array(er[first:],type=pa.string()).fill_null('').dictionary_encode()
        ids=encoded.indices.to_numpy(zero_copy_only=False);texts=encoded.dictionary.to_pylist()
        keys=2*ids+(st[first:]==1)
        unique,index,inverse=np.unique(keys,return_index=True,return_inverse=True)
        mapped=np.empty(len(unique),np.int64)
        for j in np.argsort(index):
            key=int(unique[j]);why=legacy.AS.reason_text(texts[key//2],key%2)
            if why not in rix:rix[why]=len(reasons);reasons.append(why)
            mapped[j]=rix[why]
        if len(reasons)>255:raise OverflowError('more than 255 reason texts in a part (255 is ABSENT)')
        arr['e'][ci,first:]=mapped[inverse];arr['a'][ci,first:]=0;arr['o'][ci,first:]=0
        if 'k' in arr:arr['k'][ci,first:]=ts[first:]
        if kind=='NUMBER':arr['v'][ci,first:]=values[first:]
        else:
            text=vt[first:].copy();text[vk[first:]==0]=None
            enc=pa.array(text,type=pa.string()).fill_null('').dictionary_encode()
            ids=enc.indices.to_numpy(zero_copy_only=False);labels=enc.dictionary.to_pylist()
            mapped=np.empty(len(labels),np.int64)
            for j,label in enumerate(labels):
                word=legacy._word_of(3,None,label)
                if word is None:mapped[j]=-1
                else:
                    if word not in wix:wix[word]=len(words);words.append(word)
                    mapped[j]=wix[word]
            if len(words)>32767:raise OverflowError('more than 32,767 words')
            arr['w'][ci,first:]=mapped[ids]
        if no_prev:
            if legacy.DY.NO_PREV not in rix:rix[legacy.DY.NO_PREV]=len(reasons);reasons.append(legacy.DY.NO_PREV)
            if len(reasons)>255:raise OverflowError('more than 255 reason texts in a part (255 is ABSENT)')
            arr['e'][ci,:first]=rix[legacy.DY.NO_PREV]
    return arr
