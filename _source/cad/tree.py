import xml.etree.ElementTree as ET, numpy as np
ns='{http://www.solidworks.com/sw2003/schema}'
def load_tree(path='work/swXmlContents_COMPINSTANCETREE.bin'):
    root=ET.fromstring(open(path,'rb').read())
    models={m.attrib['id']:m for m in root.iter(ns+'swModel')}
    byname={}
    for m in models.values(): byname.setdefault(m.attrib['swName'],m)
    uc={u.attrib['swReference']:u for u in root.iter(ns+'swUserComponent')}
    return root,models,byname,uc
def M(s):
    return np.array([float(v) for v in s.split()]).reshape(4,4)
def leaves(models,top):
    """yield (path, model, world4x4, chain of (name,hidden,suppressed))"""
    out=[]
    def rec(m,prefix,W,flags):
        for r in m.findall(ns+'swReference'):
            nm=r.attrib['swName']; num=r.attrib['swReferenceNumber']
            seg='%s-%s@%s'%(nm,num,m.attrib['swName'])
            path=prefix+'/'+seg if prefix else seg
            L=M(r.attrib['swTransform'])
            Wc=L@W
            child=models.get(r.attrib.get('swModelRef'))
            f2=flags+[(r.attrib.get('swHidden'),r.attrib.get('swSuppressed'))]
            if child is not None and child.findall(ns+'swReference'):
                rec(child,path,Wc,f2)
            else:
                out.append((path,child,Wc,f2))
    rec(top,'',np.eye(4),[])
    return out
