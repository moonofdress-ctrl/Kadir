import bpy
S=bpy.context.scene; S.render.resolution_percentage=50; S.render.image_settings.file_format='JPEG'
for f in (60,160,350,620,740,930,1200,1420,1650,1790,1880):
    S.frame_set(f); S.render.filepath=r"C:\Users\user\Kadir\.claude\worktrees\studio-check-render-a49464\channel-system\shorts\netflix-money\frames\v2_%04d.jpg"%f; bpy.ops.render.render(write_still=True)
