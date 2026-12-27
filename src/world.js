// World data: heights, roads, biomes; sampled by physics, vegetation and shaders
import {MANH} from './device.js';import {drop} from './assets.js';import * as THREE from 'three';
import {baseHeight} from './noise.js';
export const N=2048,W=1024,ROADR=17;
const gunzip=async u=>{const r=await fetch(u);if(!r.ok)throw Error('Could not load '+u);let b=await r.arrayBuffer();const h=new Uint8Array(b,0,2);if(h[0]===31&&h[1]===139)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();return new Uint8Array(b)};
const cl=(x,a,b)=>x<a?a:x>b?b:x,sst=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
export async function loadWorld(){
 const [hb,bio,meta]=await Promise.all([gunzip('world/height.gz.bin'),gunzip('world/biome.gz.bin'),fetch('world/world.json').then(r=>r.json())]);
 const H=new Float32Array(N*N),k=(meta.hi-meta.lo)/65535;for(let j=0;j<N;j++){let p=0;for(let i=0;i<N;i++){const q=j*N+i;p=(p+hb[q]+(hb[q+N*N]<<8))&65535;H[q]=meta.lo+p*k}}
 // distance to nearest road centre + half width + position along the road
 const D=new Float32Array(N*N).fill(99),HW=new Float32Array(N*N),RI=new Int16Array(N*N).fill(-1),RS=new Float32Array(N*N);
 meta.roads.forEach((r,ri)=>{const p=r.p;for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1],dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz||1,R=ROADR;
  const x0=Math.max(0,Math.floor(Math.min(a[0],b[0])+W-R)),x1=Math.min(N-1,Math.max(a[0],b[0])+W+R),z0=Math.max(0,Math.floor(Math.min(a[1],b[1])+W-R)),z1=Math.min(N-1,Math.max(a[1],b[1])+W+R);
  for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){const px=x-W-a[0],pz=z-W-a[1],t=cl((px*dx+pz*dz)/L,0,1),d=Math.hypot(px-dx*t,pz-dz*t),q=z*N+x;if(d<R&&d-r.hw<D[q]-HW[q]-.001){D[q]=d;HW[q]=r.hw;RI[q]=ri;RS[q]=(i+t)*2}}}});
 const w={H,D,HW,RI,RS,bio,meta,lake:meta.lake};
 const bil=(A,x,z)=>{x=cl(x+W,0,N-1.001);z=cl(z+W,0,N-1.001);const i=x|0,j=z|0,u=x-i,v=z-j,q=j*N+i;return(A[q]*(1-u)+A[q+1]*u)*(1-v)+(A[q+N]*(1-u)+A[q+N+1]*u)*v};
 w.height=(x,z)=>Math.abs(x)>W-2||Math.abs(z)>W-2?baseHeight(x,z):bil(H,x,z);
 w.roadDist=(x,z)=>Math.abs(x)>W-2||Math.abs(z)>W-2?99:bil(D,x,z);
 w.idx=(x,z)=>(cl(Math.round(z+W),0,N-1))*N+cl(Math.round(x+W),0,N-1);
 w.biome=(x,z)=>{const i=cl(Math.round((x+W)/2),0,1023),j=cl(Math.round((z+W)/2),0,1023);return(j*1024+i)*4};
 // surface detail; must match SURF in terrain.js
 w.pud=(x,z)=>.5+.5*Math.sin(x*.21+2*Math.sin(z*.047))*Math.sin(z*.19+1.7*Math.sin(x*.053));
 w.rut=(x,z,d,hw)=>{const e=(d-.84)/.27,m=sst(.35,.85,w.pud(x,z));return(-(.030+.055*m)*Math.exp(-e*e)-.05*m*Math.exp(-d*d/1.6))*(1-sst(hw-.8,hw+.2,d))};
 w.water=(x,z,d,hw)=>{const e=(d-.84)/.34;return sst(.40,.66,w.pud(x,z)*(.62+.42*Math.exp(-e*e)))*(1-sst(hw-1.2,hw-.2,d))};
 w.surface=(x,z)=>{const q=w.idx(x,z),hw=HW[q]||0,d=w.roadDist(x,z);let y=w.height(x,z);const on=d<hw+.4&&hw>0;if(on)y+=w.rut(x,z,d,hw);const b=w.biome(x,z);return{y,d,hw,on,tea:bio[b]/255,forest:bio[b+1]/255,wet:bio[b+2]/255,puddle:on?w.water(x,z,d,hw):0}};
 w.normal=(x,z,o,e=.6)=>{const a=w.height(x+e,z)-w.height(x-e,z),b=w.height(x,z+e)-w.height(x,z-e);return o.set(-a,2*e,-b).normalize()};
 // stream + lake water level
 const S=meta.stream,sg=new Map;S.forEach((p,i)=>{for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const k=((p[0]/8|0)+a)*4096+(p[1]/8|0)+b;(sg.get(k)||sg.set(k,[]).get(k)).push(i)}});
 w.waterLevel=(x,z)=>{let y=meta.lake;const c=sg.get((x/8|0)*4096+(z/8|0));if(c){let m=49,b=-1;for(const i of c){const d=(S[i][0]-x)**2+(S[i][1]-z)**2;if(d<m){m=d;b=i}}if(b>=0)y=Math.max(y,S[b][2]-.12)}return y};
 // GPU textures
 const ht=new THREE.DataTexture(H,N,N,THREE.RedFormat,THREE.FloatType);ht.minFilter=ht.magFilter=MANH?THREE.NearestFilter:THREE.LinearFilter;ht.needsUpdate=true;
 const nd=new Uint16Array(N*N*4),hf=THREE.DataUtils.toHalfFloat;for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,l=j*N+Math.max(0,i-1),r=j*N+Math.min(N-1,i+1),u=Math.max(0,j-1)*N+i,d=Math.min(N-1,j+1)*N+i;nd[q*4]=hf((H[l]-H[r])/2);nd[q*4+1]=hf((H[u]-H[d])/2);nd[q*4+2]=hf(Math.min(D[q],ROADR));nd[q*4+3]=hf(HW[q]||3)}
 const nt=new THREE.DataTexture(nd,N,N,THREE.RGBAFormat,THREE.HalfFloatType);nt.minFilter=THREE.LinearMipmapLinearFilter;nt.magFilter=THREE.LinearFilter;nt.generateMipmaps=true;nt.anisotropy=4;nt.needsUpdate=true;drop(nt);
 const bt=new THREE.DataTexture(bio,1024,1024,THREE.RGBAFormat);bt.minFilter=bt.magFilter=THREE.LinearFilter;bt.needsUpdate=true;
 Object.assign(w,{ht,nt,bt});return w}
