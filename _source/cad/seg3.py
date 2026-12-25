import numpy as np, re
from seg2 import crossings
def fidnum(f):
    m=re.match(r'moSimpleSurfIdRep_c,(\d+),(\d+)',f.get('fid',''))
    return (int(m.group(1)),int(m.group(2))) if m else None
def segment_record(F,NB):
    ex=[(j,f['X']) for j,f in enumerate(F) if j==0 or f['X']!=0]
    starts={}  # body index -> first face
    for k,(j,x) in enumerate(ex):
        e=ex[k+1][0] if k+1<len(ex) else len(F); xn=ex[k+1][1] if k+1<len(ex) else NB
        starts[x]=j; need=xn-x-1
        if need<=0 or e-j<2: continue
        c=crossings(F,j,e)
        sc=[]
        for t in range(j+1,e):
            ych = t>=j+2 and F[t]['ids'][2]!=F[t-1]['ids'][2]
            a,b=fidnum(F[t]),fidnum(F[t-1])
            frs = a is not None and b is not None and (a[0]!=b[0] or (a[1]<=1 and b[1]>a[1]))
            z = c[t]==0
            y0,y1=F[t-1]['ids'][2],F[t]['ids'][2]
            big = ych and abs(y1-y0)/max(abs(y0),abs(y1),1) > 0.3
            idc = t>=j+2 and F[t]['ids'][0]!=F[t-1]['ids'][0]
            s = (10 if ych else 0) + (4 if (idc and ych) else 0) + (3 if big else 0) + (6 if frs else 0) + (3 if z else 0) - min(c[t],50)*0.05
            sc.append((s,t))
        sc.sort(reverse=True)
        pick=sorted(t for s,t in sc[:need] if s>=6)
        for i,t in enumerate(pick): starts[x+1+i]=t
        for i in range(len(pick),need): starts[x+1+i]=e  # assume trailing bodies empty
    order=sorted(starts.items(), key=lambda kv: (kv[1],kv[0]))
    bodies={}
    for i,(bi,j) in enumerate(order):
        e=order[i+1][1] if i+1<len(order) else len(F)
        bodies[bi]=list(range(j,e))
    return bodies
