import fs from 'fs';import zlib from 'zlib';import sharp from 'sharp';
import {noise,fbm,smooth,baseHeight,LAKE,rng} from '../src/noise.js';
const N=2048,H=new Float32Array(N*N),W=1024;console.time('bake');
for(let j=0;j<N;j++)for(let i=0;i<N;i++)H[j*N+i]=baseHeight(i-W,j-W);
const at=(x,z)=>{x=Math.min(N-1.01,Math.max(0,x+W));z=Math.min(N-1.01,Math.max(0,z+W));const i=x|0,j=z|0,u=x-i,v=z-j,k=j*N+i;return(H[k]*(1-u)+H[k+1]*u)*(1-v)+(H[k+N]*(1-u)+H[k+N+1]*u)*v};
// ---- routing on an 8 m grid
const C=8,M=N/C,g=new Float32Array(M*M);for(let j=0;j<M;j++)for(let i=0;i<M;i++)g[j*M+i]=at(i*C-W+4,j*C-W+4);
const DIR=[];for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++){if(!a&&!b)continue;let p=Math.abs(a),q=Math.abs(b);while(q)[p,q]=[q,p%q];if(p==1)DIR.push([a,b,Math.hypot(a,b)*C])}
const used=new Float32Array(M*M);
function route(A,B,{grade=.11,down=false}={}){const cell=p=>Math.round((p[1]+W-4)/C)*M+Math.round((p[0]+W-4)/C),s=cell(A),t=cell(B),D=new Float32Array(M*M).fill(1e9),F=new Int32Array(M*M).fill(-1);
 const heap=[[0,s]];D[s]=0;const push=e=>{heap.push(e);let i=heap.length-1;while(i){const p=i-1>>1;if(heap[p][0]<=heap[i][0])break;[heap[p],heap[i]]=[heap[i],heap[p]];i=p}};
 const pop=()=>{const r=heap[0],e=heap.pop();if(heap.length){heap[0]=e;let i=0;for(;;){let l=2*i+1;if(l>=heap.length)break;if(l+1<heap.length&&heap[l+1][0]<heap[l][0])l++;if(heap[i][0]<=heap[l][0])break;[heap[l],heap[i]]=[heap[i],heap[l]];i=l}}return r};
 while(heap.length){const[d,c]=pop();if(c==t)break;if(d>D[c])continue;const i=c%M,j=c/M|0;for(const[a,b,L]of DIR){const p=i+a,q=j+b;if(p<8||q<8||p>=M-8||q>=M-8)continue;const n=q*M+p,dh=g[n]-g[c],gr=Math.abs(dh)/L;
  let w;if(down)w=L*(1+Math.max(0,dh)*30)+Math.max(0,g[n]-LAKE)*.6;else{w=L*(1+(gr/grade)**2*1.3);if(g[n]<LAKE+3)w*=30;w*=1+used[n]*9}
  if(D[c]+w<D[n]){D[n]=D[c]+w;F[n]=c;push([D[n],n])}}}
 const o=[];for(let c=t;c>=0;c=F[c])o.push([(c%M)*C-W+4,(c/M|0)*C-W+4]);return o.reverse()}
const resample=(p,step)=>{const o=[p[0].slice()];let acc=0;for(let i=1;i<p.length;i++){let a=p[i-1],b=p[i],L=Math.hypot(b[0]-a[0],b[1]-a[1]),t=step-acc;while(t<=L){o.push([a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L]);t+=step}acc=(acc+L)%step}return o};
const blur=(p,s)=>{const r=Math.ceil(s*2.5);return p.map((_,i)=>{let n=0,o=p[0].map(()=>0);const R=Math.min(r,i,p.length-1-i);for(let k=-R;k<=R;k++){const w=Math.exp(-k*k/(2*s*s));n+=w;p[i+k].forEach((v,m)=>o[m]+=v*w)}return o.map(v=>v/n)})};
const mark=(p,r=4)=>{for(const[x,z]of p){const i=(x+W)/C|0,j=(z+W)/C|0;for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++){const q=(j+b)*M+i+a;used[q]=Math.max(used[q],1-Math.hypot(a,b)/(r+1))}}};
function road(pts,hw,o){let p=[];for(let i=1;i<pts.length;i++){const s=route(pts[i-1],pts[i],o);p.push(...(i>1?s.slice(1):s));mark(s.slice(5,-5))}
 p=resample(blur(resample(p,2),7),2);let y=blur(p.map(q=>[at(...q)]),11).map(v=>v[0]);
 const G=.13*2;for(let k=0;k<6;k++){for(let i=1;i<y.length;i++)y[i]=Math.min(y[i-1]+G,Math.max(y[i-1]-G,y[i]));for(let i=y.length-2;i>=0;i--)y[i]=Math.min(y[i+1]+G,Math.max(y[i+1]-G,y[i]))}
 y=y.map((v,i)=>v+(o?.crest??.55)*noise(i/22,hw*7)*smooth(0,30,i)*smooth(0,30,y.length-i));
 return{hw,p:p.map((q,i)=>[q[0],q[1],Math.max(y[i],LAKE+1.2)])}}
const cyc=(p,s)=>{const n=p.length,r=Math.ceil(s*2.5);return p.map((_,i)=>{let w=0,o=p[0].map(()=>0);for(let k=-r;k<=r;k++){const g=Math.exp(-k*k/(2*s*s));w+=g;p[(i+k+n)%n].forEach((v,m)=>o[m]+=v*g)}return o.map(v=>v/w)})};
function circuit(pts,hw){let p=[];for(let i=0;i<pts.length;i++){const s=route(pts[i],pts[(i+1)%pts.length],{grade:.10});p.push(...s.slice(1));mark(s.slice(4,-4),5)}
 p=resample([...p,p[0]],2);p.pop();p=cyc(p,8.5);const q=[...p,p[0]];let L=0;for(let i=1;i<q.length;i++)L+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);let n=Math.round(L/2);p=resample(q,L/n).slice(0,n);p=cyc(p,2);
 // relax only the corners that are tighter than Rm metres
 const Rm=17,rad=(p,i)=>{const n=p.length,a=p[(i-3+n)%n],b=p[i],c=p[(i+3)%n],A=Math.hypot(b[0]-a[0],b[1]-a[1]),B=Math.hypot(c[0]-b[0],c[1]-b[1]),C=Math.hypot(c[0]-a[0],c[1]-a[1]),s=Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2;return A*B*C/(4*s+1e-6)};
 for(let it=0;it<900;it++){const N=p.length;let w=p.map((_,i)=>[rad(p,i)<Rm?1:0]);if(!w.some(v=>v[0]))break;w=cyc(w,5);const sm=cyc(p,3);p=p.map((v,i)=>{const k=Math.min(1,w[i][0]*1.6)*.7;return[v[0]+(sm[i][0]-v[0])*k,v[1]+(sm[i][1]-v[1])*k]});if(it%10==9){const q=[...p,p[0]];let L=0;for(let i=1;i<q.length;i++)L+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);const m=Math.round(L/2);p=resample(q,L/m).slice(0,m)}}
 console.log('min radius',Math.min(...p.map((_,i)=>rad(p,i))).toFixed(1));
 let y=cyc(p.map(v=>[at(...v)]),12).map(v=>v[0]);n=p.length;const G=.21;for(let k=0;k<4;k++){for(let i=1;i<2*n;i++){const a=y[(i-1)%n];y[i%n]=Math.min(a+G,Math.max(a-G,y[i%n]))}for(let i=2*n;i>0;i--){const a=y[i%n];y[(i-1)%n]=Math.min(a+G,Math.max(a-G,y[(i-1)%n]))}}y=cyc(y.map(v=>[v]),4).map(v=>v[0]);
 const o=p.map((v,i)=>{const e=Math.min(i,n-i),a=i/n*Math.PI*2;return[v[0],v[1],Math.max(y[i]+.6*noise(6*Math.cos(a)+3,6*Math.sin(a))*smooth(20,50,e)+.35*noise(17*Math.cos(a),17*Math.sin(a))*smooth(20,50,e),LAKE+1.2)]});return{hw,p:[...o,o[0].slice()]}}
const S=JSON.parse(fs.readFileSync(new URL('./layout.json',import.meta.url)));
const stage=circuit(S.stage,4.6),roads=[stage,...S.trails.map(t=>road(t,2.3,{grade:.13,crest:.8}))];
// ---- stream, carved before the roads so that crossings become fords
let st=resample(blur(resample(route(S.stream[0],S.stream[1],{down:true}),2),4),2),sy=st.map(q=>at(...q));for(let i=1;i<sy.length;i++)sy[i]=Math.min(sy[i],sy[i-1]-.004);
const fords=[];const stream=st.map((q,i)=>[q[0],q[1],Math.max(sy[i]-1.1,LAKE-.3)]);
for(const r of roads)for(let i=1;i<r.p.length-1;i++){for(let k=0;k<stream.length;k++){if(Math.hypot(r.p[i][0]-stream[k][0],r.p[i][1]-stream[k][1])<1.6&&!fords.some(f=>Math.hypot(f.x-r.p[i][0],f.z-r.p[i][1])<30)){fords.push({x:r.p[i][0],z:r.p[i][1],k,i,r});break}}}
for(const f of fords){const y=f.r.p[f.i][2]-.35;for(let k=0;k<stream.length;k++){const d=Math.abs(k-f.k)*2;if(d<60)stream[k][2]=stream[k][2]+(y-stream[k][2])*(1-smooth(8,60,d))}
 for(let i=0;i<f.r.p.length;i++){const d=Math.abs(i-f.i)*2;if(d<26)f.r.p[i][2]-=.62*(1-smooth(3,26,d))}}
for(let i=1;i<stream.length;i++)stream[i][2]=Math.min(stream[i][2],stream[i-1][2]);
const field=(p,R,cb)=>{const D=new Map;for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz;
 for(let z=Math.max(0,Math.floor(Math.min(a[1],b[1])+W-R));z<=Math.min(N-1,Math.max(a[1],b[1])+W+R);z++)for(let x=Math.max(0,Math.floor(Math.min(a[0],b[0])+W-R));x<=Math.min(N-1,Math.max(a[0],b[0])+W+R);x++){const px=x-W-a[0],pz=z-W-a[1],t=Math.min(1,Math.max(0,(px*dx+pz*dz)/L)),d=Math.hypot(px-dx*t,pz-dz*t);if(d>R)continue;const k=z*N+x,o=D.get(k);if(!o||d<o[0])D.set(k,[d,a[2]+(b[2]-a[2])*t])}}
 for(const[k,[d,y]]of D)cb(k,d,y)};
const near=new Float32Array(N*N).fill(99),wet=new Float32Array(N*N);
field(stream,22,(k,d,y)=>{const bed=y-.55+.5*Math.min(1,d/2.6)**2;H[k]=Math.min(H[k],Math.max(bed,y-.2+(d-2.6)*.55));wet[k]=Math.max(wet[k],1-smooth(3,16,d))});
// ---- buildings: flat pads beside the stage
const r=rng(5),houses=[];for(const h of S.houses){const p=stage.p,i=Math.min(p.length-3,Math.max(2,h.s/2|0)),tx=p[i+2][0]-p[i-2][0],tz=p[i+2][1]-p[i-2][1],L=Math.hypot(tx,tz),nx=-tz/L*h.side,nz=tx/L*h.side,d=h.d??13;
 const x=p[i][0]+nx*d,z=p[i][1]+nz*d,y=p[i][2]+.25;houses.push({x,z,y,yaw:Math.atan2(-nx,-nz),type:h.type});
 for(let b=-16;b<=16;b++)for(let a=-16;a<=16;a++){const X=Math.round(x+W)+a,Z=Math.round(z+W)+b;if(X<0||Z<0||X>=N||Z>=N)continue;const k=Z*N+X,t=1-smooth(h.type=='factory'?13:7.5,h.type=='factory'?17:14,Math.hypot(a,b));H[k]+=(y-H[k])*t}}
for(const R of [...roads].reverse())field(R.p,34,(k,d,y)=>{const e=Math.max(0,d-R.hw-1.1);let h=Math.min(y+e*1.15,Math.max(y-e*.72,H[k]));const up=H[k]>y+.5;if(up&&d>R.hw)h-=.32*Math.exp(-((d-R.hw-1)**2)/.35);H[k]=d<R.hw+1.1?y-.05*(d/R.hw)**2:h;near[k]=Math.min(near[k],d-R.hw)});
// ---- biomes at 2 m: R tea, G forest, B wet, A field row angle
const B=N/2,bio=Buffer.alloc(B*B*4),slope=(x,z)=>{const a=(at(x+3,z)-at(x-3,z))/6,b=(at(x,z+3)-at(x,z-3))/6;return[a,b,Math.hypot(a,b)]};
const F=64,cells=new Map,cell=(i,j)=>{const k=i*4096+j;if(!cells.has(k)){const x=(i+.5+.38*noise(i*3.7+.5,j*2.9+.3))*F,z=(j+.5+.38*noise(i*2.3+9.5,j*4.1+.7))*F;let a=0,b=0;for(let u=-24;u<=24;u+=12)for(let v=-24;v<=24;v+=12){const s=slope(x+u,z+v);a+=s[0];b+=s[1]}cells.set(k,{x,z,ang:Math.atan2(b,a)})}return cells.get(k)};
let cnt=[0,0,0];for(let j=0;j<B;j++)for(let i=0;i<B;i++){const x=i*2-W,z=j*2-W,k=(j*2)*N+i*2,h=H[k],s=slope(x,z)[2],n=near[k];
 let best=1e9,sec=1e9,ang=0;const ci=Math.floor(x/F),cj=Math.floor(z/F);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const c=cell(ci+a,cj+b),d=Math.hypot(x-c.x,z-c.z);if(d<best){sec=best;best=d;ang=c.ang}else if(d<sec)sec=d}
 const fn=fbm(x/260+4,z/260+8,4)+.9*smooth(.55,.95,s)+.5*wet[k]+.12*smooth(150,220,h);const forest=smooth(.1,.2,fn);
 let tea=(1-smooth(.0,.08,fn))*smooth(.05,.12,s)*(1-smooth(.62,.78,s))*smooth(LAKE+5,LAKE+12,h)*smooth(-.42,-.28,fbm(x/310+40,z/310,3));
 tea*=smooth(2.2,3.6,sec-best)*smooth(3.2,4.6,n);for(const o of houses)if(Math.hypot(o.x-x,o.z-z)<17)tea=0;
 const fo=forest*smooth(1.5,6,n)*(h<LAKE+1?0:1),o=(j*B+i)*4;bio[o]=tea*255;bio[o+1]=fo*255;bio[o+2]=Math.max(wet[k],1-smooth(LAKE+.2,LAKE+3,h))*255;bio[o+3]=Math.round(((ang/Math.PI+1)/2)*255)%256;cnt[tea>.5?0:fo>.5?1:2]++}
// ---- write
let lo=1e9,hi=-1e9;for(const h of H){if(h<lo)lo=h;if(h>hi)hi=h}const q=new Uint16Array(N*N);for(let j=0;j<N;j++){let p=0;for(let i=0;i<N;i++){const v=Math.round((H[j*N+i]-lo)/(hi-lo)*65535);q[j*N+i]=(v-p)&65535;p=v}}
const by=Buffer.from(q.buffer),pl=Buffer.alloc(by.length);for(let i=0;i<N*N;i++){pl[i]=by[i*2];pl[i+N*N]=by[i*2+1]}
fs.mkdirSync('public/world',{recursive:true});fs.writeFileSync('public/world/height.gz.bin',zlib.gzipSync(pl,{level:9}));fs.writeFileSync('public/world/biome.gz.bin',zlib.gzipSync(bio,{level:9}));
const f2=p=>p.map(v=>v.map(a=>+a.toFixed(2)));fs.writeFileSync('public/world/world.json',JSON.stringify({N,lo,hi,lake:LAKE,roads:roads.map(r=>({hw:r.hw,p:f2(r.p)})),stream:f2(stream),fords:fords.map(f=>({x:f.x,z:f.z,road:roads.indexOf(f.r),i:f.i})),houses}));
// ---- preview
const im=Buffer.alloc(B*B*3);for(let j=0;j<B;j++)for(let i=0;i<B;i++){const x=i*2-W,z=j*2-W,k=(j*2)*N+i*2,s=slope(x,z),l=Math.max(.15,Math.min(1.3,.75-s[0]*.9-s[1]*.9)),o=(j*B+i)*4;let c=[120,135,70];if(bio[o]>127)c=[95,170,60];if(bio[o+1]>127)c=[35,80,40];if(H[k]<LAKE)c=[60,110,150];else if(near[k]<1)c=[230,90,40];else if(wet[k]>.95)c=[80,170,220];else if(((H[k]/20)|0)!=((at(x+2,z)/20)|0))c=c.map(v=>v*.7);for(let m=0;m<3;m++)im[(j*B+i)*3+m]=Math.min(255,c[m]*(H[k]<LAKE?1:l))}
const sv=stage.p.filter((_,i)=>i%250==0).map((p,i)=>`<text x="${(p[0]+W)/2}" y="${(p[1]+W)/2}" fill="#fff" stroke="#000" stroke-width=".6" font-size="20" font-family="Arial">${i*.5}</text>`).join('')+houses.map(h=>`<rect x="${(h.x+W)/2-4}" y="${(h.z+W)/2-4}" width="8" height="8" fill="#fff"/>`).join('');
await sharp(im,{raw:{width:B,height:B,channels:3}}).composite([{input:Buffer.from(`<svg width="${B}" height="${B}">${sv}</svg>`)}]).png().toFile('raw/map.png');
console.timeEnd('bake');const gr=stage.p.slice(1).map((p,i)=>Math.abs(p[2]-stage.p[i][2])/2);
console.log('height',lo.toFixed(0),hi.toFixed(0),'roads m',roads.map(r=>r.p.length*2),'maxgrade',Math.max(...gr).toFixed(2),'stream',stream.length*2,'fords',fords.map(f=>[roads.indexOf(f.r),f.i*2]),'tea/forest/open',cnt.map(c=>(c/B/B*100).toFixed(0)+'%'),'KB',fs.readdirSync('public/world').map(f=>f+':'+(fs.statSync('public/world/'+f).size>>10)));
