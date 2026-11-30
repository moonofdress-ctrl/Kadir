# Full render of the Netflix Short v3: build, render every frame (local Blender), film finish
# (ESCAPEMENT-derived), mix, captions, encode renders/v3/netflix-money_v3.mp4 (1080x1920, 30 fps).
$ErrorActionPreference = "Continue"
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$d = Split-Path -Parent $PSScriptRoot
$out = "$d\renders\v3"
New-Item -ItemType Directory -Force "$out\raw" | Out-Null
& $b --background --factory-startup --python "$d\scene\build_v3.py" 2>&1 | Select-String "BUILD_V3_OK"
& $b --background "$d\scene\netflix_v3.blend" --render-output "$out\raw\f_####" --render-format JPEG --render-anim 2>&1 | Select-String "Error" | Select-Object -First 5
python -I "$d\scene\finish.py" "$out\raw" "$out\frames"
python -I "$d\scene\mix.py"
python -I "$d\scene\captions.py"
Push-Location $d
ffmpeg -v error -y -framerate 30 -i "renders/v3/frames/f_%04d.jpg" -i "audio/mix.wav" -vf "ass=captions.ass" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "renders/v3/netflix-money_v3.mp4"
Pop-Location
"RENDER_DONE"
