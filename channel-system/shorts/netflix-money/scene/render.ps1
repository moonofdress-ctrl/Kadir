# Full render of the Netflix Short: build the scene, render every frame in Blender (local, free),
# mix the sound, burn the captions and encode renders/v1/netflix-money_v1.mp4 (1080x1920, 30 fps).
$ErrorActionPreference = "Continue"
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$d = Split-Path -Parent $PSScriptRoot
$out = "$d\renders\v1"
New-Item -ItemType Directory -Force "$out\frames" | Out-Null
& $b --background --factory-startup --python "$d\scene\build.py" 2>&1 | Select-String "BUILD_OK|SCREEN"
& $b --background "$d\scene\netflix.blend" --render-output "$out\frames\f_####" --render-format JPEG --render-anim 2>&1 | Select-String "Error" | Select-Object -First 5
python -I "$d\scene\mix.py"
python -I "$d\scene\captions.py"
Push-Location $d
ffmpeg -v error -y -framerate 30 -i "renders/v1/frames/f_%04d.jpg" -i "audio/mix.wav" -vf "ass=captions.ass" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "renders/v1/netflix-money_v1.mp4"
Pop-Location
"RENDER_DONE"
