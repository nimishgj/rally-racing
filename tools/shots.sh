#!/bin/zsh
# usage: shots.sh name "js" [query] ... ; runs up to 3 at a time
R='const g=window.__g;const run=(s)=>{const n=Math.round(s*60);for(let i=0;i<n;i++)g.tick(1/60,i<n-5)};const go=(m,c,s=3)=>{g.start("race");g.st.cam=c;g.st.cd=0;g.S.locked=false;g.st.run=true;g.placeAt(m);g.st.demo=true;run(s)};'
while (( $# )); do node tools/shot.mjs raw/$1.png "(()=>{$R$2})()" $3 > raw/$1.log 2>&1 & shift 3; done; wait
