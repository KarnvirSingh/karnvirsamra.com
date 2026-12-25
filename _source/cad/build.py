import os, sys, pickle, re, numpy as np, collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tree import load_tree, leaves, M
from dirparse import parse_dir
from seg import tris_of
allf=pickle.load(open('work/allfaces.pkl','rb'))
BB=pickle.load(open('work/bodies4.pkl','rb'))
root,models,byname,uc=load_tree()
L=leaves(models,byname['RLT-000-000 Full Rocket Assembly'])
D=parse_dir(open('work/FaceTessellations_Directory.bin','rb').read())
def leafname(path): return re.sub(r'-\d+$','',path.split('/')[-1].split('@')[0])
def topname(path): return re.sub(r'-\d+$','',path.split('/')[0].split('@')[0])
part={}
for e in D:
    if e['vals'][0]>=0: part.setdefault(leafname(e['path']),(e['rec'],e['vals'][0]))
_cache={}
def part_mesh(name):
    if name in _cache: return _cache[name]
    rec,idx=part[name]; F=allf['FaceTessellations/'+rec]
    V=[];N=[];T=[];off=0
    for j in BB[rec].get(idx,[]):
        f=F[j]; t=tris_of(f)
        if len(t)==0: continue
        P=f['P'].astype(np.float64); Nn=f['N'] if f['N'] is not None else np.zeros_like(P)
        # orient triangles to agree with supplied normals
        g=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]])
        vn=Nn[t].sum(1)
        flip=(g*vn).sum(1)<0
        t=t.copy(); t[flip]=t[flip][:,[1,0,2]]
        V.append(P);N.append(Nn);T.append(t+off);off+=len(P)
    if not V: _cache[name]=None; return None
    m=(np.vstack(V),np.vstack(N),np.vstack(T)); _cache[name]=m; return m
EXCL_TOP={'Large I-Beam Test Pad','Top CFM BC Plate','Bottom CFM BC Plate','Bottom Cold Flow Mount (CFM)',
          'Mating Reference 1^RLT-000-000 Full Rocket Assembly','Mating Reference 2^RLT-000-000 Full Rocket Assembly'}
SHOW_HIDDEN_TOP=('RLT-001-000 Gimbal Assembly','RLT-001-108 Nephas','RLT-008-','RLT-003-000 Landing Leg Assembly','RLT-013-001 Avionics Box Assembly')
FASTENER=re.compile(r'(Screw|Bolt|\bNut\b|Nut 0|Lock Nut|Locknut|Washer|Dowel|Key-Locking|Spacer|Press-Fit|Heat-Set|Torx|SKF_|Needle-Roller|5909K|90145A|98019A|98044A|96439A|97163A|96710A|91271A|90346A|98381A|92865A|91247A|95462A|CRCW|FP_|746600430R|681M9W|684M9W|polyswitch|Tube Nut|Tube Sleeve|Hex Nut)',re.I)
def instances():
    out=[]
    for p,m,W,f in L:
        top=topname(p); nm=leafname(p)
        if top in EXCL_TOP: continue
        if any(s=='YES' for h,s in f): continue
        hid_top = f[0][0]=='YES'
        hid_in = any(h=='YES' for h,s in f[1:])
        if hid_in: continue
        if hid_top and not top.startswith(SHOW_HIDDEN_TOP): continue
        if nm not in part: continue
        X=M(uc[p].attrib['swBodyXform']) if p in uc else W
        fast=bool(FASTENER.search(nm)) and not re.search(r'Tube Nut|Tube Sleeve',nm)   # tube nuts and sleeves are part of the plumbing
        out.append(dict(path=p,top=top,name=nm,X=X,fast=fast))
    return out
