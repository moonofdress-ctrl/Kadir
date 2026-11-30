import bpy
S=bpy.context.scene; S.render.resolution_percentage=50
S.render.image_settings.file_format='PNG'
for f in (150,380,600,760,950,1200,1420,1650,1860):
    S.frame_set(f); S.render.filepath=r"C:\Users\user\Kadir\.claude\worktrees\studio-check-render-a49464\channel-system\shorts\netflix-money\frames\t_%04d.png"%f; bpy.ops.render.render(write_still=True)
