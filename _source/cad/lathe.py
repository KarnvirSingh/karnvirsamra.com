"""Complete partially-tessellated turned fittings (nuts, sleeves, adapters, swage tees/crosses/elbows):
each arm is rebuilt as a solid of revolution from the outer and inner envelope of the faces that are
present, with hex sections where flat faces show a hex; arms of a tee/cross share one profile."""
import os, sys, numpy as np, collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import part, BB, allf
from seg import tris_of
def faces_of(name):
    rec,idx=part[name]; F=allf['FaceTessellations/'+rec]; out=[]
    for j in BB[rec].get(idx,[]):
        f=F[j]; t=tris_of(f)
        if len(t)==0 or f['N'] is None: continue
        out.append(dict(P=f['P'].astype(float),N=f['N'].astype(float),T=t,fid=f['fid'].split('\n')[0]))
    return out
def axis_point(P,N,a):
    """least-squares point (in the plane normal to a) that the vertex normals point through"""
    a=a/np.linalg.norm(a); u=np.cross(a,[1,0,0] if abs(a[0])<0.9 else [0,1,0]); u/=np.linalg.norm(u); v=np.cross(a,u)
    p=np.c_[P@u,P@v]; m=np.c_[N@u,N@v]; w=np.linalg.norm(m,axis=1); ok=w>0.7
    p=p[ok]; m=m[ok]/w[ok,None]
    # cross(c-p, m)=0 -> c_x m_y - c_y m_x = p_x m_y - p_y m_x
    A=np.c_[m[:,1],-m[:,0]]; b=p[:,0]*m[:,1]-p[:,1]*m[:,0]
    c,res,_,_=np.linalg.lstsq(A,b,rcond=None)
    r=A@c-b; return c[0]*u+c[1]*v, float(np.sqrt(np.mean(r**2))) if len(r) else 9, int(ok.sum())

def frame(a):
    a=np.asarray(a,float); a=a/np.linalg.norm(a)
    u=np.cross(a,[0,0,1.0]) if abs(a[2])<0.9 else np.cross(a,[1.0,0,0]); u/=np.linalg.norm(u); v=np.cross(a,u)
    return a,u,v
def edge_points(f, step=0.0003):
    """vertices plus points along every triangle edge, so long faces cover every bin they span"""
    P,N,T=f['P'],f['N'],f['T']
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1); E=np.unique(E,axis=0)
    a,b=P[E[:,0]],P[E[:,1]]; L=np.linalg.norm(b-a,axis=1); n=np.maximum(1,np.ceil(L/step).astype(int))
    PP=[P];NN=[N]
    for k in np.where(n>1)[0]:
        s=np.linspace(0,1,n[k]+1)[1:-1,None]
        PP.append(a[k]+s*(b[k]-a[k])); nn=N[E[k,0]]+s*(N[E[k,1]]-N[E[k,0]]); NN.append(nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12))
    return np.vstack(PP),np.vstack(NN)
def samples(fs, arms, cap=None):
    """per arm: arrays of (t, r, theta, kind, d) where kind 0=outer curved, 1=inner curved, 2=flat (d=apothem,
    theta=flat normal angle), 3=annular plane (normal along the arm axis)."""
    out=[[] for _ in arms]
    A=[(np.asarray(o,float)/1000,)+frame(d)+(t0/1000,t1/1000) for o,d,t0,t1 in arms]
    for f in fs:
        P,N=edge_points(f); planar=np.ptp(f['N'],axis=0).max()<2e-3
        T=np.stack([(P-o)@a for o,a,u,v,t0,t1 in A])           # t along every arm
        own=np.argmax(T,axis=0) if len(A)>1 else np.zeros(len(P),int)
        for k,(o,a,u,v,t0,t1) in enumerate(A):
            m=(own==k)&(T[k]>=t0-5e-4)&(T[k]<=t1+5e-4)
            if not m.any(): continue
            Q=P[m]-o; t=Q@a; x=Q@u; y=Q@v; r=np.hypot(x,y); th=np.arctan2(y,x)
            n=N[m]; na=n@a; nx=n@u; ny=n@v
            if cap is not None:
                keep=r<cap/1000; Q,t,x,y,r,th,n,na,nx,ny=Q[keep],t[keep],x[keep],y[keep],r[keep],th[keep],n[keep],na[keep],nx[keep],ny[keep]
                if len(t)==0: continue
            if planar and abs(np.mean(na))<0.05:                 # flat parallel to the axis: a hex flat
                nn=np.array([np.mean(nx),np.mean(ny)]); nn/=np.linalg.norm(nn)
                d=float(np.mean(x*nn[0]+y*nn[1]))
                if d<=0: continue
                for ti in t: out[k].append((ti,d,np.arctan2(nn[1],nn[0]),2,d))
            elif planar and abs(np.mean(na))>0.95:               # annular face
                for ti,ri,hi in zip(t,r,th): out[k].append((ti,ri,hi,3,0))
            else:
                radial=(x*nx+y*ny)/np.maximum(r,1e-9)
                for ti,ri,hi,rd,a_ in zip(t,r,th,radial,na):
                    if abs(a_)>0.85: out[k].append((ti,ri,hi,3,0)); continue
                    out[k].append((ti,ri,hi,0 if rd>0 else 1,0))
    return [np.array(s) if len(s) else np.zeros((0,5)) for s in out]

M=24
BORE=True
def profile(S, t0, t1, h=0.0004, tube_r=None):
    """piecewise-constant outer outline (M radii) and inner radius per bin along [t0,t1]"""
    nb=max(1,int(np.ceil((t1-t0)/h))); edges=t0+np.arange(nb+1)*(t1-t0)/nb
    b=np.clip(((S[:,0]-t0)/(t1-t0)*nb).astype(int),0,nb-1) if len(S) else np.zeros(0,int)
    hexd=np.full(nb,np.nan); outr=np.full(nb,np.nan); inr=np.full(nb,np.nan)
    fl=S[:,3]==2 if len(S) else np.zeros(0,bool)
    for kind,arr,fn in ((2,hexd,np.nanmin),(0,outr,np.nanmax),(1,inr,np.nanmin)):
        m=S[:,3]==kind if len(S) else np.zeros(0,bool)
        for bi in np.unique(b[m]):
            v=S[m&(b==bi),1]; arr[bi]=fn(v)
    ann=S[:,3]==3 if len(S) else np.zeros(0,bool)
    for bi in np.unique(b[ann]):
        v=S[ann&(b==bi),1]
        outr[bi]=np.nanmax([outr[bi],v.max()]); inr[bi]=np.nanmin([inr[bi],v.min()])
    # hex phase: flat normal angles modulo 60 deg
    phase=0.0
    if fl.any():
        ang=np.mod(S[fl,2],np.pi/3); c=np.exp(1j*ang*6); phase=float(np.angle(c.mean())/6)
    # a bin is hex when a flat covers it; its corners are clipped by any curved outer radius in that bin
    def fill(arr):
        ok=~np.isnan(arr)
        if not ok.any(): return arr
        idx=np.where(ok)[0]; j=np.searchsorted(idx,np.arange(len(arr)))
        lo=idx[np.clip(j-1,0,len(idx)-1)]; hi=idx[np.clip(j,0,len(idx)-1)]
        pick=np.where(np.abs(np.arange(len(arr))-lo)<=np.abs(hi-np.arange(len(arr))),lo,hi)
        return arr[pick]
    def med3(arr):
        x=arr.copy()
        for i in range(1,len(arr)-1):
            w=arr[i-1:i+2]; w=w[~np.isnan(w)]
            if len(w)>=2 and not np.isnan(arr[i]): x[i]=np.median(w)
        return x
    hexd=med3(hexd); outr=med3(outr)
    ishex=~np.isnan(hexd)
    # spread hex coverage across tiny gaps (missing faces inside a nut)
    for _ in range(3):
        g=ishex.copy(); g[1:-1]|=ishex[:-2]&ishex[2:]; ishex=g
    known=ishex|~np.isnan(outr)
    hexd_f=fill(np.where(ishex,hexd,np.nan)) if ishex.any() else hexd
    outr_f=fill(np.where(known&~ishex,outr,np.nan)) if (known&~ishex).any() else np.full(nb,np.nan)
    # unknown bins: copy the nearest known bin's type
    kidx=np.where(known)[0]
    if len(kidx)==0: return None
    near=kidx[np.abs(np.arange(nb)[:,None]-kidx[None,:]).argmin(1)]
    ishex=ishex[near]
    th=phase+np.pi/6+np.arange(M)*2*np.pi/M
    O=np.zeros((nb,M))
    for i in range(nb):
        if ishex[i]:
            d=hexd_f[i] if not np.isnan(hexd_f[i]) else np.nanmax(hexd)
            dl=np.mod(th-phase+np.pi/6,np.pi/3)-np.pi/6
            rr=d/np.cos(dl)
            clip=outr[i] if (not np.isnan(outr[i]) and outr[i]<rr.max()-1e-4 and outr[i]>d) else np.inf
            O[i]=np.minimum(rr,clip)
        else:
            r=outr_f[i] if not np.isnan(outr_f[i]) else np.nanmax(outr)
            O[i]=r
    inr_f=fill(inr) if (~np.isnan(inr)).any() else np.full(nb,np.nan)
    if np.isnan(inr_f).all(): inr_f=np.full(nb,(tube_r or 0.45*O.min()))
    inr_f=np.minimum(inr_f,0.97*O.min(1))
    # light clean-up: median of 3 on round radii and inner radius
    for arr in (inr_f,):
        arr[1:-1]=np.median(np.stack([arr[:-2],arr[1:-1],arr[2:]]),axis=0)
    return dict(edges=edges,O=O,inr=inr_f,th=th,ishex=ishex)
def segments(pr, tol=0.0005):
    E,O,I,H=pr['edges'],pr['O'],pr['inr'],pr['ishex']; segs=[]; s=0
    for i in range(1,len(O)+1):
        if i==len(O) or np.abs(O[i]-O[s]).max()>tol or abs(I[i]-I[s])>tol or H[i]!=H[s]:
            segs.append((E[s],E[i],O[s:i].mean(0) if not H[s] else O[s],I[s:i].mean(),H[s])); s=i
    # drop slivers shorter than 0.3 mm by merging into the longer neighbour
    out=[]
    for sg in segs:
        if out and sg[1]-sg[0]<0.0003: p=out[-1]; out[-1]=(p[0],sg[1],p[2],p[3],p[4]); continue
        out.append(sg)
    return out
def mesh_arm(o,a,pr,cap0=True,cap1=True):
    a,u,v=frame(a); o=np.asarray(o,float)/1000; th=pr['th']; cs=np.c_[np.cos(th),np.sin(th)]
    dirs=np.outer(cs[:,0],u)+np.outer(cs[:,1],v)
    V=[];N=[];T=[]
    def add(vs,ns,ts):
        base=sum(len(x) for x in V); V.append(vs); N.append(ns); T.append(np.asarray(ts,np.int64)+base)
    def ring(t,R): return o+t*a+R[:,None]*dirs
    segs=segments(pr)
    for k,(ts,te,R,ri,hx) in enumerate(segs):
        r0=ring(ts,R); r1=ring(te,R)
        if hx:   # flat-shaded sectors
            vs=[];ns=[];tt=[]
            for i in range(M):
                j=(i+1)%M; q=[r0[i],r0[j],r1[j],r1[i]]
                n=np.cross(r0[j]-r0[i],a); n/=max(np.linalg.norm(n),1e-12)
                if np.dot(n,(r0[i]+r0[j])/2-(o+ts*a))<0: n=-n
                b=len(vs); vs+=q; ns+=[n]*4; tt+=[(b,b+1,b+2),(b,b+2,b+3)]
            add(np.array(vs),np.array(ns),tt)
        else:
            vs=np.vstack([r0,r1]); ns=np.vstack([dirs,dirs]); tt=[]
            for i in range(M):
                j=(i+1)%M; tt+=[(i,j,M+j),(i,M+j,M+i)]
            add(vs,ns,tt)
        # inner bore (only near open ends; deeper inside it is hidden by the tube or the mating part)
        if BORE and (k==0 or k==len(segs)-1):
          c0=o+ts*a+ri*dirs; c1=o+te*a+ri*dirs; tt=[]
          for i in range(M):
            j=(i+1)%M; tt+=[(i,M+j,j),(i,M+i,M+j)]
          add(np.vstack([c0,c1]),-np.vstack([dirs,dirs]),tt)
        # step to the next segment (outer and inner), as flat rings
        if k+1<len(segs):
            R2,ri2=segs[k+1][2],segs[k+1][3]
            for (Ra,Rb) in ((R,R2),):
                if np.abs(Ra-Rb).max()>1e-5:
                    p=ring(te,Ra); q=ring(te,Rb); s=1.0 if Rb.mean()<Ra.mean() else -1.0
                    vs=np.vstack([p,q]); ns=np.tile(a*s,(2*M,1)); tt=[]
                    for i in range(M):
                        j=(i+1)%M; tt+=[(i,j,M+j),(i,M+j,M+i)] if s<0 else [(i,M+j,j),(i,M+i,M+j)]
                    add(vs,ns,tt)
            if False and abs(ri-ri2)>1e-5:
                p=o+te*a+ri*dirs; q=o+te*a+ri2*dirs; s=1.0 if ri2>ri else -1.0
                vs=np.vstack([p,q]); ns=np.tile(a*s,(2*M,1)); tt=[]
                for i in range(M):
                    j=(i+1)%M; tt+=[(i,j,M+j),(i,M+j,M+i)] if s<0 else [(i,M+j,j),(i,M+i,M+j)]
                add(vs,ns,tt)
    # end caps
    for end,(t,R,ri,want) in enumerate(((segs[0][0],segs[0][2],segs[0][3],cap0),(segs[-1][1],segs[-1][2],segs[-1][3],cap1))):
        if not want: continue
        s=-1.0 if end==0 else 1.0
        p=ring(t,R); q=o+t*a+ri*dirs; vs=np.vstack([p,q]); ns=np.tile(a*s,(2*M,1)); tt=[]
        for i in range(M):
            j=(i+1)%M; tt+=[(i,j,M+j),(i,M+j,M+i)] if s<0 else [(i,M+j,j),(i,M+i,M+j)]
        add(vs,ns,tt)
    Vv=np.vstack(V); Nn=np.vstack(N); Tt=np.vstack(T)
    # make every triangle face along its normal
    g=np.cross(Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]]); flip=(g*Nn[Tt].sum(1)).sum(1)<0
    Tt[flip]=Tt[flip][:,[0,2,1]]
    return Vv,Nn,Tt

def auto_axis(fs):
    Pall=np.vstack([f['P'] for f in fs]); ext=np.ptp(Pall,axis=0)
    curved=[f for f in fs if np.ptp(f['N'],axis=0).max()>=2e-3]
    P=np.vstack([f['P'] for f in curved]) if curved else np.zeros((0,3)); N=np.vstack([f['N'] for f in curved]) if curved else np.zeros((0,3))
    best=None
    for k,a in enumerate(np.eye(3)):
        e1,e2=ext[(k+1)%3],ext[(k+2)%3]; r=max(e1,e2)/max(min(e1,e2),1e-9)
        shape=min(abs(r-1),abs(r-1.1547))                      # round or hex cross-section
        rms=9.0
        if len(P)>=20:
            c,rms,n=axis_point(P,N,a)
            if n<20: rms=9.0
        _,u_,v_=frame(a); dirs=set()
        for f in fs:
            n=np.mean(f['N'],axis=0)
            if np.ptp(f['N'],axis=0).max()<2e-3 and abs(n@a)<0.05:
                dirs.add(int(round(np.degrees(np.arctan2(n@v_,n@u_))/5))%72)
        hexy=any(min(abs((d1-d2)*5)%360,360-abs((d1-d2)*5)%360) in (60,120) for d1 in dirs for d2 in dirs)
        flats=len(dirs) if hexy else 0                             # hex flats sit 60/120 deg apart; opposite end faces don't count
        score=shape-0.03*min(flats,6)
        if best is None or score<best[0]: best=(score,k,a)
    _,k,a=best
    c0=(Pall.min(0)+Pall.max(0))/2; c0=c0-np.dot(c0,a)*a
    c=c0
    if len(P)>=20:
        cf,rms,n=axis_point(P,N,a)
        if n>=20 and rms<1e-3 and np.linalg.norm(cf-c0)<3e-3: c=cf
    t=Pall@a
    return c, a, float(t.min()), float(t.max()), 0.0
# multi-arm fittings (local mm): centre, arm directions, arm length
SW={'RLT-009-514 Swage Union Tee 0.75in':((39.9,0,0),[(1,0,0),(-1,0,0),(0,0,-1)],39.9,(14.4,14.4,14.4)),
    'RLT-009-515 Swage Union Cross 0.75in':((39.9,0,0),[(1,0,0),(-1,0,0),(0,0,-1),(0,0,1)],39.9,(14.4,14.4,14.4)),
    'RLT-011-510 Swage Union Tee 0.5in':((36.05,0,0),[(1,0,0),(-1,0,0),(0,0,-1)],36.05,(11.2,11.2,11.2)),
    'RLT-011-519 Swage Union Cross 0.5in':((36.05,0,0),[(1,0,0),(-1,0,0),(0,0,-1),(0,0,1)],36.05,(11.2,11.2,11.2)),
    'RLT-011-520 Swage Elbow 0.5in':((36.05,0,0),[(-1,0,0),(0,0,-1)],36.05,(11.2,11.2,11.2)),
    'RLT-010-504 AN Tee 0.75in':((0,0,0),[(1,0,0),(-1,0,0),(0,1,0)],42.2,(13.5,13.5,13.5))}
def box(C,h):
    C=np.asarray(C,float)/1000; h=np.asarray(h,float)/1000; V=[];N=[];T=[]
    for ax in range(3):
        for s in (-1,1):
            n=np.zeros(3); n[ax]=s; u=np.zeros(3); u[(ax+1)%3]=h[(ax+1)%3]; v=np.zeros(3); v[(ax+2)%3]=h[(ax+2)%3]
            c=C+n*h[ax]; q=[c-u-v,c+u-v,c+u+v,c-u+v]; b=len(V); V+=q; N+=[n]*4
            T+=[(b,b+1,b+2),(b,b+2,b+3)] if s>0 else [(b,b+2,b+1),(b,b+3,b+2)]
    V=np.array(V); N=np.array(N); T=np.array(T)
    g=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); flip=(g*N[T].sum(1)).sum(1)<0; T[flip]=T[flip][:,[0,2,1]]
    return V,N,T
def rebuild(name):
    fs=faces_of(name)
    if not fs: return None
    parts=[]
    if name in SW:
        C,dirs,L,h=SW[name]; hb=min(h)
        arms=[(C,d,0.0,L) for d in dirs]
        S=samples(fs,arms); allS=np.vstack([s for s in S if len(s)])
        allS=allS[allS[:,0]>=hb/1000+3e-4]                    # the body block covers the middle
        pr=profile(allS,hb/1000,L/1000)
        if pr is None: return None
        parts.append(box(C,h))
        for d in dirs: parts.append(mesh_arm(C,d,pr,cap0=False,cap1=True))
    else:
        c,a,t0,t1,rms=auto_axis(fs)
        S=samples(fs,[(c*1000,a,t0*1000,t1*1000)])[0]
        pr=profile(S,t0,t1)
        if pr is None: return None
        parts.append(mesh_arm(c*1000,a,pr))
    V=[];N=[];T=[];off=0
    for v,n,t in parts: V.append(v); N.append(n); T.append(t+off); off+=len(v)
    return np.vstack(V).astype(np.float32),np.vstack(N).astype(np.float32),np.vstack(T).astype(np.uint32)
