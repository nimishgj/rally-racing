#!/bin/zsh
# decals -> model -> previews, or `export` for the AO bake and game files
B=/Applications/Blender.app/Contents/MacOS/Blender; export CAR=jeep
node tools/decal_jeep.mjs && $B -b --factory-startup -P tools/jeep.py 2>&1 | grep -E "TRIS|Error|Traceback|line "
if [[ $1 == export ]]; then for j in ext cock wheel; do $B -b raw/jeep.blend -t 4 -P tools/car_out.py -- $j 2>&1 | grep -E "Error|Traceback|line " & done; wait
else for v in 1 2 3 4; do $B -b raw/jeep.blend -P tools/car_out.py -- $v 2>&1 | grep -E "Error|line " & done; wait; node --input-type=module -e "import s from 'sharp';await s({create:{width:1520,height:880,channels:3,background:'#000'}}).composite([1,2,3,4].map((n,i)=>({input:'raw/jeep'+n+'.png',left:(i%2)*760,top:(i>>1)*440}))).png().toFile('raw/js.png')"; fi
