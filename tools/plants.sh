#!/bin/zsh
B=/Applications/Blender.app/Contents/MacOS/Blender; run(){ $B -b --factory-startup -t 3 -P tools/plants.py -- $1 2>&1 | grep -E "TRIS|bbox|Error|Traceback|line [0-9]" }
if [[ $1 != grow ]]; then run cluster3 & for k in 0 1 2 3; do for g in oak shola; do $B -b --factory-startup -t 2 -P tools/sprays.py -- ${g}_$k 2>&1 | grep -E 'Error|line ' & done; done; run misc & run scan & run props & wait; fi
node -e '
const sharp=require("sharp");(async()=>{for(const a of ["oak","shola","jungle"]){const T=[];for(let k=0;k<4;k++){let b=await sharp(a=="jungle"&&k==1?await sharp("raw/cl_jungle_0.png").flop().png().toBuffer():`raw/cl_${a}_${k}.png`).resize(1024,1024).png().toBuffer();
 if(a=="jungle"&&k>1){let d="";for(let i=0;i<90;i++){const t=i/90*6.2832,r=(i%2?500:425)+37*Math.sin(i*7.1);d+=(i?"L":"M")+(512+r*Math.cos(t)).toFixed(0)+" "+(512+r*Math.sin(t)).toFixed(0)}b=await sharp(b).composite([{input:Buffer.from(`<svg width="1024" height="1024"><path d="${d}Z"/></svg>`),blend:"dest-in"}]).png().toBuffer()} /* no straight cropped edges */
 T.push({input:b,left:(k%2)*1024,top:(k>>1)*1024})}await sharp({create:{width:2048,height:2048,channels:4,background:{r:0,g:0,b:0,alpha:0}}}).composite(T).png().toFile(`raw/atlas_${a}.png`)}})()' --input-type=commonjs
for j in treeoak treeshola treejungle; do run $j & done; wait
