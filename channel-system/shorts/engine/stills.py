"""Render chosen frames of an open .blend as stills (make.py sheet).
blender --background scene.blend --python stills.py -- <out_dir> <f1,f2,...> <percent>"""
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, frames, pct = a[0], [int(x) for x in a[1].split(",")], int(a[2])
S = bpy.context.scene; S.render.resolution_percentage = pct
S.render.image_settings.file_format = 'JPEG'
for f in frames:
    S.frame_set(f); S.render.filepath = os.path.join(out, f"f_{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
print("STILLS_OK", len(frames))
