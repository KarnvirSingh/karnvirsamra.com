import numpy as np, collections
def tris_of(f):
    P=f['P']; out=[]; s=0
    for L in f['strips']:
        for t in range(L-2):
            a,b,c=s+t,s+t+1,s+t+2
            out.append((a,b,c) if t%2==0 else (b,a,c))
        s+=L
    return np.array(out,dtype=np.int64).reshape(-1,3)
def keys(P,q=2e-5):
    return [tuple(x) for x in np.round(P/q).astype(np.int64)]
def segment(F):
    """split face list into bodies: explicit X markers + watertight closure"""
    bodies=[]; cur=[]; edges=collections.Counter(); nb=0
    def closed(): return nb==0
    for j,f in enumerate(F):
        if cur and (f['X']!=0 or closed()):
            bodies.append(cur); cur=[]; edges.clear(); nb=0
        cur.append(j)
        T=tris_of(f); K=keys(f['P'])
        for a,b,c in T:
            for u,v in ((a,b),(b,c),(c,a)):
                ku,kv=K[u],K[v]
                if ku==kv: continue
                e=(ku,kv) if ku<kv else (kv,ku)
                edges[e]+=1
                nb+= 1 if edges[e]%2==1 else -1
    if cur: bodies.append(cur)
    return bodies
