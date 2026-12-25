"""Records inside a SolidWorks container, and the embedded (virtual) part files that extract.py saved."""
import struct, zlib, pickle
rol4=lambda bs: bytes(((x<<4)|(x>>4))&0xff for x in bs)
SIG=bytes.fromhex('140006000800')
def records(d):
    out=[]; j=0
    while True:
        j=d.find(SIG,j)
        if j<0: break
        f1,f2,c,u,n=struct.unpack_from('<IIIII',d,j+6)
        if 0<n<400 and j+26+n+c<=len(d):
            nm=rol4(d[j+26:j+26+n]).decode('latin1')
            if nm.isprintable():
                try: out.append((nm,zlib.decompress(d[j+26+n:j+26+n+c],-15)))
                except Exception: pass
        j+=6
    return out
def vcomps():
    return pickle.load(open('work/vcomps.pkl','rb'))
