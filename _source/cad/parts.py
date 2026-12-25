import os, sys, numpy as np, json, re, collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import *
from export import category
from seg import tris_of
TUBES=pickle.load(open('work/tubes.pkl','rb'))                 # embedded tube parts, from their B-rep
TUBES.update(pickle.load(open('work/extlines.pkl','rb')))     # separately-saved tube parts, from their paths
FITS=pickle.load(open('work/fitlathe.pkl','rb')) if os.path.exists('work/fitlathe.pkl') else {}   # turned fittings, completed
def face_mesh(name):
    if name in TUBES: return TUBES[name]               # rebuilt from the embedded B-rep: complete tube
    if name in FITS: return FITS[name]
    rec,idx=part[name]; F=allf['FaceTessellations/'+rec]
    P_all=[];N_all=[];T_all=[];off=0
    for j in BB[rec].get(idx,[]):
        f=F[j]; t=tris_of(f)
        if len(t)==0: continue
        P=f['P'].astype(np.float64); Nn=f['N'] if f['N'] is not None else np.zeros_like(P)
        g=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); vn=Nn[t].sum(1)
        flip=(g*vn).sum(1)<0; t=t.copy(); t[flip]=t[flip][:,[1,0,2]]
        key=np.c_[np.round(P/1e-6),np.round(Nn*1e3)].astype(np.int64)
        u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
        inv=inv.reshape(-1); t2=inv[t]
        ok=(t2[:,0]!=t2[:,1])&(t2[:,1]!=t2[:,2])&(t2[:,0]!=t2[:,2]); t2=t2[ok]
        if len(t2)==0: continue
        P_all.append(P[ix]); N_all.append(Nn[ix]); T_all.append(t2+off); off+=len(ix)
    if not P_all: return None
    return np.vstack(P_all).astype(np.float32),np.vstack(N_all).astype(np.float32),np.vstack(T_all).astype(np.uint32)
if __name__=='__main__':
    I=instances()
    used=collections.OrderedDict(); ninst=collections.Counter()
    AV_KEEP=re.compile(r'Cover|Frame_Inner|Side_Bar|Bottom_Ring|Retaining|End_Vanity|General_Bottom')
    for it in I:
        if it['fast']: continue
        if it['top'].startswith('RLT-013') and not AV_KEEP.search(it['name']): continue
        used.setdefault(it['name'],it['top']); ninst[it['name']]+=1
    man=[]; blob=bytearray()
    for nm,top in used.items():
        m=face_mesh(nm)
        if m is None: continue
        P,N,T=m; d=float(np.linalg.norm(P.max(0)-P.min(0)))
        if d<0.012: continue
        cat=category(top,nm)
        big=d>0.3 and cat in ('tank','frame','copv','thrust','tank_in')
        target=int(np.clip(3000*d,300,3000)) if big else int(np.clip(3000*d/np.sqrt(ninst[nm]),60,2000))
        mode='lock' if big else 'free'
        if cat in ('line','hose'): target=len(T); mode='keep'                     # tubes stay exactly as modelled
        elif nm in FITS: target=len(T); mode='keep'                               # completed fittings are already lean
        elif cat in ('fitting','valve'): mode='fine'                              # fittings: tight error
        ent=dict(name=nm,cat=cat,diag=d,nv=len(P),nt=len(T),target=target,lock=bool(big),mode=mode,ninst=ninst[nm],off=len(blob))
        blob+=P.tobytes()+N.tobytes()+T.tobytes()
        man.append(ent)
    open('work/parts.bin','wb').write(blob)
    json.dump(man,open('work/parts.json','w'))
    print(len(man),'parts', sum(e['nt'] for e in man),'tris total unique')
