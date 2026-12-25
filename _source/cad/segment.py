"""Split each tessellation record into its parts (bodies) -> work/bodies4.pkl

A record holds the faces of several parts back to back. Each face carries an ID string; DisplayLists says which IDs
every part has (dlfids.py), and parts saved inside the assembly give exact face matches (vmatch.py). A dynamic
programme picks the split that agrees with both (seg4.py)."""
import os, sys, re, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seg4
from seg4 import segment_record
from dlfids import FIDS
from dirparse import parse_dir
allf=pickle.load(open('work/allfaces.pkl','rb'))
VM=pickle.load(open('work/vmatch.pkl','rb'))
D=parse_dir(open('work/FaceTessellations_Directory.bin','rb').read())
leafname=lambda p: re.sub(r'-\d+$','',p.split('/')[-1].split('@')[0])
part={}
for e in D:
    if e['vals'][0]>=0: part.setdefault(leafname(e['path']),(e['rec'],e['vals'][0]))
name_of={v:k for k,v in part.items()}
NB={r:1+max(i for (rr,i) in part.values() if rr==r) for r in set(r for r,i in part.values())}
# exact anchors: face -> body index, from the parts saved inside the assembly
anchor={}
for key,hits in VM.items():
    tok=key.replace('-sldprt','').split(' ')[0]
    cands=[nm for nm in part if nm.split('^')[0].split(' ')[0]==tok]
    if len(cands)!=1: continue
    rec,idx=part[cands[0]]
    for r,j in hits:
        if r=='FaceTessellations/'+rec: anchor[(rec,j)]=idx
# face IDs shared by many parts count for little
cnt=collections.Counter()
for nm,c in FIDS.items():
    for f in c: cnt[f]+=1
seg4.IDF.update(cnt)
NEW={}
for nm,F in allf.items():
    rec=nm.split('/')[1]
    NEW[rec]=segment_record(rec,F,NB[rec],FIDS,name_of,anchor)
pickle.dump(NEW,open('work/bodies4.pkl','wb'))
tot=ok=0
for rec,B in NEW.items():
    F=allf['FaceTessellations/'+rec]
    for k,fl in B.items():
        s=set(FIDS.get(name_of.get((rec,k),''),{}).keys())
        if not s: continue
        for j in fl: tot+=1; ok+=F[j]['fid'].split('\n')[0].rstrip() in s
print('anchors',len(anchor),'| faces that match their part\'s ID list: %d/%d'%(ok,tot))
