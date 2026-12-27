#!/bin/zsh
# livery -> model -> (AO bake + export) and previews in parallel
B=/Applications/Blender.app/Contents/MacOS/Blender
node tools/livery.mjs && $B -b --factory-startup -P tools/car.py 2>&1 | grep -E "TRIS|Error|Traceback|line "
for v in 1 2 3 4; do $B -b raw/car.blend -P tools/car_out.py -- $v >raw/log$v 2>&1; done &
[[ $1 == views ]] || for j in ext cock wheel; do $B -b raw/car.blend -t 4 -P tools/car_out.py -- $j 2>&1 | grep -E "Error|Traceback|line " & done
wait; node tools/sheet.mjs raw raw/s.png 2 760 car1 car2 car3 car4; ls -la raw/*.glb
