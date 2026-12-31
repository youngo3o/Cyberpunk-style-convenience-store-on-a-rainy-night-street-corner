"""Check street framing and entry lighting, then select the turntable for animation checks."""
import bpy,math
from bpy_extras.object_utils import world_to_camera_view as project
from mathutils import Vector as V
s=bpy.context.scene
O=s.objects
assert s.name.endswith(('07','08')) and s.camera.name.startswith('18')
assert s.camera.location.z < O['07  街对面'].location.z
assert (s.render.resolution_x,s.render.resolution_y)==(2880,1620)
print('Default camera',s.camera.name,'Z',s.camera.location.z)
def bounds(camera,name):
    ob=O[name]
    points=[ob.matrix_world@V(p) for p in ob.bound_box]
    if name=='特价 · 小立牌':
        points=[p for p in points if p.z>1.46]
    x,y,z=zip(*(project(s,camera,p) for p in points))
    assert min(z)>0
    return min(x),max(x),min(y),max(y)
for num in ('18','19','20'):
    cam=next(c for c in O if c.type=='CAMERA' and c.name.startswith(num))
    for name in ['热食 · 蒸包柜','热柜 · 街面灯楣与铜框','自动门 · 磨砂导视贴']:
        rect=bounds(cam,name)
        assert min(rect)>0 and max(rect)<1
        print(num,name,'extents',*(round(v,3) for v in rect))
    assert bounds(cam,'特价 · 小立牌')[1] < bounds(cam,'自动门 · 磨砂导视贴')[0]
    for x,y in [(5.9,0),(8,2.1)]:
        for z in [.065,2.65]:
            u,v,d=project(s,cam,V((x,y,z)))
            assert 0<u<1 and 0<v<1 and d>0
for m in O['入口 · 嵌灯与门槛'].data.materials:
    val=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
    print('Trim',m.name,val)
    assert val<1.2
s.camera=O['01  转台 360°']
s.render.resolution_x=1280
s.render.resolution_y=900
print('Turntable temporarily selected for animation checks')
