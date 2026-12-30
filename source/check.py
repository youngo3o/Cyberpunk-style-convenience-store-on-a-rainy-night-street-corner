"""Read-only checks for NIGHT_MART_v01.blend. Load the blend first in background mode."""
import bpy, math
import numpy as np
s=bpy.context.scene
assert len(bpy.data.scenes)==2
assert s.camera.parent and s.camera.data.type=='ORTHO'
assert not bpy.utils.blend_paths(absolute=True)
alt=next(ss for ss in bpy.data.scenes if ss!=s)
assert alt.camera.name.startswith('05')
assert not any(col.name.startswith(('05','10','11','13','17')) for col in alt.collection.children)
assert alt.objects['移动 · 中岛 01']==s.objects['移动 · 中岛 01']
print('Scene and collection links checked.')
print('Assemblies',len(s.objects),'materials',len(bpy.data.materials))
geo=[x for x in s.objects if x.type=='MESH' and not x.users_collection[0].name.startswith('20')]
pts=[]
for x in geo:
    vertices=np.empty(len(x.data.vertices)*3,dtype=np.float32)
    x.data.vertices.foreach_get('co',vertices)
    pts.append(vertices.reshape((-1,3)) + np.array(x.matrix_world.translation))
pts=np.concatenate(pts)
assert np.isfinite(pts).all()
print('Local vertices projected',len(pts))
# On the turntable only the camera animates. Check each actual vertex against all four image edges.
w=s.camera.data.ortho_scale
h=w*s.render.resolution_y/s.render.resolution_x
margins=[]
mat=[]
for f in range(1,242):
    s.frame_set(f)
    mat.append(np.array(s.camera.matrix_world.inverted()))
assert np.allclose(mat[0],mat[-1],atol=1e-4)
for index,m in enumerate(mat[:-1]):
    x,y=[pts[:,0]*a+pts[:,1]*b+pts[:,2]*c+d for a,b,c,d in m[:2]]
    margins.append([.5+x.min()/w,.5-x.max()/w,.5+y.min()/h,.5-y.max()/h])
m=np.array(margins)
print('Minimum margins L/R/B/T',m.min(axis=0),'frames',m.argmin(axis=0)+1)
assert m.min()>.015
print('PASS 240 frames, continuous rotation, self-contained scene')
