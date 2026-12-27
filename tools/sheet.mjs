import sharp from 'sharp';import fs from 'fs';
const [dir,out,cols='8',size='180',...names]=process.argv.slice(2);const C=+cols,S=+size;
const l=names.length?names.map(n=>n+'.png'):fs.readdirSync(dir).filter(f=>f.endsWith('.png'));const comps=[];
for(let i=0;i<l.length;i++){const x=(i%C)*S,y=Math.floor(i/C)*(S+18);try{comps.push({input:await sharp(dir+'/'+l[i]).resize(S,S,{fit:'contain',background:'#889'}).flatten({background:'#889'}).png().toBuffer(),left:x,top:y})}catch{}
comps.push({input:Buffer.from(`<svg width="${S}" height="18"><rect width="100%" height="100%" fill="#111"/><text x="3" y="13" font-size="11" fill="#fff" font-family="Arial">${l[i].replace('.png','')}</text></svg>`),left:x,top:y+S})}
await sharp({create:{width:C*S,height:Math.ceil(l.length/C)*(S+18),channels:3,background:'#222'}}).composite(comps).png().toFile(out);
