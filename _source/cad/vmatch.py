import os, sys, zlib, struct, pickle, collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vcomp import *
from dlfids import FIDS
V=vcomps()
allf=pickle.load(open('work/allfaces.pkl','rb'))
def pbytes(key):
    R=dict(records(V[key])); p=R.get('Contents/Config-0-Partition')
    if p is None: return b''
    return zlib.decompressobj().decompress(p[p.find(b'x\x01'):])
# index all tess faces by id2
by_id2=collections.defaultdict(list)
for rec,F in allf.items():
    for j,f in enumerate(F):
        if f['ids'][1]: by_id2[f['ids'][1]].append((rec,j))
VMATCH={}
for key in V:
    pb=pbytes(key)
    if not pb: continue
    hits=[]
    # scan the partition for big-endian int32 values that are id2 of some face
    for off in range(0,len(pb)-3):
        v=struct.unpack_from('>i',pb,off)[0]
        if v in by_id2:
            for rec,j in by_id2[v]:
                i1=allf[rec][j]['ids'][0]
                if pb.find(struct.pack('>i',i1))>=0: hits.append((rec,j))
    VMATCH[key]=sorted(set(hits))
pickle.dump(VMATCH,open('work/vmatch.pkl','wb'))
