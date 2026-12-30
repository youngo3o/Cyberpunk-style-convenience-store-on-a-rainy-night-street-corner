# -*- coding: utf-8 -*-
"""Combine the rendered PNG frames without applying a second AgX transform."""
from pathlib import Path
import bpy, sys, struct
root=Path(__file__).resolve().parents[1]
v2='v02' in sys.argv
v3='v03' in sys.argv
v4='v04' in sys.argv
v5='v05' in sys.argv
v6='v06' in sys.argv
v7='v07' in sys.argv
v8='v08' in sys.argv
door=v8 and 'motion' in sys.argv
puddle=v8 and 'puddle' in sys.argv
detail=v3 and 'detail' in sys.argv
seq_dir=root/'work'/('v02_frames' if v2 else 'frames')
if v3:seq_dir=root/'work'/('v03_detail' if detail else 'v03_frames')
if v4:seq_dir=root/'work'/'v04_frames'
if v5:seq_dir=root/'work'/'v05_frames'
if v6:seq_dir=root/'work'/'v06_frames'
if v7:seq_dir=root/'work'/'v07_frames'
if v8:seq_dir=root/'work'/('v08_door' if door else 'v08_frames')
if puddle:seq_dir=root/'work'/'v08_puddle'
test='test' in sys.argv
count=12 if test else (72 if detail or puddle else 96 if door else 240)
frames=[seq_dir/f'night_{i:04d}.png' for i in range(1,count+1)]
for f in frames:
    with f.open('rb') as fp:
        assert struct.unpack('>II',fp.read(24)[16:])==(1280,900), f
        fp.seek(-8,2)
        assert fp.read(4)==b'IEND', f
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.frame_start=1
s.frame_end=count
s.render.fps=24
s.render.resolution_x=1280
s.render.resolution_y=900
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4'
s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
s.render.ffmpeg.ffmpeg_preset='GOOD'
s.render.ffmpeg.audio_codec='NONE'
s.render.ffmpeg.gopsize=12
s.render.use_file_extension=False
filename='NIGHT_MART_v02_360.mp4' if v2 else 'NIGHT_MART_360.mp4'
if v3:filename='NIGHT_MART_v03_detail.mp4' if detail else 'NIGHT_MART_v03_360.mp4'
if v4:filename='NIGHT_MART_v04_360.mp4'
if v5:filename='NIGHT_MART_v05_360.mp4'
if v6:filename='NIGHT_MART_v06_360.mp4'
if v7:filename='NIGHT_MART_v07_360.mp4'
if v8:filename='NIGHT_MART_v08_door.mp4' if door else 'NIGHT_MART_v08_360.mp4'
if puddle:filename='NIGHT_MART_v08_puddle.mp4'
s.render.filepath=str(root/('work/test.mp4' if test else filename))
se=s.sequence_editor_create()
strip=se.strips.new_image('Night Mart',str(frames[0]),channel=1,frame_start=1)
for f in frames[1:]:strip.elements.append(f.name)
strip.frame_final_duration=count
bpy.ops.render.render(animation=True)
movie=se.strips.new_movie('Check',s.render.filepath,channel=2,frame_start=1)
print('ENCODED', movie.frame_duration,movie.fps,movie.elements[0].orig_width,movie.elements[0].orig_height)
assert movie.frame_duration==count and movie.fps==24
assert (movie.elements[0].orig_width,movie.elements[0].orig_height)==(1280,900)
