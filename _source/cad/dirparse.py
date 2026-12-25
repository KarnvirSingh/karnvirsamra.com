import struct
def parse_dir(d):
    def cstr(pos):
        if d[pos:pos+3]!=b'\xff\xfe\xff': return None,pos
        L=d[pos+3]; p=pos+4
        if L==0xff: L=struct.unpack_from('<H',d,p)[0]; p+=2
        return d[p:p+2*L].decode('utf-16le','replace'),p+2*L
    ents=[]; pos=0
    while True:
        i=d.find(b'\xff\xfe\xff',pos)
        if i<0: break
        s,e=cstr(i)
        ents.append((i,s,e)); pos=max(e,i+3)
    out=[]
    k=0
    while k+1<len(ents):
        i,path,e=ents[k]
        if '@' not in path: k+=1; continue
        j,rec,e2=ents[k+1]
        stamp=struct.unpack_from('<i',d,e)[0]
        if e2+24>len(d): break
        vals=struct.unpack_from("<6i",d,e2)
        out.append(dict(path=path,stamp=stamp,rec=rec,vals=vals))
        k+=2
    return out
