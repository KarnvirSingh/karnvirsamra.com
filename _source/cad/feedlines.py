"""Engine feed lines: throttle valve outlet -> Nephas. The assembly has no engine plumbing (its two outlet lines,
RLT-012-708 and RLT-012-711, run out sideways and stop), so these two are drawn here: LOX into the injector,
LNG into the regen-jacket inlet just above the nozzle exit. Each leaves its throttle valve straight down, turns
toward the engine on a 3 in bend and ends in an AN nut on a short boss. Writes feedlines.pkl:
{name: (vertices, normals, triangles, family)} in vehicle coordinates (m)."""
import os, sys, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extpaths as E
FLANGE=-0.0667                                     # Nephas mounting face (m), as in the hero script
R=0.0762                                           # bend radius: 3 in, like the other 3/4 in lines
RO,RI=E.OD['3/4']
NUT=pickle.load(open('work/fitlathe.pkl','rb'))['RLT-010-508 Stainless Steel Tube Nut 0.75in']   # axis z, centred
FEEDS={  # name: throttle valve outlet (m, where RLT-012-708/711 start), inlet height above the flange, engine radius there
 'Feed line LOX':((0.1074,0.0621,0.2365), 0.020, 0.054),    # injector, beside the torch igniter
 'Feed line LNG':((-0.1339,0.0621,-0.2428),-0.262,0.056),   # regen-jacket inlet near the exit
}
R_END,R_NUT=0.082,0.092                            # tube end and nut centre, distance from the engine axis
def rot_z_to(d):
    """rotation taking +z onto unit vector d"""
    z=np.array([0,0,1.0]); v=np.cross(z,d); c=float(np.dot(z,d))
    if np.linalg.norm(v)<1e-9: return np.eye(3) if c>0 else np.diag([1,-1,-1.0])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def build():
    out={}
    for name,(p0,h_in,r_eng) in FEEDS.items():
        p0=np.array(p0); y_in=FLANGE+h_in
        th=np.arctan2(p0[2],p0[0]); u=np.array([np.cos(th),0,np.sin(th)])   # outward, toward the valve
        r0=np.hypot(p0[0],p0[2])
        p1=p0+np.array([0,-(p0[1]-y_in-R),0])                               # straight down
        c=p1-R*u                                                             # bend toward the engine
        p2=p1+np.array([0,-R,0])-R*u
        e=np.array([R_END*u[0],y_in,R_END*u[2]])
        mm=lambda p:tuple(np.asarray(p)*1000)
        path=[E.S(mm(p0),mm(p1)),E.A(mm(p1),(0,-1,0),mm(c)),E.S(mm(p2),mm(e))]
        out[name]=E.sweep(path,RO,RI)+('line_cold',)
        # AN nut where the tube meets the engine fitting, and the fitting's boss on the engine wall
        Rm=rot_z_to(-u); V,N,T=NUT
        ctr=np.array([R_NUT*u[0],y_in,R_NUT*u[2]])
        out[name+' nut']=((V.astype(float)@Rm.T+ctr).astype('float32'),(N.astype(float)@Rm.T).astype('float32'),T,'fitting_cold')
        b0=np.array([(r_eng-0.004)*u[0],y_in,(r_eng-0.004)*u[2]]); b1=np.array([R_END*u[0],y_in,R_END*u[2]])
        out[name+' boss']=E.sweep([E.S(mm(b0),mm(b1))],0.0125,0.0055)+('fitting',)
        print(name,'down %.0f mm, bend R%.0f, in %.0f mm to the engine at %.0f mm above the flange'%((p0[1]-p1[1])*1000,R*1000,(r0-R-R_END)*1000,h_in*1000))
    return out
if __name__=='__main__':
    pickle.dump(build(),open('work/feedlines.pkl','wb'))
