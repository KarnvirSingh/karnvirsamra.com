"""Centre-line paths of the tube parts that are saved as separate files (the assembly only keeps some of
their faces). Lengths and bends come from the faces that are there, the part's face-ID list (how many sweep
segments it has), the sketch origin, and the AN nut + sleeve pairs at the far ends."""
import numpy as np
R3=0.0762                                   # every bend in these lines is a 3 in radius
def S(a,b): return ('line',np.array(a,float)/1000,np.array(b,float)/1000)
def A(p0,d0,centre): return ('arc',np.array(p0,float)/1000,np.array(d0,float),np.array(centre,float)/1000)
OD={'3/4':(0.009525,0.00828),'1/4':(0.003175,0.002667)}
KNOWN={
 'RLT-009-701':('3/4',[S((0,0,0),(35.6,0,0))]),
 'RLT-009-702':('3/4',[S((0,0,0),(49.3,0,0))]),
 'RLT-009-703':('3/4',[S((-39.9,0,0),(-39.9,0,177.8)),A((-39.9,0,177.8),(0,0,1),(-39.9,76.2,177.8)),S((-39.9,152.4,177.8),(-39.9,152.4,152.4))]),
 'RLT-009-705':('3/4',[S((0,0,0),(12.7,0,0)),A((12.7,0,0),(1,0,0),(12.7,0,-76.2)),S((88.9,0,-76.2),(88.9,0,-88.9))]),
 'RLT-010-701':('3/4',[S((-39.9,0,0),(-39.9,0,25.4))]),
 'RLT-010-705':('3/4',[S((0.3,0,8.1),(0.3,0,29.1)),A((0.3,0,29.1),(0,0,1),(0.3,76.2,29.1)),S((0.3,76.2,105.3),(0.3,391.3,105.3))]),
 'RLT-010-706':('3/4',[S((0,0,0),(0,0,25.4)),A((0,0,25.4),(0,0,1),(76.2,0,25.4)),S((76.2,0,101.6),(101.6,0,101.6))]),
 'RLT-010-707':('1/4',[S((0,0,0),(0,0,38.1))]),
 'RLT-010-708':('3/4',[S((0,0,0),(0,0,25.4))]),
 'RLT-010-709':('3/4',[S((-39.7,0,0),(-39.7,0,38.1))]),
 # far straight runs into the central LOX union tee; ends 39.8 mm from the tee centre like 009-702 on the other side
 'RLT-009-704':('3/4',[S((-143.9,106.3,-49.3),(-143.9,106.3,-62.0)),A((-143.9,106.3,-62.0),(0,0,-1),(-72.1,131.7,-62.0)),S((-72.1,131.7,-138.2),(99.1,192.3,-138.2))]),
 # starts at the fuel-top union tee's run port (sketch origin), 6 in across, bends down into the tee below
 'RLT-010-703':('3/4',[S((0,0,0),(0,0,152.4)),A((0,0,152.4),(0,0,1),(-76.2,0,152.4)),S((-76.2,0,228.6),(-88.9,0,228.6))]),
 # up the vehicle axis, bends toward the fuel-top union cross and enters it at the same depth as its other tubes
 'RLT-010-704':('3/4',[S((0,0,0),(0,0,50.8)),A((0,0,50.8),(0,0,1),(59.9,-47.2,50.8)),S((59.9,-47.2,127.0),(64.3,-50.7,127.0))]),
}
def sample(path, step_deg=7.5):
    """points and unit tangents along the path; arcs sampled every step_deg"""
    P=[];D=[]
    for seg in path:
        if seg[0]=='line':
            a,b=seg[1],seg[2]; d=(b-a)/np.linalg.norm(b-a)
            for p in (a,b):
                if P and np.linalg.norm(P[-1]-p)<1e-6: continue
                P.append(p); D.append(d)
        else:
            p0,d0,c=seg[1],seg[2]/np.linalg.norm(seg[2]),seg[3]
            r=p0-c; R=np.linalg.norm(r); ax=np.cross(r,d0); ax/=np.linalg.norm(ax)
            # sweep until the end point given by the next segment (or by 'ang' if present)
            ang=seg[4] if len(seg)>4 else None
            if ang is None:
                raise ValueError('arc needs an angle')
            n=max(2,int(np.ceil(np.degrees(ang)/step_deg)))
            for t in np.linspace(0,ang,n+1):
                rr=r*np.cos(t)+np.cross(ax,r)*np.sin(t)+ax*np.dot(ax,r)*(1-np.cos(t))
                dd=d0*np.cos(t)+np.cross(ax,d0)*np.sin(t)
                p=c+rr
                if P and np.linalg.norm(P[-1]-p)<1e-6: D[-1]=dd; continue
                P.append(p); D.append(dd)
    return np.array(P),np.array(D)
def close_arcs(path):
    """fill in each arc's sweep angle from the start of the segment that follows it"""
    out=[]
    for i,seg in enumerate(path):
        if seg[0]=='arc' and len(seg)==4:
            p0,d0,c=seg[1],seg[2]/np.linalg.norm(seg[2]),seg[3]
            nxt=path[i+1][1]
            r0=p0-c; r1=nxt-c
            ang=np.arctan2(np.dot(np.cross(r0,r1),np.cross(r0,d0)/np.linalg.norm(np.cross(r0,d0))),np.dot(r0,r1))
            if ang<=1e-6: ang+=2*np.pi
            seg=seg+(ang,)
        out.append(seg)
    return out
def ring(c,d,r,u,m):
    v=np.cross(d,u); t=np.linspace(0,2*np.pi,m,endpoint=False)
    nn=np.outer(np.cos(t),u)+np.outer(np.sin(t),v)
    return c+r*nn, nn
def sweep(path, ro, ri, m=24):
    P,D=sample(close_arcs(path))
    u=np.cross(D[0],[0,0,1.0]);
    if np.linalg.norm(u)<1e-3: u=np.cross(D[0],[0,1.0,0])
    u/=np.linalg.norm(u); U=[]
    for d in D:
        u=u-np.dot(u,d)*d; u/=np.linalg.norm(u); U.append(u.copy())
    V=[];N=[];T=[]
    def add(v,n,t):
        b=sum(len(x) for x in V); V.append(v); N.append(n); T.append(np.asarray(t)+b)
    for r,sgn in ((ro,1),(ri,-1)):
        RV=[];RN=[]
        for p,d,u in zip(P,D,U):
            rv,rn=ring(p,d,r,u,m); RV.append(rv); RN.append(rn*sgn)
        tt=[]
        for a in range(len(P)-1):
            for k in range(m):
                p=a*m+k; q=a*m+(k+1)%m
                tt += [(p,q,q+m),(p,q+m,p+m)] if sgn>0 else [(p,q+m,q),(p,p+m,q+m)]
        add(np.vstack(RV),np.vstack(RN),tt)
    for end,(p,d,u) in enumerate(((P[0],D[0],U[0]),(P[-1],D[-1],U[-1]))):
        out=-d if end==0 else d
        vo,_=ring(p,d,ro,u,m); vi,_=ring(p,d,ri,u,m)
        v=np.vstack([vo,vi]); n=np.tile(out,(2*m,1)); tt=[]
        for k in range(m):
            a,b=k,(k+1)%m
            q=[(a,b,m+b),(a,m+b,m+a)]
            if end==0: q=[(x,z,y) for x,y,z in q]
            tt+=q
        # orient caps so their faces point along 'out'
        g=np.cross(v[tt[0][1]]-v[tt[0][0]],v[tt[0][2]]-v[tt[0][0]])
        if np.dot(g,out)<0: tt=[(x,z,y) for x,y,z in tt]
        add(v,n,tt)
    return np.vstack(V).astype('float32'),np.vstack(N).astype('float32'),np.vstack(T).astype('uint32')
