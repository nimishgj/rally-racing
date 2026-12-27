// Seeded gradient noise + the analytic base terrain. Shared by the bake tool and the game (distant hills).
export function rng(seed){let s=seed>>>0;return()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const P=new Uint8Array(512);{const r=rng(9157),a=[...Array(256).keys()];for(let i=255;i>0;i--){const j=r()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}for(let i=0;i<512;i++)P[i]=a[i&255]}
const G=[];for(let i=0;i<16;i++)G.push([Math.cos(i*Math.PI/8),Math.sin(i*Math.PI/8)]);
export function noise(x,y){const X=Math.floor(x),Y=Math.floor(y),u=x-X,v=y-Y,a=X&255,b=Y&255;
 const g=(i,j,p,q)=>{const k=G[P[P[(a+i)&255]+((b+j)&255)]&15];return k[0]*p+k[1]*q};
 const s=u*u*u*(u*(u*6-15)+10),t=v*v*v*(v*(v*6-15)+10);
 const n0=g(0,0,u,v),n1=g(1,0,u-1,v),n2=g(0,1,u,v-1),n3=g(1,1,u-1,v-1);
 return((n0+(n1-n0)*s)*(1-t)+(n2+(n3-n2)*s)*t)*1.5}
export function fbm(x,y,o=4,g=.5){let a=1,s=0,n=0;for(let i=0;i<o;i++){s+=a*noise(x+i*17.3,y-i*9.1);n+=a;a*=g;x*=2.03;y*=2.03}return s/n}
export const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
export const LAKE=14;
export function baseHeight(x,z){
 const wx=x+90*noise(x/420,z/420+7),wz=z+90*noise(x/420+31,z/420);
 let h=78+95*fbm(wx/820+3.1,wz/820+1.7,3,.42);
 const q=noise(wx/640+11,wz/640+5),r=1-Math.sqrt(q*q+.025);h+=78*r*r*smooth(-.35,.5,noise(wx/1100+2,wz/1100+9));
 h+=17*fbm(x/170,z/170,3,.5)+2.2*fbm(x/34,z/34,3,.5);
 const d=Math.hypot(x-250,(z-120)*1.25);h-=95*Math.exp(-(d*d)/(2*230*230));       // lake basin
 const e=Math.max(Math.abs(x),Math.abs(z));h+=smooth(820,1500,e)*(90+110*fbm(x/700+5,z/700,3)); // enclosing ridges
 const f=Math.hypot(x,z);h+=smooth(1500,5200,f)*(230+330*Math.max(0,fbm(x/1500,z/1500+3,4)+.25));
 return h<LAKE-9?LAKE-9+(h-LAKE+9)*.08:h}
