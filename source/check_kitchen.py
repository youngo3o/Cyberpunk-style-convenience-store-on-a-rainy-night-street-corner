"""Inspect the actual v06 objects in the unchanged street, entry and decal cameras."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
s=bpy.context.scene
assert s.name.endswith(('06','07','08'))
obs=s.objects
assert not any('NIGHT MART' in o.name.upper() or '夜航' in o.name for o in obs)
sign=obs['特价 · 小立牌']
decal=obs['自动门 · 磨砂导视贴']
assert len(decal.users_scene)==2
assert bpy.data.materials['特价 · 米白油墨'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value<.14
for ob in (sign,decal):
    print(ob.name,tuple(round(u,3) for u in ob.matrix_world.translation))
def rect(cam,ob):
    vertices=[ob.matrix_world@v.co for v in ob.data.vertices]
    if ob==sign:vertices=[v for v in vertices if v.z>1.47]
    x,y,d=zip(*(world_to_camera_view(s,cam,v) for v in vertices))
    assert min(d)>0
    return min(x),max(x),min(y),max(y)
for idx,aspect in [('07',.57),('15',.69),('14',.6),('11',.57),('12',.57)]:
    cam=next(o for o in obs if o.type=='CAMERA' and o.name.startswith(idx))
    s.render.resolution_x=2000
    s.render.resolution_y=round(2000*aspect)
    a,b,c,d=rect(cam,sign)
    e,f,g,h=rect(cam,decal)
    dx,dy=max(0,a-f,e-b)*2000,max(0,c-h,g-d)*s.render.resolution_y
    print(cam.name,'horizontal and vertical separation (px)',round(dx,2),round(dy,2),'decal in frame',0<e<f<1 and 0<g<h<1)
    if idx in ('07','15','14'):
        assert 0<e<f<1 and 0<g<h<1
        assert max(dx,dy)>8
print('PASS Q1 branding, clearance, cameras and brightness')
bpy.ops.file.report_missing_files()
