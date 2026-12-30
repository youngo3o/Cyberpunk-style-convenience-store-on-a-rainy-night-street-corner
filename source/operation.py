# -*- coding: utf-8 -*-
"""V08 • 转角小馆. Blender 4.5, source scene NIGHT_MART_v07.blend."""
import bpy,bmesh,sys,math,random
from math import pi,tau,sqrt,cos,sin
from mathutils import Vector as V,Matrix as M
from contextlib import contextmanager
from pathlib import Path
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
assert s.name.endswith('07')
s.frame_set(1)
s.name='转角小馆  /  CORNER KITCHEN   •   08'
s.render.filepath='//renders/v08/orbit/'
alt=next(sc for sc in bpy.data.scenes if sc!=s)
alt.render.filepath='//renders/v08/plan/'
objs=bpy.data.objects
mats=bpy.data.materials
cols={int(c.name[:2]):c for c in s.collection.children}
glass=mats['镀膜玻璃']
ink,rubber,carbon,rim,steel,cream,paper,blue,brass,wood,red,yellow,teal,amber=[mats[n] for n in ['黑钢','橡胶','石墨','磨砂镍','拉丝铝','象牙烤漆','米白','深靛','铜管','山毛榉','朱红','出租黄','孔雀釉','门头 · 金橙']]
def rgb(h):
    if type(h)!=str: return (*h[:3],1)
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(name,h,met=0,r=.42,glow=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgb(h)
    m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',rgb(h)),('Metallic',met),('Roughness',r)]: n.inputs[k].default_value=v
    if glow:
        n.inputs['Emission Color'].default_value=rgb(h)
        n.inputs['Emission Strength'].default_value=glow
    return m
def weather(name,a,b,scale,rough,dist,met=0,wet=False):
    m=mat(name,a,met)
    tree=m.node_tree
    def add(n,x,y):
        no=tree.nodes.new('ShaderNode'+n)
        no.location=(x,y)
        return no
    def link(n,x,k,y): tree.links.new(n.outputs[x],k.inputs[y])
    shader=tree.nodes['Principled BSDF']
    t=add('NewGeometry',-1150,100)
    def noise(k,y,detail):
        n=add('TexNoise',-890,y)
        link(t,'Position',n,'Vector')
        n.inputs['Scale'].default_value=k
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.68
        return n
    def ramp(n,low,high,dst,y,x1=.28,x2=.7):
        q=add('ValToRGB',-570,y)
        for el,col,pos in zip(q.color_ramp.elements,[low,high],[x1,x2]):
            el.color=col
            el.position=pos
        link(n,'Fac',q,0)
        link(q,0,shader,dst)
        return q
    n=noise(scale,350,6)
    ramp(n,rgb(a),rgb(b),'Base Color',490,.26,.71)
    l,h=rough
    ramp(n,(l,l,l,1),(h,h,h,1),'Roughness',205,.415 if wet else .32,.57 if wet else .67)
    n2=noise(76 if wet else 42,-175,4)
    bump=add('Bump',-270,-340)
    link(n2,0,bump,'Height')
    bump.inputs['Distance'].default_value=dist
    bump.inputs['Strength'].default_value=.5
    link(bump,0,shader,'Normal')
    return m
# Each assembly has its own local axes. +x points right and -y faces the street.
O=V((0,0,0))
T=M.Identity(3)
def world(x,y,z):return O+T@V((x,y,z))
@contextmanager
def at(x=0,y=0,z=0,a=0,tilt=0,roll=0):
    global O,T
    old=O,T
    O=world(x,y,z)
    T=T@M.Rotation(a,3,'Z')@M.Rotation(tilt,3,'X')@M.Rotation(roll,3,'Y')
    yield
    O,T=old
meshes={}
def geom(verts,faces,m,smooth=False):
    key=(m,smooth)
    if key not in meshes: meshes[key]=([],[])
    vs,fs=meshes[key]
    base=len(vs)
    vs.extend(world(*v) for v in verts)
    fs.extend(tuple(i+base for i in f) for f in faces)
def finish(c,name,bev=0,segments=2):
    if not meshes: return
    vs=[]; fs=[]; idx=[]; sm=[]; mats=[]
    for (m,smooth),(v,f) in meshes.items():
        if m not in mats:mats.append(m)
        base=len(vs)
        vs.extend(v)
        fs.extend(tuple(i+base for i in fa) for fa in f)
        idx+=[mats.index(m)]*len(f)
        sm+=[smooth]*len(f)
    meshes.clear()
    me=bpy.data.meshes.new(name)
    center=V(tuple((max(axis)+min(axis))/2 for axis in zip(*vs)))
    me.from_pydata([v-center for v in vs],[],fs)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',idx)
    me.polygons.foreach_set('use_smooth',sm)
    me.update()
    ob=bpy.data.objects.new(name,me)
    ob.location=center
    cols[c].objects.link(ob)
    if bev>0:
        b=ob.modifiers.new('倒角','BEVEL')
        b.width=bev
        b.segments=segments
        b.limit_method='ANGLE'
        b.angle_limit=.6
        b.use_clamp_overlap=False
        b.harden_normals=True
    if len(mats)==1 and mats[0]==glass:
        ob.visible_shadow=False
        ob.display_type='WIRE'
    return ob
quad=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,m):
    x0=x-w*.5;x1=x+w*.5;y0=y-d*.5;y1=y+d*.5
    geom([(i,j,k) for k in (z-h*.5,z+h*.5) for i,j in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],quad,m)
def slab(x1,y1,x2,y2,z,h,m):
    box((x1+x2)/2,(y1+y2)/2,z,abs(x2-x1),abs(y2-y1),h,m)
def poly(xy,z,h,m):
    n=len(xy)
    if sum((xy[i-1][0]*xy[i][1]-xy[i][0]*xy[i-1][1]) for i in range(n))<0:xy=xy[::-1]
    geom([(x,y,k) for k in (z-h/2,z+h/2) for x,y in xy],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def sign(xz,y,d,m):
    with at(0,y,0,0,pi/2):poly(xz,0,d,m)
def rod(v,w,r,m,n=10,r2=None):
    v=V(v);w=V(w)
    if (v-w).length<.00001:return
    if r2==None:r2=r
    axis=(w-v).normalized()
    u=axis.orthogonal().normalized()
    b=axis.cross(u)
    vs=[p+R*(u*cos(i*tau/n)+b*sin(i*tau/n)) for p,R in ((v,r),(w,r2)) for i in range(n)]
    geom(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n)),tuple(reversed(range(n)))],m)
def cyl(x,y,z,r,h,m,n=16,r2=None):rod((x,y,z-h/2),(x,y,z+h/2),r,m,n,r2)
def disc(x,y,z,r,d,m,n=32):rod((x,y+d/2,z),(x,y-d/2,z),r,m,n)
def pipe(pts,r,m,n=8):
    for v,w in zip(pts,pts[1:]):rod(v,w,r,m,n)
def ring(x,y,z,r,t,m,vert=False,n=40,lo=0,hi=tau,ratio=1):
    pts=[(x+cos(a)*r,y if vert else y+sin(a)*r*ratio,z+sin(a)*r*ratio if vert else z) for a in [lo+(hi-lo)*i/n for i in range(n+1)]]
    pipe(pts,t,m,6)
def wire(a,b,drop,r,m=rubber):
    pts=[V(a).lerp(V(b),i/20)-V((0,0,4*drop*(i/20)*(1-i/20))) for i in range(21)]
    pipe(pts,r,m,7)
def light(name,p,target,color,power,w,h=None,c=18,spec=1):
    l=bpy.data.lights.new(name,'AREA' if target else 'POINT')
    l.energy=power
    l.color=rgb(color)[:3]
    l.specular_factor=spec
    if target:
        l.shape='RECTANGLE' if h else 'DISK'
        l.size=w
        if h:l.size_y=h
    else:l.shadow_soft_size=w
    o=bpy.data.objects.new(name,l)
    cols[c].objects.link(o)
    o.location=world(*p)
    if target:o.rotation_euler=(world(*target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
fonts={}
txtcache={}
def text(label,x,y,z,w,h,m,font='cn',depth=.012,slant=0):
    key=(label,font,slant)
    if key not in txtcache:
        if font not in fonts:
            f={'cn':'Dengb.ttf','reg':'Deng.ttf','b':'ariblk.ttf','n':'ARIALNB.TTF','r':'arialbd.ttf'}[font]
            fonts[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+f)
        d=bpy.data.curves.new('glyph','FONT')
        d.font=fonts[font];d.body=label
        d.extrude=.1;d.shear=slant;d.resolution_u=5
        o=bpy.data.objects.new('glyph',d)
        s.collection.objects.link(o)
        me=o.to_mesh()
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00001)
        bm.to_mesh(me)
        bm.free()
        vs=[v.co.copy() for v in me.vertices]
        if vs:
            sizes=[(min(k),max(k)-min(k)) for k in zip(*vs)]
            vs=[tuple((val-mn)/max(sz,1e-6)-.5 for val,(mn,sz) in zip(p,sizes)) for p in vs]
        txtcache[key]=(vs,[tuple(f.vertices) for f in me.polygons])
        o.to_mesh_clear()
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.curves.remove(d)
    vs,fa=txtcache[key]
    geom([(x+i*w,y-k*depth,z+j*h) for i,j,k in vs],fa,m)
def panel(x,y,z,w,h,t,m):
    for i in [-1,1]:
        box(x+i*(w-t)/2,y,z,t,t,h,m)
        box(x,y,z+i*(h-t)/2,w-2*t,t,t,m)

def parent(ob,name):
    ob.parent=objs[name]
    ob.location-=ob.parent.location
    return ob
def remove(*names):
    for name in names:
        obj=objs[name]
        me=obj.data
        objs.remove(obj,do_unlink=True)
        if isinstance(me,bpy.types.Mesh) and not me.users:bpy.data.meshes.remove(me)
def cut(name,select):
    ob=objs[name]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    pts=[v for v in bm.verts if select(*(ob.matrix_world@v.co))]
    assert len(pts)>0,name
    assert all(all(v in setpts for v in f.verts) for setpts in [set(pts)] for p in pts for f in p.link_faces)
    bmesh.ops.delete(bm,geom=pts,context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()
def replace(name,lookup):
    for slot in objs[name].material_slots:
        if slot.material.name in lookup:slot.material=lookup[slot.material.name]
def spot(name,p,target,c,pw,w,h,angle):
    ob=light(name,p,target,c,pw,w,h)
    ob.data.spread=math.radians(angle)
    return ob


rng=random.Random(805)
dark=mats['门框 · 炭灰金属']
green=mats['灯箱 · 旧墨绿搪瓷']
bronze=mats['旧灯箱 · 黄铜']
sub=mats['灯箱 · 小字']
import numpy as np
def matteglass(name,col,amount):
    m=glass.copy()
    m.name=name
    nt=m.node_tree
    next(n for n in nt.nodes if n.type=='BSDF_TRANSPARENT').inputs[0].default_value=(*col,1)
    next(n for n in nt.nodes if n.type=='MIX_SHADER').inputs[0].default_value=amount
    return m
def pane(name,x,y,z,w,t,h,m,c=4):
    box(x,y,z,w,t,h,m)
    ob=finish(c,name)
    ob.visible_shadow=False
    ob.display_type='WIRE'
    return ob
def camera(name,pos,target,lens):
    cam=bpy.data.cameras.new(name)
    ob=objs.new(name,cam)
    cols[19].objects.link(ob)
    cam.lens=lens
    ob.location=pos
    ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob


# x is along the opening. Positive y is inside the shop.
remove('双扇自动门','透明玻璃.001','窗贴 · 防撞条.001','门楣 · 欢迎光临')
cut('入口 · 嵌灯与门槛',lambda x,y,z:.33<z<.35)
satin=mat('动扇 · 烟金色拉丝铝','bca887',.64,.32)
edge=mat('动扇 · 阳极氧化边','68584a',.62,.38)
opal=mat('门扇丝印 · 亚麻白','ebd8b3',.08,.45,.26)
sensor=mat('红外感应 · 透镜','101928',.31,.13)
status=mat('红外感应 · 就绪','54ecc5',.04,.26,1.8)
fixed=matteglass('固定侧窗 · 灰青夹胶',(.842,.928,.947),.095)
active=matteglass('平移扇 · 超白钢化',(.988,.992,.993),.057)
TAN=V((.5**.5,.5**.5,0))
def slide(ob,i):
    initial=ob.location.copy()
    for frame,displacement in [(1,0),(10,0),(38,.649),(58,.649),(88,0),(184,0),(209,.649),(214,.649),(241,0)]:
        ob.location=initial+i*displacement*TAN
        ob.keyframe_insert(data_path='location',frame=frame,group='平移门')
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='BEZIER'
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    ob['行程 m']=.649
with at(6.95,1.05,0,pi/4):
    # Upper motor housing, removable cover, vented end plates and trolley track.
    box(0,.012,2.49,2.974,.224,.397,dark)
    box(0,-.114,2.432,2.867,.041,.214,rim)
    box(0,-.141,2.437,2.794,.017,.172,mat('机盖 · 钛灰','657078',.48,.42))
    box(0,-.145,2.522,2.851,.013,.008,rim)
    box(0,-.144,2.335,2.856,.011,.015,ink)
    box(0,-.129,2.306,2.827,.01,.011,bronze)
    box(0,.115,2.232,2.861,.093,.081,ink)
    box(0,.075,2.211,2.842,.016,.016,steel)
    box(0,.154,2.189,2.836,.019,.044,carbon)
    for i in (-1,1):
        for j in range(11):
            box(i*(1.066+j*.023),-.152,2.425,.009,.009,.057,ink)
        for j in [-1,1]:
            disc(i*1.36,-.152,2.436+j*.049,.008,.008,steel,12)
        for dx in (.254,1.009):
            box(i*dx,-.152,2.437,.005,.004,.161,ink)
    finish(4,'平移门 · 驱动机箱与上导轨',.002)
    box(0,-.173,2.422,.363,.087,.106,rubber)
    with at(0,-.218,2.406,0,.314):
        box(0,0,0,.298,.037,.081,sensor)
        box(0,-.021,-.007,.223,.006,.017,blue)
        for x in (-.091,-.033,.033,.091):
            disc(x,-.025,0,.012,.008,sensor,18)
        box(0,-.027,.016,.043,.006,.008,status)
    finish(4,'平移门 · 下视感应器',.003)
    led=spot('檐下 · 机盖反射',(0,-.456,2.56),(0,-.145,2.426),'ffdfa9',2.15,2.59,.061,54)
    led.visible_glossy=False
    for i,side in [(-1,'左'),(1,'右')]:
        box(i*1.466,.018,1.348,.072,.155,2.675,dark)
        box(i*1.468,-.069,1.357,.029,.016,2.638,carbon)
        box(i*.718,.018,1.157,.047,.068,2.169,carbon)
        box(i*.717,-.019,1.157,.016,.007,2.166,rim)
        box(i*1.07,.016,.192,.704,.079,.24,dark)
        box(i*1.07,-.026,.281,.688,.007,.014,bronze)
        box(i*1.07,.016,2.211,.712,.076,.051,carbon)
        box(i*1.067,.018,.082,.706,.109,.027,rim)
        box(i*1.072,.009,1.008,.653,.002,.018,teal)
        box(i*1.072,.009,1.034,.653,.002,.005,cream)
        # Short guide shoes under the overlap, no raised rail across the opening.
        box(i*.713,.111,.08,.087,.083,.018,carbon)
        box(i*.713,.111,.09,.058,.013,.003,rim)
        finish(4,'固定边框 · '+side,.002)
        pane('固定玻璃 · '+side,i*1.073,.016,1.246,.683,.006,1.902,fixed)
        # Leaf travels 649 mm behind its sidelight.
        x=i*.382
        y=.111
        for q in [-1,1]:
            u=x+i*q*.355
            box(u,y,1.139,.043,.047,2.095,edge)
            box(u,y-.026,1.14,.018,.006,2.066,satin)
        box(i*.005,y,1.14,.009,.042,2.091,rubber)
        box(x,y,.155,.75,.049,.126,edge)
        box(x,y-.027,.162,.681,.009,.078,satin)
        box(x,y,2.139,.75,.051,.075,dark)
        box(x,y-.028,2.129,.729,.009,.019,satin)
        for q in [-1,1]:
            u=x+q*.237
            box(u,y,2.186,.091,.027,.035,rim)
            disc(u,y-.016,2.208,.023,.018,rubber)
            disc(u,y-.026,2.208,.011,.004,steel)
        slide(finish(4,'活动扇框 · '+side,.002),i)
        slide(pane('活动玻璃 · '+side,x,y,1.165,.704,.008,1.904,active),i)
        box(x,.105,1.007,.64,.002,.025,teal)
        box(x,.105,1.035,.64,.002,.006,bronze)
        for base in [.283,.386]:
            sign([(i*(base+du),1.112+dz) for du,dz in [(0,-.047),(.027,-.047),(.077,0),(.027,.047),(0,.047),(.05,0)]],.104,.002,opal)
        slide(finish(4,'动扇 · 开向丝印 '+side),i)
    for y in (-.097,-.071,-.045,-.019):box(0,y,.0693,2.828,.007,.002,carbon)
    finish(4,'平移门 · 门槛防滑槽')
for mark,fr in [('关闭',1),('开启中',24),('完全开启',38),('复位',88)]:
    s.timeline_markers.new(mark,frame=fr)


# Steamer: a continuous pleated dough surface, with a gathered seam and recessed crown.
rack=objs['热食 · 蒸包柜']
bm=bmesh.new()
bm.from_mesh(rack.data)
discard=[v for v in bm.verts if any(rack.data.materials[f.material_index].name.startswith('现蒸') for f in v.link_faces)]
assert len(discard)>360
bmesh.ops.delete(bm,geom=discard,context='VERTS')
bm.to_mesh(rack.data);bm.free();rack.data.update()
dough=[]
for i,c in enumerate(['fff0ca','f2b765','ed9956','edd5bd','f8dfb0']):
    m=mat('面皮 · '+str(i+1),c,0,.63)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Subsurface Weight'].default_value=.049
    bs.inputs['Subsurface Scale'].default_value=.003
    tree=m.node_tree
    depth=tree.nodes.new('ShaderNodeAttribute');depth.attribute_name='crease';depth.location=(-573,320)
    tint=tree.nodes.new('ShaderNodeMixRGB');tint.location=(-352,322)
    tint.inputs[1].default_value=rgb(c)
    tint.inputs[2].default_value=tuple(x*y for x,y in zip(rgb(c),(.35,.19,.103,1)))
    tree.links.new(depth.outputs['Fac'],tint.inputs[0]);tree.links.new(tint.outputs[0],bs.inputs['Base Color'])
    dough.append(m)
grain=mat('黑芝麻','48312a',0,.58)
liner=mat('蒸纸','ede0bb',0,.81)
# Radius and height fractions. Rounded, flattened, tall, open-top and oblong.
def bun(x,y,z,r,h,kind,skin):
    lobes=[10,7,12,8,5][kind]
    intensity=[.198,.213,.134,.204,.099][kind]
    profile=[(.57,.006,0),(.78,.043,0),(.93,.151,.028),(1,.313,.153),(.978,.51,.408),(.911,.64,.666),(.819,.734,.866),(.711,.814,.95),(.561,.887,1),(.402,.954,.914),(.26,.991,.781),(.173,.996,.622),(.114,.955,.37),(.066,.876,.2),(.022,.862,0)]
    n=lobes*9
    if kind==1:profile=[(v,z0**1.19,fac) for v,z0,fac in profile]
    if kind==3:profile=[(v*.892+.111 if j>6 else v,z0,fac) for j,(v,z0,fac) in enumerate(profile)]
    verts=[];faces=[];creases=[]
    phase=rng.uniform(0,tau)
    twist=rng.choice([-.54,-.28,.43,.517])
    ratio=[.968,1.012,.922,1,.74][kind]
    with at(x,y,z,rng.uniform(-.34,.34)):
        cyl(0,0,.001,r*.924,.0016,liner,18)
        for j,(v,f,fold) in enumerate(profile):
            for k in range(n):
                u=k*tau/n
                a=u+twist*f**2+phase
                trough=((1+cos(lobes*u+.257*sin(3*u+phase)))/2)**1.64
                rr=r*v*(1+.022*sin(3*a+phase)+.02*cos(5*a+f)-intensity*fold*trough)
                creases.append(fold*trough*(.94 if kind!=4 else .52))
                zz=h*(f+fold*(.028*sin(3*u+phase)-.084*trough))
                verts.append((rr*cos(a)+.036*r*f,ratio*rr*sin(a),zz+.0015))
                if j:
                    p=(j-1)*n+k
                    q=(j-1)*n+(k+1)%n
                    faces.append((p,q,q+n,p+n))
        faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(verts)-n,len(verts)))])
        geom(verts,faces,skin,True)
        marks.setdefault(skin,[]).extend(creases)
        if kind==3:cyl(.036*r,0,.854*h,.129*r,.036*h,brass,14)
        if kind in (2,4):
            for j in range(4):
                a=phase+j*2.16
                with at(.15*r*cos(a),.132*r*sin(a),.987*h,a):
                    rod((-.003,0,0),(.003,0,.001),.00155,grain,6)
for level,z in enumerate((1.012,1.192,1.372)):
    marks={}
    kinds=[[1,1,4,4,0,0],[2,2,0,0,3,3],[3,3,1,1,2,2]][level]
    colors=[[0,0,3,3,1,1],[0,0,2,2,4,4],[1,1,0,0,3,3]][level]
    for row,y in enumerate([1.003,1.215]):
        for k,kind in enumerate(kinds):
            x=2.908+(k-2.5)*.166+rng.uniform(-.005,.005)
            r=[.073,.076,.064,.07,.077][kind]*rng.uniform(.965,1.02)
            h=[.107,.088,.122,.097,.083][kind]*rng.uniform(.938,1.057)
            bun(x,y+rng.uniform(-.016,.016),z,r,h,kind,dough[colors[k]])
    attr=[v for (m,sm),(pts,_) in meshes.items() for v in (marks[m] if m in marks else [0]*len(pts))]
    cake=parent(finish(6,'现蒸 · 手捏包点 '+str(level+1)),'移动 · 收银区')
    cake.data.attributes.new('crease','FLOAT','POINT').data.foreach_set('value',attr)
    strip=objs['保温柜 · 暖灯'+['','.001','.002'][level]]
    strip.data.energy=2.42
    strip.data.size=.966
    strip.location.x-=.015
    strip.location.y-=.007

# Rebuild only the top three stock levels. Retain original chilled cases and headings.
mint=mat('瓶标 · 浅青','89c7b6',.02,.43)
lemon=mat('瓶标 · 柚黄','fac949',.03,.38)
berry=mat('瓶标 · 梅红','a6343f',.03,.38)
sky=mat('瓶标 · 天蓝','3474a4',.04,.34)
pearl=mat('乳品 · 骨白','f5ead1',.01,.34)
coffee=mat('饮料 · 烘焙','62301a',.09,.24)
tea=mat('饮料 · 琥珀','ad571c',.11,.213)
jade=mat('饮料 · 抹茶','657e35',.09,.27)
orange=mat('饮料 · 橙汁','eb8715',.08,.25)
grape=mat('饮料 · 葡萄','753349',.07,.24)
cap=mat('瓶盖 · 墨绿','145046',.04,.55)
def bottle(x,y,z,h,r,kind,liquid,label,top,deep):
    n=10 if deep else 16
    with at(x,y,z,rng.uniform(-.078,.078)):
        if kind=='can':
            cyl(0,0,h*.49,r,h*.95,liquid,n)
            cyl(0,0,h*.973,r,.006,steel,n,r*.91)
            cyl(0,0,.004,r*.94,.007,rim,n)
            cyl(0,0,h*.995,r*.908,.003,steel,n)
            if not deep:disc(0,-r*.973,h*.56,r*.601,.003,label,12)
            return
        if kind=='pack':
            box(0,0,h*.422,1.75*r,1.67*r,h*.844,liquid)
            with at(a=pi/2):
                sign([(-.835*r,h*.843),(.835*r,h*.843),(.064*r,h),(-.064*r,h)],0,1.75*r,pearl)
            box(0,0,h,r*1.75,.007,.009,label)
            box(0,-r*.85,h*.686,r*1.74,.003,h*.176,label)
            if not deep:disc(0,-r*.86,h*.416,.47*r,.004,top,12)
            return
        shoulder,neck,lip={'milk':(.576,.761,.61),'pet':(.71,.84,.423),'tea':(.64,.822,.475),'yogurt':(.55,.748,.69)}[kind]
        p=[(.0,.86),(.045,1),(.133,1),(.179,.954),(shoulder-.028,.954),(shoulder,1),(shoulder+.044,.937),(neck,lip),(.89,lip)]
        verts=[(r*w*cos(j*tau/n),r*w*sin(j*tau/n),h*t) for t,w in p for j in range(n)]
        faces=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for a in range(len(p)-1) for j in range(n)]
        faces.append(tuple(range(n-1,-1,-1)))
        geom(verts,faces,liquid)
        cyl(0,0,h*.94,r*lip*1.15,h*.12,top,n)
        if not deep:
            cyl(0,0,h*.859,r*lip*1.224,.004,pearl,n)
            cyl(0,0,h*.989,r*lip*1.108,.004,top,n,r*lip)
        cyl(0,0,h*.398,r*.971,h*.28,label,n)
        if deep:return
        if kind=='tea':
            box(0,-r*.975,h*.41,.509*r,.002,h*.225,pearl)
            box(0,-r*1.023,h*.419,.103*r,.001,h*.169,cap)
        elif kind=='pet':
            disc(0,-r*.963,h*.409,r*.466,.003,lemon if label==berry else orange,12)
            box(.009,-r*.974,h*.494,.016,.003,.005,cap)
        else:
            box(0,-r*.982,h*.41,r,.003,.007,pearl)
            box(0,-r*.972,h*.357,r*.628,.003,.003,pearl)
# Each half shelf has one SKU. Adjacent blocks share the same category.
groups=[
 [('can',.145,.039,orange,pearl,steel),('pet',.241,.038,grape,berry,berry),('pet',.257,.038,orange,pearl,cap),('pet',.211,.038,orange,green,lemon),('pack',.189,.04,pearl,berry,grape),('can',.169,.036,green,lemon,steel)],
 [('yogurt',.151,.041,pearl,berry,red),('can',.148,.038,coffee,pearl,steel),('milk',.238,.041,pearl,sky,sky),('milk',.211,.041,pearl,mint,cap),('pack',.251,.044,pearl,sky,mint),('pack',.191,.042,pearl,berry,red)],
 [('can',.162,.038,jade,lemon,steel),('can',.143,.04,blue,pearl,steel),('tea',.261,.038,tea,cap,cap),('tea',.225,.037,jade,mint,lemon),('tea',.205,.038,tea,berry,red),('pet',.25,.036,tea,green,pearl)]
]
for j,x0 in enumerate([1.846,5.272,6.947]):
    old='后墙 %02d · 满陈列'%j
    cut(old,lambda x,y,z:z>1.163 and z<2.13)
    objs[old].name='后墙 %02d · 下三层与柜楣'%j
    for lvl in range(3):
        z=.324+.296*(lvl+3)
        for half in (0,1):
            spec=groups[j][lvl*2+half]
            n=8 if spec[2]<.04 else 7
            for k in range(n):
                x=x0+(half-.5)*.772+((k+.5)/n-.5)*.747
                skip=(j,lvl,half,k) in [(0,2,1,2),(1,1,0,1),(1,1,0,2),(1,1,1,1),(2,1,0,4),(1,2,1,6),(2,0,1,3),(2,1,1,4),(2,1,1,5),(2,2,0,3)]
                shift=.052 if ((5*j+lvl*7+half*9+k)%11==6) else 0
                for deep in [False,True]:
                    if skip and (not deep or k in (1,4,6)):continue
                    y=5.24+(.16 if deep else shift)+rng.uniform(-.005,.005)
                    kind,h,r,*colors=spec
                    bottle(x,y,z,h,r,kind,*colors,deep)
            for dx in [-.238,.144]:
                box(x0+(half-.5)*.772+dx,5.169,z-.012,.111,.006,.036,paper)
                box(x0+(half-.5)*.772+dx,5.165,z-.011,.064,.003,.009,berry)
        finish(9,'冷藏 · '+['果汁','乳品','茶饮'][j]+'  第'+str(4+lvl)+'层')


# Field in world metres. R = standing water, G = sidewalk wetness, B = membrane wetness.
# The sampler below uses the exact same raster as the rain trajectory rejection test.
def smooth(a,b,v):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)
def waves(x,y):
    return (.43*np.sin(4.3*x+np.sin(7*y))*np.cos(5.7*y+.8*x)+
            .28*np.cos(12.3*x+9.3*y)*np.cos(10*y-3*x)+
            .16*np.cos(24.2*x-13*y)*np.sin(27*y+13*x)+
            .086*np.sin(46*x+59*y)*np.cos(59*x-14*y)+
            .047*np.cos(116*x-143*y))
def line(x,y,b):
    return np.maximum(np.maximum(-y,x-8),(x-y-b)*.7071067812)
W,H=1536,1280
grates=[(.4,-1.75),(6.32,-1.75),(9.75,3.03),(9.75,6.2)]
lids=[(8.28,-1.46),(1.56,-2.3),(10.37,4.52)]
def field():
    x=(np.arange(W,dtype='f')[None,:]+.5)/128-1
    y=(np.arange(H,dtype='f')[:,None]+.5)/128-3
    curb=line(x,y,6.4)-1.5
    wall=line(x,y,5.9)
    n=waves(x,y)
    # Water gathers in a shallow channel. The lip widens around grates and covers.
    edge=.409+.18*np.sin(2.22*(x+y))+.097*np.sin(4.2*x+4.56*y)+.235*n
    basin=edge-curb
    for u,v in grates:
        dist=np.hypot((x-u)*(1 if v<0 else 1.44),(y-v)*(1.44 if v<0 else 1))
        basin=np.maximum(basin,.849-dist+.28*n)
    for u,v in lids:
        basin=np.maximum(basin,.61-np.hypot(x-u,(y-v)*1.11)+.195*n)
    pool=smooth(-.048,.048,basin)*smooth(-.035,.012,curb)
    # Canopy overhang 0.50 m. Short drip traces from the mitres.
    wet=smooth(.40,1.03,wall+.132*n)*(.70+.29*smooth(-.56,.65,n))
    for u,v in [(5.995,-.489),(8.48,1.981),(4.041,-.486)]:
        a=np.hypot((x-u)*1.35,y-v)
        wet=np.maximum(wet,.78*smooth(.321,.065,a+.104*n))
    wet=np.maximum(wet,.83*smooth(-.316,.001,curb+.089*n))
    roof=.31+.3*n+.27*smooth(-.5,.41,n)
    d=np.minimum(np.minimum(-wall,x),6-y)
    roof=np.maximum(roof,.85*smooth(.4,.098,d+.137*n))
    for u,v,rx,ry in [(2,4.68,1.22,.79),(4.262,4.68,.67,.69),(6.755,4.775,.481,.481),(7.505,4.612,.321,.321)]:
        a=np.maximum(abs(x-u)-rx,abs(y-v)-ry)
        roof=roof*(.25+.75*smooth(-.23,.012,a))+.26*smooth(.17,0,abs(a+.057*n))
    return np.clip(np.stack([pool,wet,roof,np.ones_like(pool)],axis=2),0,1).astype('f')
fieldmap=field()
im=bpy.data.images.new('街角 · 标高与遮雨场',width=W,height=H,alpha=False,float_buffer=False,is_data=True)
im.colorspace_settings.name='Non-Color'
im.pixels.foreach_set(fieldmap.ravel())
im.update()
im.pack()
def sample(x,y):
    return float(fieldmap[int((y+3)*128),int((x+1)*128),0])
def addnode(t,typ,x,y,label=''):
    ob=t.nodes.new(typ);ob.location=(x,y);ob.label=label
    return ob
def setin(t,node,key,val):
    slot=node.inputs[key]
    for l in list(slot.links):t.links.remove(l)
    if isinstance(val,bpy.types.NodeSocket):t.links.new(val,slot)
    else:slot.default_value=val
def mapin(t,val,lo,hi,u,v,x,y,lab):
    a=addnode(t,'ShaderNodeMapRange',x,y,lab)
    a.clamp=True
    for j,b in enumerate([val,lo,hi,u,v]):setin(t,a,j,b)
    return a.outputs[0]
def controls(t,x,y):
    pos=addnode(t,'ShaderNodeNewGeometry',x,y)
    scale=addnode(t,'ShaderNodeVectorMath',x+175,y,'投影范围 12 × 10 m')
    scale.operation='MULTIPLY_ADD'
    setin(t,scale,0,pos.outputs[0]);setin(t,scale,1,(1/12,.1,0));setin(t,scale,2,(1/12,.3,0))
    src=addnode(t,'ShaderNodeTexImage',x+380,y,'R 积水    G 檐下    B 屋面')
    src.image=im;src.extension='EXTEND'
    setin(t,src,0,scale.outputs[0])
    split=addnode(t,'ShaderNodeSeparateXYZ',x+694,y)
    setin(t,split,0,src.outputs[0])
    return split.outputs
def shader(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
# Keep established paving node users linked to the shared field.
fieldtree=bpy.data.node_groups['雨后 · 遮雨与排水区域']
fieldtree.nodes.clear()
pool,wet,roof=controls(fieldtree,-873,370)[:3]
out=addnode(fieldtree,'NodeGroupOutput',233,371)
for j,v in enumerate([pool,wet,mapin(fieldtree,wet,0,1,1,0,33,52,'遮蔽')]):setin(fieldtree,out,j,v)
# Independent surface normals: asphalt aggregate underneath, calm specular coat on top.
def asphalt(m):
    t=m.node_tree
    t.nodes.clear()
    p=controls(t,-1498,472)[0]
    pos=addnode(t,'ShaderNodeNewGeometry',-1512,-227)
    def noise(scale,x,y,label):
        a=addnode(t,'ShaderNodeTexNoise',x,y,label)
        setin(t,a,'Vector',pos.outputs[0]);setin(t,a,'Scale',scale);setin(t,a,'Detail',3.5)
        return a.outputs[0]
    grain=noise(93,-1194,-431,'骨料')
    patch=noise(3.74,-1194,29,'水膜厚薄')
    ripple=noise(14,-742,-758,'水面细风纹')
    base=addnode(t,'ShaderNodeBsdfPrincipled',-248,344,'湿柏油 · 粗骨料')
    water=addnode(t,'ShaderNodeBsdfPrincipled',120,-164,'浅积水 · 水气界面')
    def bump(sig,x,y,dist,strength):
        a=addnode(t,'ShaderNodeBump',x,y)
        setin(t,a,'Distance',dist);setin(t,a,'Strength',strength);setin(t,a,'Height',sig)
        return a.outputs[0]
    normal=bump(grain,-743,-323,.0045,.61)
    sm=bump(ripple,-306,-847,.00065,.23)
    color=addnode(t,'ShaderNodeMixRGB',-692,71)
    setin(t,color,0,patch);setin(t,color,1,rgb('0a1220'));setin(t,color,2,rgb('3a4250'))
    agg=addnode(t,'ShaderNodeMixRGB',-491,545,'细碎石粒色差')
    agg.blend_type='MULTIPLY'
    setin(t,agg,0,.71);setin(t,agg,1,color.outputs[0])
    setin(t,agg,2,mapin(t,grain,.249,.76,.31,1.66,-821,663,'微观明暗'))
    for key,v in [('Base Color',agg.outputs[0]),('Normal',normal),('Coat Weight',.305),('Coat Roughness',.194),('Coat Normal',normal),('Roughness',mapin(t,patch,.234,.73,.249,.496,-501,253,'潮湿颗粒'))]:
        setin(t,base,key,v)
    for key,v in [('Base Color',rgb('101b2a')),('Roughness',.102),('IOR',1.333),('Normal',sm),('Coat IOR',1.334),('Coat Weight',.88),('Coat Roughness',.038),('Coat Normal',sm)]:setin(t,water,key,v)
    mix=addnode(t,'ShaderNodeMixShader',487,501,'路缘洼地积水')
    for j,v in enumerate([p,base.outputs[0],water.outputs[0]]):setin(t,mix,j,v)
    setin(t,addnode(t,'ShaderNodeOutputMaterial',722,499),0,mix.outputs[0])
asphalt(mats['雨后 · 柏油'])
for j in range(4):
    m=mats['入口 · 褪色釉砖 '+str(j)]
    t=m.node_tree;bs=shader(m)
    w=controls(t,-1361,-945)[1]
    for k,(key,lo,hi) in enumerate([('Roughness',.563,.236),('Coat Weight',.013,.627),('Coat Roughness',.344,.14)]):
        setin(t,bs,key,mapin(t,w,.02,.83,lo,hi,-491+k*212,-1001,key))
    setin(t,t.nodes['Bump'],'Distance',.0011)
m=mats['防水层'];t=m.node_tree;bs=shader(m)
w=controls(t,-1650,-1164)[2]
for k,(key,lo,hi) in enumerate([('Roughness',.61,.348),('Coat Weight',.042,.54),('Coat Roughness',.453,.212)]):
    setin(t,bs,key,mapin(t,w,.06,.95,lo,hi,-793+k*221,-1203,key))
setin(t,t.nodes['Bump'],'Distance',.0054)
setin(t,t.nodes['Bump.001'],'Distance',.0022)

# Fit each packet within continuous water and relocate its parent trajectory as a pair.
rain=objs['细雨 · 风向与落点'];wave=objs['积水 · 落点回波']
wave.data.materials[0]=mats['雨后 · 柏油']
def clear(x,y,r):
    if x-r<-.688 or x+r>10.97 or y-r< -2.97 or y+r>6.74:return False
    if any(math.hypot(x-u,y-v)<r+.34 for u,v in lids):return False
    if any(abs(x-u)<r+(.27 if v<0 else .155) and abs(y-v)<r+(.155 if v<0 else .27) for u,v in grates):return False
    if 9.68-r<x<10.69+r and 2.76-r<y<5.115+r:return False
    if (5.18-r<x<6.23+r and -2.94-r<y< -1.6+r) or (x>9.61-r and y<1.285+r and y>-.1-r):return False
    if (abs(y+1.735)<.089+r and -.62<x<6.67) or (abs(x-9.735)<.089+r and 1.5<y<6.76):return False
    for a in range(12):
        if sample(x+r*cos(a*tau/12),y+r*sin(a*tau/12))<.83:return False
    return True
def array(mesh,kind):
    a=np.empty((len(mesh.vertices),3),dtype='f')
    if kind=='pos':mesh.vertices.foreach_get('co',a.ravel())
    else:mesh.attributes[kind].data.foreach_get('vector',a.ravel())
    return a
def storearray(mesh,kind,a):
    if kind=='pos':mesh.vertices.foreach_set('co',a.ravel())
    else:mesh.attributes[kind].data.foreach_set('vector',a.ravel())
rainpos=array(rain.data,'pos')
wavepos=array(wave.data,'pos')
travel=array(wave.data,'travel')
width=array(wave.data,'width')
seeds=[]
rnd=random.Random(7821)
for j in range(len(wavepos)//560):
    for it in range(24000):
        if it==0 and j<7:
            x,y=rainpos[j*5:j*5+4,:2].mean(axis=0)
        elif it<122 and j%3==0:
            u,v=grates[(j//3)%4]
            x,y=u+rnd.uniform(-.725,.725),v+rnd.uniform(-.59,.59)
        else:
            x=rnd.uniform(-.536,10.773);y=rnd.uniform(-2.785,6.508)
        if sample(x,y)<.95:continue
        r=rnd.uniform(.087,.166) if it<1200 else rnd.uniform(.057,.096)
        if any((x-u)**2+(y-v)**2 < (.164 if it<2200 else .101)**2 for u,v in seeds):continue
        if clear(x,y,r+.018):break
    else:raise ValueError('Insufficient open water at site '+str(j))
    seeds.append((x,y))
    a=slice(5*j,5*j+5)
    b=slice(560*j,560*j+560)
    rainpos[a,:2]+=np.array((x,y))-rainpos[5*j:5*j+4,:2].mean(axis=0)
    width[b]*=min(1,r/.128)
    wavepos[b,:2]=np.array((x,y))+width[b,:2]
    travel[b]*=r/np.linalg.norm(travel[b, :2],axis=1).max()
storearray(rain.data,'pos',rainpos)
storearray(wave.data,'pos',wavepos)
storearray(wave.data,'width',width)
storearray(wave.data,'travel',travel)
rain.data.update();wave.data.update()
print('Standing water',len(seeds),'sites, minimum mask',min(sample(x,y) for x,y in seeds))


for f in fonts.values():bpy.data.fonts.remove(f)
camera('21  冷柜 · 茶饮乳品',(6.778,3.493,1.584),(6.087,5.26,1.616),27.5)
camera('22  蒸笼 · 褶皱',(3.127,-.657,1.746),(2.904,1.037,1.293),46)
camera('23  雨后 · 路缘',(7.962,-3.31,.79),(6.494,-1.378,-.044),42)
camera('24  斜侧 · 门扇叠合',(8.539,-3.469,1.592),(6.926,1.042,1.325),42)
camera('25  檐下 · 干湿交界',(9.811,-3.364,2.54),(7.484,.343,.169),47)
s.frame_set(26)
alt.frame_set(26)
bpy.context.view_layer.update()
if 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'NIGHT_MART_v08.blend'),compress=True)
if any(arg!='save' for arg in args):
    # Share camera framing, animation paths and render settings with saved-scene renders.
    import runpy
    runpy.run_path(str(root/'source'/'render_v08.py'))
