"""Rebuild the partially-saved turned fittings (see lathe.py) -> fitlathe.pkl"""
import os, sys, pickle, re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lathe
from build import instances
from export import category
lathe.M=12                                   # 12 sides: hexes stay exact, round parts are plenty smooth at this size
names={}
for it in instances():
    if it['fast'] and not re.search(r'Tube Nut|Tube Sleeve',it['name']): continue
    if category(it['top'],it['name'])=='fitting' or re.search(r'Threaded Rod',it['name']): names[it['name']]=1
out={}
for nm in names:
    m=lathe.rebuild(nm)
    if m is not None: out[nm]=m
pickle.dump(out,open('work/fitlathe.pkl','wb'))
print(len(out),'fittings rebuilt',sum(len(m[2]) for m in out.values()),'tris')
