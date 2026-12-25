import re
p=r"C:\Users\user\AvatarProject\texture_work\face_rig\test_lash.py"
s=open(p,encoding="utf-8").read()
old="""ring1=ring_from_edges(upE,set())
# ring2: edges of ring1 (excluding rim edges) neighbor faces
ring1E=set()
for p in ring1:
    vs=list(me.polygons[p].vertices)
    for i in range(len(vs)): ring1E.add(tuple(sorted((vs[i],vs[(i+1)%len(vs)]))))
ring2=ring_from_edges(ring1E,ring1)
print("ring1",len(ring1),"ring2",len(ring2))"""
new="""ring1=ring_from_edges(upE,set())
def next_ring(cur, prev):
    es=set()
    for p in cur:
        vs=list(me.polygons[p].vertices)
        for i in range(len(vs)): es.add(tuple(sorted((vs[i],vs[(i+1)%len(vs)]))))
    return ring_from_edges(es, cur|prev)
rings=[ring1]; prev=set()
for k in range(5):
    nr=next_ring(rings[-1], set().union(*rings)); rings.append(nr)
for k,S in enumerate(rings): print("ring",k+1,len(S))
ring2=rings[1]"""
s=s.replace(old,new)
old2="""for p in ring1|ring2: me.polygons[p].material_index=il"""
new2="""# gradient: rim+ring1-2 dark, ring3-5 softer
m_lash2=dark_mat("LashSoft","3A2524",0.58); me.materials.append(m_lash2); ils=len(me.materials)-1
for p in ring1|ring2: me.polygons[p].material_index=il
for k in (2,3,4):
    for p in rings[k]: me.polygons[p].material_index=ils"""
s=s.replace(old2,new2)
open(p,"w",encoding="utf-8").write(s)
