import numpy as np, struct
def faces(d):
    out=[]; pos=0; n=len(d)
    while pos<n-32:
        es,tid,fl,k=struct.unpack_from('<iiii',d,pos)
        if es==4 and tid==8 and fl==2 and 0<k<200000 and pos+16+4*k+16<=n:
            sc=np.frombuffer(d,'<i4',k,pos+16); p2=pos+16+4*k
            es2,t2,f2,N=struct.unpack_from('<iiii',d,p2)
            if es2==12 and t2==100 and f2==2 and N==int(sc.sum()) and (sc>=3).all() and p2+32+24*N<=n:
                P=np.frombuffer(d,'<f4',3*N,p2+16).reshape(-1,3)
                p3=p2+16+12*N
                es3,t3,f3,N3=struct.unpack_from('<iiii',d,p3)
                Nn=np.frombuffer(d,'<f4',3*N,p3+16).reshape(-1,3) if (es3,t3,N3)==(12,100,N) else None
                out.append(dict(pos=pos,strips=sc.copy(),P=P.copy(),N=None if Nn is None else Nn.copy()))
                pos=p3+16+12*N; continue
        pos+=4
    return out
