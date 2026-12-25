"""Pull analytic geometry (circles, cylinders, tori, planes) out of a Parasolid binary partition by pattern:
big-endian doubles, a unit vector, and the fields around it."""
import os, zlib, struct, numpy as np, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vcomp import records
def partition(vc_bytes):
    R=dict(records(vc_bytes)); p=R.get('Contents/Config-0-Partition')
    if p is None: return None
    return zlib.decompressobj().decompress(p[p.find(b'x\x01'):])
def doubles(pb):
    n=len(pb); b=np.frombuffer(pb,np.uint8)
    # big-endian double at every byte offset
    idx=np.arange(n-7)[:,None]+np.arange(8)[None,::-1]
    D=b[idx].copy().view('<f8').ravel()
    return D
def scan(pb):
    D=doubles(pb); n=len(D)
    with np.errstate(all='ignore'):
        fin=np.isfinite(D)&(np.abs(D)<1e3)
        a=D[:-16]; b2=D[8:-8]; c=D[16:]
        nn=a*a+b2*b2+c*c
        unit=np.zeros(n,bool); unit[:-16]=fin[:-16]&fin[8:-8]&fin[16:]&(np.abs(nn-1)<1e-9)
    U=set(np.where(unit)[0].tolist())
    g=lambda o,k=1: D[o:o+8*k:8]
    out={'circle':[],'cyl':[],'torus':[],'plane':[]}
    for o in sorted(U):
        if o<24: continue
        P=g(o-24,3); A=g(o,3)
        if not np.all(np.isfinite(P)) or np.abs(P).max()>50: continue
        if (o+24) in U and o+48<n and 1e-5<D[o+48]<5:                       # centre, normal, x_axis, radius
            out['circle'].append((P,A,float(D[o+48])))
        elif (o+32) in U and 1e-5<D[o+24]<5:                                 # pvec, axis, radius, x_axis
            out['cyl'].append((P,A,float(D[o+24])))
        elif (o+40) in U and 1e-5<D[o+24]<50 and 1e-5<D[o+32]<5:             # centre, axis, major, minor, x_axis
            out['torus'].append((P,A,float(D[o+24]),float(D[o+32])))
        elif (o+24) in U and abs(D[o+48])<1e-12:                             # pvec, normal, x_axis
            out['plane'].append((P,A))
    return out
