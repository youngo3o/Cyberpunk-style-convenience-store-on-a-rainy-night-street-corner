"""Verify sliding clearance, product changes and the embedded pool field in the saved scene."""
import bpy, math, numpy as np
from mathutils import Vector as V
s=bpy.context.scene
o=s.objects
assert s.name.endswith('08')
assert not any(n in o for n in ['双扇自动门','透明玻璃.001','窗贴 · 防撞条.001'])
assert all(n in o for n in ['平移门 · 下视感应器','平移门 · 驱动机箱与上导轨'])
axis=V((2**-.5,2**-.5,0)); depth=V((-axis.x,axis.y,0))
center=V((6.95,1.05,0))
def span(ob,ax):
    ps=[(ob.matrix_world@v.co-center).dot(ax) for v in ob.data.vertices]
    return min(ps),max(ps)
def position(group,side):
    return o[group+side].matrix_world.translation.copy()
s.frame_set(1)
groups=['活动扇框 · ','活动玻璃 · ','动扇 · 开向丝印 ']
orig={(g,side):position(g,side) for g in groups for side in ('左','右')}
fixed={name:o[name].matrix_world.copy() for name in ['固定玻璃 · 左','固定玻璃 · 右','自动门 · 磨砂导视贴']}
for side in ('左','右'):
    # The guide shoes intentionally meet the bottom of the leaves; check the stiles separately.
    ob=o['固定边框 · '+side]
    back=max((ob.matrix_world@v.co-center).dot(depth) for v in ob.data.vertices if (ob.matrix_world@v.co).z>.11 and abs((ob.matrix_world@v.co-center).dot(axis))<1.412)
    assert span(o['活动扇框 · '+side],depth)[0]-back>.01
    print(side,'track offsets',span(o['固定玻璃 · '+side],depth),span(o['活动玻璃 · '+side],depth))
gaps=[]
for frame in range(1,242):
    s.frame_set(frame)
    assert all(o[n].matrix_world==mw for n,mw in fixed.items())
    distances=[]
    for side,dr in [('左',-1),('右',1)]:
        for g in groups:
            displacement=position(g,side)-orig[(g,side)]
            distances.append(displacement.dot(axis)*dr)
            assert abs(displacement.dot(depth))<.00001 and abs(displacement.z)<.00001
    assert max(distances)-min(distances)<.00001
    gaps.append(2*distances[0]+.001)
assert abs(gaps[-1]-gaps[0])<.00001
assert min(gaps)>.0009 and abs(max(gaps)-1.299)<.0001
assert min(np.diff(gaps[9:38]))>0 and max(np.diff(gaps[57:88]))<0
assert all(abs(v-1.299)<.0001 for v in gaps[37:58])
print('Door PASS, 241 frames, clear width',min(gaps),max(gaps))
print('Bun layers',[(ob.name,len(ob.data.vertices)) for ob in o if ob.name.startswith('现蒸 · 手捏包点')])
assert len([ob for ob in o if ob.name.startswith('冷藏 · ') and '层' in ob.name])==9
im=bpy.data.images['街角 · 标高与遮雨场']
assert im.packed_file and im.colorspace_settings.name=='Non-Color'
w,h=im.size
a=np.empty(w*h*4,dtype='f')
im.pixels.foreach_get(a)
a=a.reshape(h,w,4)
def at(x,y,c=0):
    return a[int((y+3)*128),int((x+1)*128),c]
rain=o['细雨 · 风向与落点'].data
wave=o['积水 · 落点回波'].data
n=len(wave.vertices)//560
def xyz(mesh,field):
    b=np.empty(len(mesh.vertices)*3,dtype='f')
    if field=='pos':mesh.vertices.foreach_get('co',b)
    else:mesh.attributes[field].data.foreach_get('vector',b)
    return b.reshape(-1,3)
origins=xyz(rain,'pos')[:5*n].reshape(n,5,3)[:,:4,:2].mean(axis=1)
centers=(xyz(wave,'pos')-xyz(wave,'width'))[:,:2].reshape(n,560,2)
assert abs(origins[:,None,:]-centers).max()<.00001
assert all(at(x,y)>.94 for x,y in origins)
travel=xyz(wave,'travel')[:,:2]
edge=xyz(wave,'pos')[:,:2]
for ratio in [.2,.45,.65,.825,1]:
    p=edge+ratio*travel
    pool=a[((p[:,1]+3)*128).astype(int),((p[:,0]+1)*128).astype(int),0]
    print('Wave',ratio,'wet fraction',float((pool>.5).mean()))
    assert (pool>.5).mean()>.97
assert at(3,-.22,1)<.06 and at(3,-1.35,1)>.6
print('PASS',n,'synchronised sites in standing water. Wetness mask',w,h)
s.frame_set(26)
