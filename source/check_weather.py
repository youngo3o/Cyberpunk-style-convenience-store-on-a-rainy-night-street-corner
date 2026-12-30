"""Verification of evaluated weather geometry and the A-frame sign in v03 and later."""
import bpy
import numpy as np
s=bpy.context.scene
assert s.name.endswith(('03','04','05','06','07','08'))
obs=s.objects
r=obs['细雨 · 风向与落点']
w=obs['积水 · 落点回波']
b=obs['咖啡 · 双面折叠立牌']
assert s.render.fps==24 and s.frame_start==1 and s.frame_end==240
def read(o):
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    arr=np.empty(len(obj.data.vertices)*3,dtype=np.float32)
    obj.data.vertices.foreach_get('co',arr)
    return arr.reshape(-1,3)
def field(o,name):
    a=np.empty(len(o.data.vertices),dtype=np.float32)
    o.data.attributes[name].data.foreach_get("value",a)
    return a
# The first set of landing positions drives both the falling and splash meshes.
n=len(w.data.vertices)//560
assert np.allclose(field(r,'cycles')[::5][:n],field(w,'cycles')[::560])
assert np.allclose(field(r,'phase')[::5][:n],field(w,'phase')[::560])
assert np.allclose(read(b)[:,2].min()+b.location.z,0,atol=.001)
normal=np.cross(read(b)[1]-read(b)[0],read(b)[5]-read(b)[0])
normal/=np.linalg.norm(normal)
assert normal[1]<-.8 and normal[2]>.15
print('Sign front normal',normal)
mins=np.ones(2)
active=[];falls=[]
for frame in range(1,242):
    s.frame_set(frame)
    rain=read(r);water=read(w)
    assert np.isfinite(rain).all() and np.isfinite(water).all()
    p=water.reshape(n,-1,3)
    active.append((p[:,:,2].max(axis=1)>-.12992).sum())
    drops=rain.reshape(-1,5,3)
    visible=(drops[:,4,2]-drops[:,0,2])>.015
    falls.append(visible.sum())
    if frame==1: begin=(rain,water)
    if frame>1:
        common=visible & lastvisible
        assert (drops[common,0,2]<lastdrops[common,0,2]).all()
        assert not np.array_equal(water,lastwaves)
    lastdrops=drops;lastvisible=visible;lastwaves=water
    # Evaluate all animated vertices in the active orthographic camera.
    m=np.array(s.camera.matrix_world.inverted())
    for j,scale in enumerate([17.95,17.95*900/1280]):
        a,b1,c,d=m[j]
        extent=max(np.abs(pts[:,0]*a+pts[:,1]*b1+pts[:,2]*c+d).max() for pts in [rain,water])
        mins[j]=min(mins[j],.5-extent/scale)
assert np.array_equal(rain,begin[0]) and np.array_equal(water,begin[1])
assert min(mins)>0
print('PASS. Finite, continuous loop. Active ripple sites',min(active),max(active),'visible streaks',min(falls),max(falls))
print('Minimum frame margins',mins)
