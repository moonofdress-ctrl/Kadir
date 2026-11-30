import bpy
S=bpy.context.scene; S.render.resolution_percentage=50; S.render.image_settings.file_format='JPEG'
for f in (160,350,600,740,930,1080,1190,1240,1650,1770,1828,1880):
    S.frame_set(f); S.render.filepath=r"C:\Users\user\Kadir\.claude\worktrees\studio-check-render-a49464\channel-system\shorts\netflix-money\frames\v3_%04d.jpg"%f; bpy.ops.render.render(write_still=True)
