"""Pull tessellated faces, the component tree and the embedded part files out of a SolidWorks assembly.

usage:  python3 extract.py "RLT-000-000 Full Rocket Assembly.SLDASM"
writes: work/allfaces.pkl, work/FaceTessellations_Directory.bin, work/swXmlContents_COMPINSTANCETREE.bin,
        work/displaylists.bin (which faces belong to which part), work/vcomps.pkl (parts saved inside the assembly)

SolidWorks 2015+ files are zip-like: each record starts with 14 00 06 00 08 00, then two uint32s, the compressed size,
the uncompressed size and the name length, then the name with its nibbles swapped, then raw deflate data.
"""
import sys, os, struct, zlib, pickle, re, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ft import faces
from dirparse import parse_dir
from vcomp import records
os.makedirs('work', exist_ok=True)
b = open(sys.argv[1], 'rb').read()
rol4 = lambda bs: bytes(((x << 4) | (x >> 4)) & 0xff for x in bs)
SIG = bytes.fromhex('140006000800')
def record(name):
    """the largest record with this name that inflates cleanly (a name can occur more than once, and can also
    turn up inside other data)"""
    key = rol4(name.encode()); j = 0; best = None
    while (j := b.find(key, j)) >= 0:
        i = j - 26
        if i >= 0 and b[i:i + 6] == SIG:
            f1, f2, c, u, n = struct.unpack_from('<IIIII', b, i + 6)
            if n == len(key):
                try: data = zlib.decompress(b[i + 26 + n:i + 26 + n + c], -15)
                except zlib.error: data = None
                if data is not None and (best is None or len(data) > len(best)): best = data
        j += 1
    if best is None: raise SystemExit('record not found: ' + name)
    return best
open('work/FaceTessellations_Directory.bin', 'wb').write(d := record('FaceTessellations/Directory'))
open('work/swXmlContents_COMPINSTANCETREE.bin', 'wb').write(record('swXmlContents/COMPINSTANCETREE'))
open('work/displaylists.bin', 'wb').write(record('Contents/DisplayLists'))
pickle.dump({nm[12:]: data for nm, data in records(b) if nm.startswith('VirtualComp/')}, open('work/vcomps.pkl', 'wb'))
E = parse_dir(d)
recs = sorted({e['rec'] for e in E if e['rec']})
allf = {}
for r in recs:
    raw = record('FaceTessellations/' + r); F = faces(raw)
    for j, f in enumerate(F):
        p = f['pos']; h = np.frombuffer(raw, '<i4', 14, max(0, p - 56))
        f['X'] = int(h[0]) if p >= 56 else 0; f['ids'] = (int(h[1]), int(h[2]), int(h[3]))
        a = p + 16 + 4 * len(f['strips']) + 16 + 24 * len(f['P']) + 16
        e = F[j + 1]['pos'] - 56 if j + 1 < len(F) else len(raw)
        m = re.compile(rb'(?:[\x20-\x7e]\x00){6,}').search(raw, a, e)
        f['fid'] = m.group().decode('utf-16le') if m else ''
    allf['FaceTessellations/' + r] = F
    print(r, len(F), 'faces')
pickle.dump(allf, open('work/allfaces.pkl', 'wb'))
