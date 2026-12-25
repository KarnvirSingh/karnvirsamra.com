import os, sys, numpy as np, trimesh, fast_simplification, re, json, collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import *
def category(top,name):
    n=name; t=top
    if 'Nephas' in n: return 'engine'
    if t.startswith('RLT-001'): return 'gimbal'
    if t.startswith('RLT-003'): return 'leg_tube' if ('Tube' in n) else ('leg_dark' if re.search(r'Foot Pad|Ankle',n) else 'leg')
    if re.search(r'Tank Cylinder|Tank Bulkhead',n): return 'tank'
    if t.startswith('RLT-006'): return 'tank_in'
    if 'Pressurant Tank' == n.replace('RLT-008-501 ','') or 'RLT-008-501' in n: return 'copv'
    if 'Flex Hose' in n: return 'hose'
    if t.startswith('RLT-013') or n.startswith('AB') : return 'avionics'
    if re.search(r'Actuator|Solenoid|Ball Valve|Manifold|Pressure Relieve|DLR|Check Valve|Hold Valve|Transducer',n): return 'valve'
    if re.search(r'^RLT-0(09|10|11|12)-7\d\d|Part1|Capillary|Venturi|Easy CAD|LNG Easy',n): return 'line'
    if re.search(r'Fitting|Swage|Union|Tee|Cross|Elbow|Adapter|NPT|AN |Tube Nut|Tube Sleeve',n): return 'fitting'
    if t.startswith(('RLT-002',)): return 'thrust'
    if t.startswith(('RLT-004','RLT-005','RLT-007','RLT-008')): return 'frame'
    return 'misc'
def simplified(name):
    m=part_mesh(name)
    if m is None: return None
    V,N,T=m
    key=np.round(V/1e-6).astype(np.int64)
    _,inv,uniq=np.unique(key,axis=0,return_inverse=True,return_index=True)[0:3] if False else (None,None,None)
    u,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    V2=V[idx]; T2=inv.reshape(-1)[T]
    ok=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]); T2=T2[ok]
    d=np.linalg.norm(V2.max(0)-V2.min(0))
    target=int(np.clip(5200*d,120,4500))
    if len(T2)>target*1.15:
        try:
            V3,T3=fast_simplification.simplify(V2.astype(np.float32),T2.astype(np.int32),target_reduction=1-target/len(T2),agg=6)
            if len(T3)>20: V2,T2=V3.astype(np.float64),T3
        except Exception as e: print('simplify fail',name,e)
    mesh=trimesh.Trimesh(V2,T2,process=False)
    mesh=trimesh.graph.smooth_shade(mesh,angle=np.radians(34))
    return mesh,d
if __name__=='__main__':
    I=instances()
    scene=trimesh.Scene()
    geoms={}; stats=collections.Counter(); rendered=0; skipped=collections.Counter()
    mats={}
    for k,it in enumerate(I):
        if it['fast']: skipped['fastener']+=1; continue
        nm=it['name']
        if nm not in geoms:
            r=simplified(nm); geoms[nm]=r
        r=geoms[nm]
        if r is None: skipped['nomesh']+=1; continue
        mesh,d=r
        if d<0.012: skipped['tiny']+=1; continue
        cat=category(it['top'],nm)
        gname=re.sub(r'[^A-Za-z0-9_.-]','_',nm)[:60]+'__'+cat
        if gname not in scene.geometry:
            g=mesh.copy(); g.metadata['name']=gname
            scene.add_geometry(g,geom_name=gname,node_name=None,transform=None) if False else None
            scene.geometry[gname]=g
        X=it['X'].T  # row-vector -> column-vector convention
        topcode=re.sub(r'[^A-Za-z0-9-]','_',it['path'].split('/')[0].split('@')[0])[:48]
        scene.graph.update(frame_to='%s__%s__%d'%(cat,topcode,k),frame_from=scene.graph.base_frame,matrix=X,geometry=gname)
        stats[cat]+=len(mesh.faces); rendered+=len(mesh.faces)
    print('unique geoms',len(scene.geometry),'rendered tris',rendered); print(dict(stats)); print(dict(skipped))
    scene.export('work/raw.glb')
