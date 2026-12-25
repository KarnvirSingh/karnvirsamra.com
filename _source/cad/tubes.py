"""Rebuild swept tubes (straight runs and bends) from the analytic geometry of a virtual part."""
import numpy as np
def _perp(n):
    a=np.array([1.0,0,0]) if abs(n[0])<0.9 else np.array([0,1.0,0])
    u=np.cross(n,a); u/=np.linalg.norm(u); return u,np.cross(n,u)
def ring(c,n,r,seg=40,u=None):
    if u is None: u,w=_perp(n)
    else: w=np.cross(n,u)
    t=np.linspace(0,2*np.pi,seg,endpoint=False)
    return c+r*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w), (np.cos(t)[:,None]*u+np.sin(t)[:,None]*w)
def build(g,seg=24,tol=2e-5):
    C=g['circle']
    if not C: return None
    radii=sorted(set(round(c[2],6) for c in C))
    ro=max(radii); ri=min(r for r in radii) if len(radii)>1 else None
    outer=[(np.array(c[0]),np.array(c[1])/np.linalg.norm(c[1])) for c in C if abs(c[2]-ro)<1e-6]
    # dedupe circles by centre
    uniq=[]
    for c,n in outer:
        if not any(np.linalg.norm(c-u[0])<tol for u in uniq): uniq.append((c,n))
    outer=uniq
    segs=[]   # ('line',i,j) or ('arc',i,j,torus)
    used=set()
    # straight runs: two circles on a common axis along their normals
    cyls=[(np.array(p),np.array(a)/np.linalg.norm(a),r) for p,a,r in g['cyl'] if abs(r-ro)<1e-6]
    for p,a,r in cyls:
        on=[]
        for k,(c,n) in enumerate(outer):
            d=c-p; dist=np.linalg.norm(d-np.dot(d,a)*a)
            if dist<5e-4 and abs(abs(np.dot(n,a))-1)<1e-3: on.append((np.dot(d,a),k))
        on.sort()
        for (t0,i),(t1,j) in zip(on,on[1:]):
            key=('line',min(i,j),max(i,j))
            if t1-t0>1e-6 and key not in used: used.add(key); segs.append(key)
    tori=[(np.array(c),np.array(a)/np.linalg.norm(a),R,r) for c,a,R,r in g['torus'] if abs(r-ro)<1e-6]
    for tc,ta,R,r in tori:
        on=[]
        for k,(c,n) in enumerate(outer):
            d=c-tc; dl=np.linalg.norm(d)
            if abs(np.dot(d,ta))<5e-4 and abs(dl-R)<5e-4 and abs(np.dot(n,d/dl))<2e-2 and abs(np.dot(n,ta))<2e-2: on.append(k)
        if len(on)>=2:
            i,j=on[0],on[1]; key=('arc',min(i,j),max(i,j))
            if key not in [s[:3] for s in segs]: segs.append(key+((tc,ta,R),))
    # remove straight runs that duplicate a bend's endpoints (a straight chord across a bend)
    arcs={s[1:3] for s in segs if s[0]=='arc'}
    segs=[s for s in segs if not (s[0]=='line' and s[1:3] in arcs)]
    deg=np.zeros(len(outer),int)
    for s in segs: deg[s[1]]+=1; deg[s[2]]+=1
    # tubes whose bend surface didn't parse: join loose ends that face each other with a smooth curve
    def outdir(k):
        for s in segs:
            if k in s[1:3] and s[0]=='line':
                o=outer[s[2] if s[1]==k else s[1]][0]; d=outer[k][0]-o; return d/np.linalg.norm(d)
        return None
    loose=[k for k in range(len(outer)) if deg[k]==1]
    extra=[]
    for a in loose:
        for b in loose:
            if b<=a or deg[a]!=1 or deg[b]!=1: continue
            da,db=outdir(a),outdir(b)
            if da is None or db is None: continue
            d=outer[b][0]-outer[a][0]; L=np.linalg.norm(d)
            if L<0.3 and np.dot(d/L,da)>0.3 and np.dot(-d/L,db)>0.3:
                extra.append(('curve',a,b,(da,db))); deg[a]+=1; deg[b]+=1
    segs+=extra
    lead={}
    for s in segs:
        if s[0]=='line':
            for k,o in ((s[1],s[2]),(s[2],s[1])):
                d=outer[k][0]-outer[o][0]; lead[k]=d/np.linalg.norm(d)
    V=[];N=[];T=[]
    def add_tube(rings, norms, inward=False):
        base=sum(len(v) for v in V); m=len(rings[0])
        for R_,N_ in zip(rings,norms): V.append(R_); N.append(-N_ if inward else N_)
        for a in range(len(rings)-1):
            for k in range(m):
                p=base+a*m+k; q=base+a*m+(k+1)%m; p2=p+m; q2=q+m
                T.extend([(p,q,q2),(p,q2,p2)] if not inward else [(p,q2,q),(p,p2,q2)])
    for r in ([ro] if ri is None else [ro,ri]):
        inward=(r!=ro)
        for s in segs:
            ci,ni=outer[s[1]]; cj,nj=outer[s[2]]
            if s[0]=='line':
                a=cj-ci; a/=np.linalg.norm(a); u,_=_perp(a)
                r0,n0=ring(ci,a,r,seg,u); r1,n1=ring(cj,a,r,seg,u)
                add_tube([r0,r1],[n0,n1],inward)
            elif s[0]=='curve':
                da,db=s[3]; P0,P1=ci,cj; L=np.linalg.norm(P1-P0); m0=da*L; m1=-db*L
                rings=[];norms=[];u=None
                for t in np.linspace(0,1,17):
                    h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
                    p=h00*P0+h10*m0+h01*P1+h11*m1
                    dp=(6*t**2-6*t)*P0+(3*t**2-4*t+1)*m0+(-6*t**2+6*t)*P1+(3*t**2-2*t)*m1; dp/=np.linalg.norm(dp)
                    if u is None: u,_=_perp(dp)
                    u=u-np.dot(u,dp)*dp; u/=np.linalg.norm(u)
                    rr,nn=ring(p,dp,r,seg,u); rings.append(rr); norms.append(nn)
                add_tube(rings,norms,inward)
            else:
                tc,ta,R=s[3]
                d0=(ci-tc)/np.linalg.norm(ci-tc); d1=(cj-tc)/np.linalg.norm(cj-tc)
                w=np.cross(ta,d0); ang=np.arctan2(np.dot(d1,w),np.dot(d1,d0))   # signed angle, shorter way
                # pick the way round that leaves circle i in the direction the tube was already going
                dirn=lead.get(s[1])
                if dirn is None and lead.get(s[2]) is not None:
                    # judge from the far end instead: arriving at j, the tube must be heading into j's straight run
                    e1=np.cos(ang)*d0+np.sin(ang)*w; t_end=np.cross(ta,e1)*np.sign(ang)
                    if np.dot(t_end,-lead[s[2]])<0: ang=ang-2*np.pi*np.sign(ang)
                elif dirn is not None and np.sign(np.dot(w,dirn))!=np.sign(ang):
                    ang=ang-2*np.pi*np.sign(ang)
                steps=max(4,int(abs(ang)/np.radians(10)))
                rings=[];norms=[]
                for t in np.linspace(0,ang,steps+1):
                    dc=np.cos(t)*d0+np.sin(t)*w; cc=tc+R*dc
                    tang=np.cross(ta,dc)*np.sign(ang) if ang!=0 else np.cross(ta,dc)
                    rr,nn=ring(cc,tang/np.linalg.norm(tang),r,seg,dc); rings.append(rr); norms.append(nn)
                add_tube(rings,norms,inward)
    # end caps: annulus at circles used by one segment
    if ri is not None:
        for k in np.where(deg==1)[0]:
            c,n=outer[k]
            # outward = away from the segment that uses this circle
            s=[s for s in segs if k in s[1:3]][0]; other=outer[s[2] if s[1]==k else s[1]][0]
            if s[0]=='arc':
                tc=s[3][0]; dc=(c-tc)/np.linalg.norm(c-tc); out=np.cross(s[3][1],dc)
                if np.dot(out,c-other)<0: out=-out
            else:
                out=(c-other)/np.linalg.norm(c-other)
            u,_=_perp(out); ro_,_=ring(c,out,ro,seg,u); ri_,_=ring(c,out,ri,seg,u)
            base=sum(len(v) for v in V); V.append(ro_); V.append(ri_); N.append(np.tile(out,(seg,1))); N.append(np.tile(out,(seg,1)))
            for q in range(seg):
                a0=base+q; a1=base+(q+1)%seg; b0=base+seg+q; b1=base+seg+(q+1)%seg
                T.extend([(a0,a1,b1),(a0,b1,b0)])
    if not V: return None
    return np.vstack(V),np.vstack(N),np.array(T),dict(segments=len(segs),ends=int((deg==1).sum()),ro=ro,ri=ri)
