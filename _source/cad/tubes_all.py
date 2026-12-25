"""Rebuild every embedded (virtual) tube part from its Parasolid geometry; write work/tubes.pkl {part name: (V,N,T)}."""
import os, sys, re, pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vcomp import vcomps
from xtgeom import partition, scan
from tubes import build
from dirparse import parse_dir
D=parse_dir(open('work/FaceTessellations_Directory.bin','rb').read())
leafname=lambda p: re.sub(r'-\d+$','',p.split('/')[-1].split('@')[0])
names=sorted({leafname(e['path']) for e in D})
out={}
for key,vc in vcomps().items():
    tok=key.replace('-sldprt','').split(' ')[0]
    cands=[nm for nm in names if nm.split('^')[0].split(' ')[0]==tok]
    if len(cands)!=1: continue
    pb=partition(vc)
    if pb is None: continue
    r=build(scan(pb))
    if r is None: continue
    v,n,t,info=r; out[cands[0]]=(v.astype('float32'),n.astype('float32'),t.astype('uint32'))
pickle.dump(out,open('work/tubes.pkl','wb'))
print('rebuilt tubes:',len(out))
