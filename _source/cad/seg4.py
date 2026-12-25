"""Body segmentation guided by the face IDs each part lists in Contents/DisplayLists, with exact anchors for
virtual parts (their face IDs are in the embedded Parasolid partitions)."""
import os, sys, re, pickle, collections, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from seg2 import crossings
from seg3 import fidnum
def boundary_bonus(F,c,t,j):
    if t<=j or t>=len(F): return 0.0
    ych = t>=j+2 and F[t]['ids'][2]!=F[t-1]['ids'][2]
    y0,y1=F[t-1]['ids'][2],F[t]['ids'][2]
    big = ych and abs(y1-y0)/max(abs(y0),abs(y1),1)>0.3
    idc = t>=j+2 and F[t]['ids'][0]!=F[t-1]['ids'][0]
    a,b=fidnum(F[t]),fidnum(F[t-1])
    frs = a is not None and b is not None and (a[0]!=b[0] or (a[1]<=1 and b[1]>a[1]))
    return (0.8 if ych else 0)+(0.3 if (idc and ych) else 0)+(0.2 if big else 0)+(0.5 if frs else 0)+(0.4 if c.get(t,1)==0 else 0)
IDF={}
def segment_record(rec,F,NB,FIDS,name_of,anchor,W_FID=1.0,W_ANC=6.0,W_BON=0.25,EMPTY=0.6):
    ex=[(j,f['X']) for j,f in enumerate(F) if j==0 or f['X']!=0]
    bodies={}
    for k,(j,x) in enumerate(ex):
        e=ex[k+1][0] if k+1<len(ex) else len(F); xn=ex[k+1][1] if k+1<len(ex) else NB
        if xn-x<=1: bodies[x]=list(range(j,e)); continue
        m=xn-x; n=e-j
        sets=[set(FIDS.get(name_of.get((rec,x+q),''),{}).keys()) for q in range(m)]
        S=np.zeros((m,n))
        for i in range(n):
            fid=F[j+i]['fid'].split('\n')[0].rstrip()
            w=W_FID/max(1,IDF.get(fid,1))          # generic IDs shared by many parts count for little
            for q in range(m):
                if fid in sets[q]: S[q,i]=w
                elif sets[q]: S[q,i]=-0.25            # a part with a known face list claiming a face it doesn't list
                else: S[q,i]=0.0                      # part with no face list: neutral
            a=anchor.get((rec,j+i))
            if a is not None and x<=a<xn:
                S[:,i]-=W_ANC; S[a-x,i]+=2*W_ANC
        pre=np.c_[np.zeros(m),np.cumsum(S,axis=1)]
        c=crossings(F,j,e) if n>1 else {}
        bon=[W_BON*boundary_bonus(F,c,j+i,j) for i in range(n+1)]
        NEG=-1e18; best=np.full((m,n+1),NEG); arg=np.zeros((m,n+1),int)
        best[0][1:]=pre[0][1:]; best[0][0]=NEG
        for q in range(1,m):
            for i in range(0,n+1):
                cand=best[q-1][:i+1]+(pre[q][i]-pre[q][:i+1])+np.array([bon[i0] if i0<i else -EMPTY for i0 in range(i+1)])
                a_=int(np.argmax(cand)); best[q][i]=cand[a_]; arg[q][i]=a_
        st=[0]*m; i=n
        for q in range(m-1,0,-1): i0=arg[q][i]; st[q]=i0; i=i0
        for q in range(m):
            s0=st[q]; s1=st[q+1] if q+1<m else n
            bodies[x+q]=list(range(j+s0,j+s1)) if s1>s0 else []
    return bodies
