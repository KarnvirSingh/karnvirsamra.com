"""Rebuild the separately-saved tube parts as complete tubes (see extpaths.py) -> extlines.pkl"""
import os, sys, pickle, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import extpaths as E
out={}
for nm,(sz,path) in E.KNOWN.items():
    ro,ri=E.OD[sz]; out[nm]=E.sweep(path,ro,ri)
pickle.dump(out,open('work/extlines.pkl','wb'))
print(len(out),'separately-saved tubes rebuilt', sum(len(v[2]) for v in out.values()),'tris')
