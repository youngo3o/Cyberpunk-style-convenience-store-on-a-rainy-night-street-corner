"""Encode the project's rendered PNG frames without a second AgX transform."""
import argparse
from pathlib import Path
import struct
import sys

import bpy

jobs = {
    "video": ("orbit-frames", 240, "night-mart-360.mp4"),
    "motion": ("door-frames", 96, "night-mart-door.mp4"),
    "puddle": ("puddle-frames", 72, "night-mart-puddle.mp4"),
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("task", choices=tuple(jobs))
parser.add_argument("--test", action="store_true", help="Encode the first 12 frames to work/test.mp4.")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
folder, count, filename = jobs[args.task]
root = Path(__file__).resolve().parents[1]
seq_dir = root / "work" / folder
if args.test:
    count = 12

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
s.render.filepath = str(root / ('work/test.mp4' if args.test else filename))
se=s.sequence_editor_create()
strip=se.strips.new_image('Night Mart',str(frames[0]),channel=1,frame_start=1)
for f in frames[1:]:strip.elements.append(f.name)
strip.frame_final_duration=count
bpy.ops.render.render(animation=True)
movie=se.strips.new_movie('Check',s.render.filepath,channel=2,frame_start=1)
print('ENCODED', movie.frame_duration,movie.fps,movie.elements[0].orig_width,movie.elements[0].orig_height)
assert movie.frame_duration==count and movie.fps==24
assert (movie.elements[0].orig_width,movie.elements[0].orig_height)==(1280,900)
