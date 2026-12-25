import numpy as np, collections
def keyset(P,q=1e-5):
    return set(map(tuple,np.round(P/q).astype(np.int64)))
def crossings(F,s,e,q=1e-5):
    """weighted crossing count c[t] for split between t-1 and t, t in (s,e)"""
    owner=collections.defaultdict(list)
    for j in range(s,e):
        for k in keyset(F[j]['P'],q): owner[k].append(j)
    diff=np.zeros(e-s+2)
    for k,js in owner.items():
        if len(js)<2: continue
        lo,hi=min(js),max(js)
        diff[lo-s+1]+=1; diff[hi-s+1]-=1
    c=np.cumsum(diff)  # c[t-s] = number of keys spanning across split at t
    return {t:c[t-s] for t in range(s+1,e)}
