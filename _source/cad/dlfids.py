"""Per-part face-ID strings from the assembly's Contents/DisplayLists, and exact face IDs from embedded virtual parts."""
import os, re, struct, bisect, collections, zlib, pickle, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
d=open('work/displaylists.bin','rb').read()
PAT=re.compile(rb'(..)\x80\x01\x00\x00\x00\xff\xff\xff\xff\x00\x00(....)\xff\xff\xff\xff\x00\x00\x00\x00(....)\x00\x00\x00\x00\xff\xfe\xff',re.S)
def cstr_at(p):
    L=d[p+3]; q=p+4
    if L==0xff: L=int.from_bytes(d[q:q+2],'little'); q+=2
    return d[q:q+2*L].decode('utf-16le','replace')
comps=[]
for m in re.finditer(rb'\xff\xfe\xff',d):
    p=m.start(); L=d[p+3]; q=p+4
    if L==0xff: L=int.from_bytes(d[q:q+2],'little'); q+=2
    s=d[q:q+2*L]
    if b'@\x00' in s and len(s)>20:
        try: comps.append((p,s.decode('utf-16le')))
        except UnicodeDecodeError: pass
cp=[p for p,_ in comps]
leafname=lambda path: re.sub(r'-\d+$','',path.split('/')[-1].split('@')[0])
FIDS=collections.defaultdict(collections.Counter)
for m in PAT.finditer(d):
    i=bisect.bisect_right(cp,m.start())-1
    if i<0: continue
    fid=cstr_at(m.end()-3).split('\n')[0].rstrip()
    FIDS[leafname(comps[i][1])][fid]+=1
def norm(f): return f.split('\n')[0].rstrip()
