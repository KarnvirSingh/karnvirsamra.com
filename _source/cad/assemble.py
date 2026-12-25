import os, sys, json, pickle, numpy as np, trimesh, collections, re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import instances
from export import category
man={e['name']:e for e in json.load(open('work/parts_s.json'))}
blob=open('work/parts_s.bin','rb').read()
COL={'line_cold':(233,240,246),'fitting_cold':(225,234,242),'valve_cold':(220,230,238),'engine':(184,115,51),'gimbal':(138,143,150),'thrust':(201,206,212),'frame':(207,212,218),'tank':(232,235,238),
     'tank_in':(170,170,187),'valve':(51,51,51),'fitting':(185,190,196),'line':(215,218,221),'misc':(60,64,70),
     'avionics':(58,63,69),'copv':(38,41,45),'hose':(85,85,85),'leg':(196,201,207),'leg_tube':(90,96,104),'leg_dark':(68,74,80)}
# the throttle valves' outlet lines in the assembly run out sideways and stop; feedlines.py draws them into Nephas instead
REPLACED=re.compile(r'^RLT-012-(708|711)\b')
FEED=pickle.load(open('work/feedlines.pkl','rb')) if os.path.exists('work/feedlines.pkl') else {}
mats={c:trimesh.visual.material.PBRMaterial(name=c,baseColorFactor=list(v)+[255],metallicFactor=0.2,roughnessFactor=0.6) for c,v in COL.items()}
def geom(e):
    o=e['off']; nv=e['nv']; nt=e['nt']
    P=np.frombuffer(blob,np.float32,nv*3,o).reshape(-1,3)
    N=np.frombuffer(blob,np.float32,nv*3,o+nv*12).reshape(-1,3)
    T=np.frombuffer(blob,np.uint32,nt*3,o+nv*24).reshape(-1,3)
    m=trimesh.Trimesh(P.astype(np.float64),T.astype(np.int64),vertex_normals=N.astype(np.float64),process=False)
    m.visual=trimesh.visual.TextureVisuals(material=mats[e['cat']])
    return m
def build(out, only_cats=None, exclude=lambda it:False):
    I=instances(); sc=trimesh.Scene(); G={}; rend=collections.Counter(); n=0
    for k,it in enumerate(I):
        e=man.get(it['name'])
        if e is None or it['fast'] or exclude(it): continue
        if it['top'].startswith('RLT-013') and e['name'] not in man: continue
        if only_cats and e['cat'] not in only_cats: continue
        if 'Nephas' in it['name'] or e['cat']=='tank_in' or REPLACED.match(it['name']): continue
        cat=e['cat']
        if cat in ('line','fitting') or (cat=='valve' and 'Ball Valve' in it['name']):
            g0=geom(e); c=np.r_[g0.bounds.mean(0),1]@it['X']
            if 0.05<=c[1]<=1.80: cat=cat+'_cold'
        gname=re.sub(r'[^A-Za-z0-9_.-]','_',it['name'])[:56]+('_c' if cat.endswith('_cold') else '')
        if gname not in sc.geometry:
            g=geom(e); g.visual=trimesh.visual.TextureVisuals(material=mats[cat]); sc.geometry[gname]=g
        sc.graph.update(frame_to='i%d'%k,frame_from=sc.graph.base_frame,matrix=it['X'].T,geometry=gname)
        rend[cat]+=e['nt']; n+=1
    for k,(name,(P,N,T,cat)) in enumerate(FEED.items()):
        g=trimesh.Trimesh(np.asarray(P,np.float64),np.asarray(T,np.int64),vertex_normals=np.asarray(N,np.float64),process=False)
        g.visual=trimesh.visual.TextureVisuals(material=mats[cat]); gname=re.sub(r'[^A-Za-z0-9_.-]','_',name)
        sc.geometry[gname]=g; sc.graph.update(frame_to='f%d'%k,frame_from=sc.graph.base_frame,matrix=np.eye(4),geometry=gname)
        rend[cat]+=len(T); n+=1
    sc.export(out)
    return n,rend
if __name__=='__main__':
    n,rend=build('work/raw.glb')
    print(n,'instances; rendered tris',sum(rend.values())); print(dict(rend))
