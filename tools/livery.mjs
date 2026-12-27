// Original livery. Atlas 2048: right side (y 0-680), left side (680-1360), top (1360-2048). x = car length, front at right.
import sharp from 'sharp';
const L=4.1,sx=2048/L,X=y=>(y+2.05)*sx, side=(oy,flip)=>{const Z=z=>oy+680-(z-.1)*sx*.96;const P=a=>a.map(p=>X(p[0])+','+Z(p[1])).join(' ');
 const T=(t,y,z,s,f,o='')=>{const x=X(y),k=Z(z);return`<text x="${x}" y="${k}" font-size="${s}" fill="${f}" text-anchor="middle" font-family="Arial Black,Arial" font-weight="900" ${o} ${flip?`transform="translate(${2*x},0) scale(-1,1)"`:''}>${t}</text>`};
 return`<g clip-path="url(#c${oy})"><rect y="${oy}" width="2048" height="680" fill="#ece8dc"/>
 <polygon points="${P([[-2.1,.0],[2.1,.0],[2.1,.36],[.2,.42],[-1.2,.60],[-2.1,.72]])}" fill="#0d3b3a"/>
 <polygon points="${P([[-2.1,.72],[-1.2,.60],[.2,.42],[2.1,.36],[2.1,.43],[.3,.50],[-1.0,.70],[-1.7,.80],[-2.1,.86]])}" fill="#f2a516"/>
 <polygon points="${P([[-2.1,.86],[-1.7,.80],[-1.0,.70],[.3,.50],[2.1,.43],[2.1,.46],[.4,.54],[-.9,.75],[-1.5,.835],[-2.1,.92]])}" fill="#d63b1f"/>
 <rect x="${X(.02)}" y="${Z(.85)}" width="${.5*sx}" height="${.29*sx}" rx="6" fill="#fff" stroke="#111" stroke-width="4"/>${T('27',.27,.62,138,'#111')}
 ${T('LATERITE',.08,.352,62,'#ece8dc','font-style="italic"')}${T('KURINJI TEA  ·  HILL RALLY TEAM',.08,.295,20,'#f2a516')}</g>`};
const top=()=>{const Y=x=>1360+344+x*sx*.68;return`<rect y="1360" width="2048" height="688" fill="#ece8dc"/><rect y="${Y(-.17)}" x="0" width="2048" height="${.34*sx*.68}" fill="#0d3b3a"/><rect y="${Y(-.22)}" width="2048" height="${.05*sx*.68}" fill="#f2a516"/><rect y="${Y(.17)}" width="2048" height="${.05*sx*.68}" fill="#f2a516"/>
 <g transform="translate(${X(-.62)},${Y(0)}) rotate(90)"><circle r="120" fill="#fff" stroke="#111" stroke-width="5"/><text y="48" font-size="138" text-anchor="middle" font-family="Arial Black,Arial" font-weight="900" fill="#111">27</text></g>`};
const n=(i)=>`<clipPath id="c${i}"><rect y="${i}" width="2048" height="680"/></clipPath>`;
await sharp(Buffer.from(`<svg width="2048" height="2048" xmlns="http://www.w3.org/2000/svg"><defs>${n(0)}${n(680)}</defs>${side(0,false)}${side(680,true)}${top()}</svg>`)).png().toFile('raw/livery.png');
