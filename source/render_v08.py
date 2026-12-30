"""Render the saved v08 scene without rebuilding. Blender 4.5."""
import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
before='before' in args
assert s.name.endswith('07' if before else '08')
cols={int(c.name[:2]):c for c in s.collection.children}
if before:
    # Load only the new close-up cameras into the previous scene in memory.
    with bpy.data.libraries.load(str(root/'NIGHT_MART_v08.blend')) as (source,dest):
        dest.objects=[key for key in source.objects if key.startswith(('21  ','22  ','23  ','24  ','25  '))]
    for ob in dest.objects:
        if ob.type=='CAMERA':cols[19].objects.link(ob)
alt=next(sc for sc in bpy.data.scenes if sc!=s)
test='test' in args
folder=root/('work' if test else 'renders')/'v08'
folder.mkdir(parents=True,exist_ok=True)
dev=bpy.context.preferences.addons['cycles'].preferences
dev.compute_device_type='OPTIX'
dev.refresh_devices()
for dv in dev.devices:dv.use=dv.type=='OPTIX'
for sc in [s,alt]:
    if any(dv.use for dv in dev.devices):sc.cycles.device='GPU'
    sc.render.compositor_device='GPU'
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.compression=12
    sc.render.resolution_percentage=100
    sc.cycles.denoiser='OPTIX'

def cam(n):return next(ob for ob in cols[19].objects if ob.name.startswith('%02d  '%n))
if 'puddle' in args:
    from mathutils import Vector
    s.camera=cam(23)
    s.camera.rotation_euler=(Vector((6.455,-1.749,-.112))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=1280;s.render.resolution_y=900
    s.frame_end=72
    s.cycles.samples=14
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.render.filepath=str(root/'work'/'v08_puddle'/'night_')
    bpy.ops.render.render(animation=True)
if 'video' in args or 'motion' in args:
    door='motion' in args
    s.camera=cam(15 if door else 1)
    s.render.resolution_x=1280;s.render.resolution_y=900
    s.frame_end=96 if door else 240
    s.cycles.samples=18 if door else 14
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.render.filepath=str(root/'work'/('v08_door' if door else 'v08_frames')/'night_')
    bpy.ops.render.render(animation=True)
views={'street':(18,26),'closed':(15,1),'slide':(15,26),'open':(15,45),'side':(24,30),'food':(16,1),'buns':(22,1),'drinks':(21,1),'aisle':(17,1),'curb':(23,6),'drain':(8,6),'apron':(25,6),'high':(2,26),'cut':(5,26),'roof':(4,1),'window':(19,26),'detail':(14,1)}
for key,(num,frame) in views.items():
    if key not in args:continue
    sc=alt if key=='cut' else s
    sc.frame_set(frame)
    sc.camera=cam(num)
    sc.cycles.samples=10 if test else (40 if key in ['street','buns','drinks','curb'] else 28)
    sc.cycles.denoiser='OPTIX' if test else 'OPENIMAGEDENOISE'
    sc.render.resolution_x=1000 if test else dict(street=2880,high=2240,cut=1920).get(key,1920)
    aspect=dict(high=.703125,cut=.703125,roof=.703125,closed=.69,slide=.69,open=.69,side=.69,detail=.6).get(key,.5625)
    sc.render.resolution_y=round(sc.render.resolution_x*aspect/2)*2
    sc.render.filepath=str(folder/(('before_' if before else '')+key+'.png'))
    bpy.ops.render.render(write_still=True,scene=sc.name)
