// CDLOD terrain with a single layered mud/grass/rock material, ruts, puddles with screen-space reflections, and tea rows
import {DIR,LITE,MANH} from './device.js';import {drop} from './assets.js';import * as THREE from 'three';
import {N,W} from './world.js';import {baseHeight} from './noise.js';
export const G={time:{value:0},wind:{value:1},carPos:{value:new THREE.Vector3()},carFwd:{value:new THREE.Vector2(0,-1)},prevCol:{value:null},prevDepth:{value:null},prevVP:{value:new THREE.Matrix4()},prevIVP:{value:new THREE.Matrix4()},ssr:{value:1},rain:{value:1},skyTint:{value:new THREE.Color(.62,.68,.74)},tHeight:{value:null},tNorm:{value:null},tBio:{value:null},tTrack:{value:null},tOcc:{value:null},tSun:{value:null},sunK:{value:0},sunC:{value:new THREE.Vector2},sunT:{value:new THREE.Color(0,0,0)},drip:{value:1},tNz:{value:(()=>{let q=9;const b=new Uint8Array(4096).map(()=>(q=(q*16807)%2147483647)&255),t=new THREE.DataTexture(b,64,64,THREE.RedFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t})()},trackC:{value:new THREE.Vector4(0,0,1/96,0)}};
export const SURF=/*glsl*/`
uniform sampler2D tHeight,tNorm,tBio;uniform float time;
vec2 wuv(vec2 p){return (p+${W}.+.5)/${N}.;}float hT(vec2 u){${MANH?'vec2 p=u*2048.-.5,f=p-floor(p);ivec2 i=clamp(ivec2(floor(p)),0,2047),j=min(i+1,2047);return mix(mix(texelFetch(tHeight,i,0).r,texelFetch(tHeight,ivec2(j.x,i.y),0).r,f.x),mix(texelFetch(tHeight,ivec2(i.x,j.y),0).r,texelFetch(tHeight,j,0).r,f.x),f.y);':'return textureLod(tHeight,u,0.).r;'}}
float pudN(vec2 p){return .5+.5*sin(p.x*.21+2.*sin(p.y*.047))*sin(p.y*.19+1.7*sin(p.x*.053));}
float rutH(vec2 p,float d,float hw){float e=(d-.84)/.27,m=smoothstep(.35,.85,pudN(p));return(-(.030+.055*m)*exp(-e*e)-.05*m*exp(-d*d/1.6))*(1.-smoothstep(hw-.8,hw+.2,d));}
float pudW(vec2 p,float d,float hw){float e=(d-.84)/.34;return smoothstep(.40,.66,pudN(p)*(.62+.42*exp(-e*e)))*(1.-smoothstep(hw-1.2,hw-.2,d));}
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
`;
export async function layerArrays(){const S=LITE?512:1024,L=6,mk=async(s,srgb)=>{const d=new Uint8Array(S*S*4*L);await Promise.all([...Array(L).keys()].map(async i=>{const b=await createImageBitmap(await(await fetch(`${DIR}g${i}_${s}.webp`)).blob(),{colorSpaceConversion:'none'}),c=new OffscreenCanvas(S,S),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(b,0,0);d.set(x.getImageData(0,0,S,S).data,i*S*S*4)}));
 const t=new THREE.DataArrayTexture(d,S,S,L);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return drop(t)};return Promise.all([mk('d',true),mk('n',false)])}
export function groundMaterial(tD,tN){
 const m=new THREE.MeshStandardMaterial({roughness:1,metalness:0,envMapIntensity:1});m.customProgramCacheKey=()=>'ground';
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,G,{tD:{value:tD},tN:{value:tN}});
 s.vertexShader='attribute vec4 iP;varying vec3 vW;'+SURF+s.vertexShader.replace('#include <beginnormal_vertex>',`
 vec2 g=position.xz;float sz=iP.z,sp=sz/64.;vec2 wp=iP.xy+g*sz;float dc=distance(cameraPosition,vec3(wp.x,hT(wuv(wp)),wp.y));float mk=clamp((dc/(iP.w)-.62)/.3,0.,1.);
 vec2 fr=fract(g*32.)*2./64.;wp-=fr*sz*mk; // CDLOD morph
 vec4 nd=textureLod(tNorm,wuv(wp),0.);float hh=hT(wuv(wp));if(sp<.8)hh+=rutH(wp,nd.z,nd.w);
 vec3 objectNormal=normalize(vec3(nd.x,1.,nd.y));`).replace('#include <begin_vertex>','vec3 transformed=vec3(wp.x,hh,wp.y);vW=transformed;');
 s.fragmentShader=`varying vec3 vW;uniform sampler2DArray tD,tN;uniform sampler2D prevCol,prevDepth,tTrack,tOcc;uniform mat4 prevVP,prevIVP;uniform float ssr,rain,drip;uniform vec3 carPos,skyTint;uniform vec2 carFwd;uniform vec4 trackC;
 vec3 gN;float gR,gPud,gAO;`+SURF+`
 vec4 lay(vec2 uv,float l,out vec3 n){vec3 c=texture(tD,vec3(uv,l)).rgb;vec3 t=texture(tN,vec3(uv,l)).rgb;n=vec3(t.xy*2.-1.,1.);n.y=-n.y;return vec4(c,t.b);}
 vec4 refl(vec3 p,vec3 r){vec2 lu=vec2(0);float seen=0.;float t=.25,pt=.1;for(int i=0;i<28;i++){vec3 q=p+r*t;vec4 c=prevVP*vec4(q,1.);if(c.w<=0.)break;vec3 s=c.xyz/c.w*.5+.5;if(s.x<0.||s.x>1.||s.y<0.||s.y>1.)break;float z=textureLod(prevDepth,s.xy,0.).r;if(z<1.&&z<s.z){vec4 w=prevIVP*vec4(s.xy*2.-1.,z*2.-1.,1.);w/=w.w;float dd=distance(w.xyz,q);if(seen<.5){lu=s.xy;seen=1.;}if(dd<1.1+t*.45){float a=pt,b=t;for(int k=0;k<4;k++){float m=(a+b)*.5;vec4 cm=prevVP*vec4(p+r*m,1.);vec3 sm=cm.xyz/cm.w*.5+.5;if(textureLod(prevDepth,sm.xy,0.).r<sm.z){b=m;s=sm;}else a=m;}vec2 e=smoothstep(0.,.12,s.xy)*smoothstep(0.,.12,1.-s.xy);return vec4(min(textureLod(prevCol,s.xy,0.).rgb,vec3(4.)),e.x*e.y);}}pt=t;t*=1.24;t+=.05;}if(seen>.5){vec2 e=smoothstep(0.,.12,lu)*smoothstep(0.,.12,1.-lu);return vec4(min(textureLod(prevCol,lu,0.).rgb,vec3(4.)),e.x*e.y*.85);}return vec4(0);}
 float ripple(vec2 p,float t){float s=0.;for(int k=0;k<2;k++){vec2 c=floor(p),f=fract(p)-.5;float h=hash(c+float(k)*7.7),tt=fract(t*1.3+h);vec2 o=(vec2(hash(c+3.1),hash(c+9.4))-.5)*.5;float d=length(f-o);s+=sin((d-tt*.5)*60.)*smoothstep(.06,.0,abs(d-tt*.5))*(1.-tt);p=p*1.31+4.7;}return s;}
 `+s.fragmentShader.replace('#include <map_fragment>',`
 vec2 P=vW.xz;float dist=length(vViewPosition);vec4 nd=texture2D(tNorm,wuv(P));float d=nd.z,hw=nd.w;vec3 bn=normalize(vec3(nd.x,1.,nd.y));float slope=1.-bn.y;
 vec4 bi=texture2D(tBio,(P+${W}.)/2048.+.5/1024.);float ang=(texelFetch(tBio,ivec2((P+${W}.)/2.+.5),0).a*255./256.*2.-1.)*3.14159265;
 float nz=vn(P*.9)*.6+vn(P*3.7)*.4,big=vn(P*.045)*.6+vn(P*.013+9.)*.4;
 float wr=1.-smoothstep(hw-.55,hw+.55,d+(nz-.5)*1.5);
 float mid=smoothstep(.5,.1,d)*smoothstep(.45,.7,vn(P*.33))*.55; // grassy crown
 float bank=(1.-wr)*max(smoothstep(.13,.24,slope+(nz-.5)*.1)*(1.-smoothstep(hw+3.,hw+15.,d)),1.-smoothstep(hw+.2,hw+1.5,d+(nz-.5)*1.6));
 float rock=(1.-wr)*smoothstep(.27,.40,slope+(nz-.5)*.12)*(1.-bank*.8);
 float rest=(1.-wr)*(1.-bank)*(1.-rock),fo=rest*smoothstep(.3,.7,bi.g+(nz-.5)*.4),te=(rest-fo)*smoothstep(.35,.65,bi.r),gr=rest-fo-te;gr+=wr*mid;wr*=1.-mid;{float lf=wr*smoothstep(.22,.6,bi.g)*smoothstep(1.6,hw-.4,d+(nz-.5)*2.2)*smoothstep(.42,.62,vn(P*1.3+4.));fo+=lf*.8;wr-=lf*.8;}
 float ws[6];ws[0]=wr;ws[1]=bank;ws[2]=te;ws[3]=gr;ws[4]=fo;ws[5]=rock;
 vec3 col=vec3(0),nn=vec3(0);float hs=0.,hv=0.;float far=smoothstep(25.,90.,dist);
 vec2 side=abs(bn.x)>abs(bn.z)?P.yx:P;vec2 uvR=vec2(side.x,vW.y)*.22;
 for(int i=0;i<6;i++){if(ws[i]<.015)continue;float sc=i==0?.36:i==1?.42:.38;vec2 uv=i==5?uvR:(i==1&&slope>.16)?vec2(side.x,vW.y)*.4:P*sc;vec3 n1;vec4 a=lay(uv,float(i),n1);if(far>.0){vec3 n2;vec4 b=lay(uv*.17+.31,float(i),n2);a=mix(a,b,far*.75);n1=mix(n1,n2,far*.6);}
  float w=ws[i]*(.12+a.a*a.a*1.6);w*=w;col+=a.rgb*w;nn+=n1*w;hv+=a.a*w;hs+=w;}
 col/=hs;nn/=hs;hv/=hs;
 // colour grading per biome: saturated laterite, lush monsoon greens
 float gl=dot(col,vec3(.3,.6,.1));float bl2=vn(P*.17+31.)*.6+vn(P*.61+7.)*.4;vec3 later=mix(vec3(.385,.158,.068),vec3(.235,.097,.045),clamp(big*.7+(bl2-.5)*.9+.1,0.,1.));
 {float ct=clamp((gl-.16)*1.9+.16,.03,.6);vec3 tx=col*(ct/max(gl,.02));col=mix(col,mix(tx*vec3(1.18,.92,.78),later*(ct*4.2+.22),.60),clamp(wr+bank*.9,0.,1.));}
 vec3 lush=mix(vec3(.070,.120,.026),vec3(.150,.165,.050),clamp(big*.8+(bl2-.5)*.7,0.,1.));col=mix(col,lush*(gl*5.+.35),gr*.8);col=mix(col,mix(vec3(.105,.062,.034),vec3(.060,.066,.028),smoothstep(.35,.7,bl2))*(gl*4.5+.4),fo*.8);col=mix(col,col*vec3(.8,.85,.7),rock);
 // tea rows
 vec2 dr=vec2(cos(ang),sin(ang));float u=dot(P,dr)/1.55,fw=fwidth(u);float row=abs(fract(u)-.5)*2.;float hedge=1.-smoothstep(.62-fw,.80+fw,row);hedge=mix(hedge,.78,smoothstep(.35,.9,fw));float tuft=vn(P*5.)*.5+vn(P*13.)*.5;
 vec3 tea=mix(vec3(.060,.135,.020),vec3(.135,.235,.035),tuft*.6+big*.4)*(.8+.35*vn(P*.021));float tf=te*smoothstep(20.,60.,dist)*hedge;col=mix(col,tea,tf);col*=1.-.55*te*(1.-hedge)*smoothstep(15.,50.,dist);
 // wetness, ruts and puddles
 float rx=.06;vec2 rg=vec2(rutH(P+vec2(rx,0),texture2D(tNorm,wuv(P+vec2(rx,0))).z,hw)-rutH(P-vec2(rx,0),texture2D(tNorm,wuv(P-vec2(rx,0))).z,hw),rutH(P+vec2(0,rx),texture2D(tNorm,wuv(P+vec2(0,rx))).z,hw)-rutH(P-vec2(0,rx),texture2D(tNorm,wuv(P-vec2(0,rx))).z,hw))/(2.*rx);
 float road=1.-smoothstep(hw-.3,hw+.6,d);float wet=clamp(.55+.45*road+bi.b*.5,0.,1.);float e2=(d-.84)/.3;float churn=exp(-e2*e2)*road;col*=1.-.32*churn;
 vec2 tuv=(P-trackC.xy)*trackC.z+.5;float trk=(tuv.x>0.&&tuv.x<1.&&tuv.y>0.&&tuv.y<1.)?texture2D(tTrack,tuv).r:0.;col*=1.-.45*trk*(1.-far);
 float lev=pudW(P,d,hw)*1.25+(.45-hv)*.62*road-.25*trk+(vn(P*1.7+3.)-.5)*.34*road+(vn(P*5.3)-.5)*.12*road;gPud=smoothstep(.42,.60,lev)*road*rain;float damp=smoothstep(.12,.45,lev)*road;
 col*=mix(1.,.62,wet*.7);col*=1.-.35*damp;
 col=mix(col,vec3(.150,.068,.038)*(.75+.3*nz),gPud*.86);
 if(dist<14.&&road>.05){vec3 n3;vec4 mc=lay(P*1.45+.13,0.,n3);float k3=road*(1.-smoothstep(5.,14.,dist));nn+=n3*vec3(1.,1.,0.)*.55*k3;hv=mix(hv,hv*.6+mc.a*.5,k3);col*=mix(1.,.72+mc.a*.62,k3);}
 float str=mix(1.75+.8*road,.8,far)*(1.-gPud);vec3 T=normalize(vec3(bn.y,-bn.x,0.)),Bt=normalize(vec3(0.,-bn.z,bn.y));
 gN=normalize(bn+(T*nn.x+Bt*nn.y)*str*.75-vec3(rg.x,0.,rg.y)*(1.-gPud)*1.4);
 if(gPud>.01&&dist<60.){vec2 rp=P*3.2;float e=.02;float r0=ripple(rp,time),r1=ripple(rp+vec2(e,0),time),r2=ripple(rp+vec2(0,e),time);float rf=drip*(1.-smoothstep(3.,13.,dist));gN=normalize(mix(gN,normalize(vec3(-(r1-r0)*.75*rf,1.,-(r2-r0)*.75*rf)+rf*vec3((vn(P*2.+time)-.5)*.02,0.,(vn(P*2.3-time)-.5)*.02)),gPud));}
 gR=mix(mix(.95,.50,wet*(.45+.55*road)),.30,damp*.75);gR=mix(gR+.12*(1.-hv),.035,gPud);gR=mix(gR,.75,tf);gR=clamp(gR,.03,1.);
 gAO=mix(.55+.45*smoothstep(.1,.6,hv),1.,gPud);
 // soft contact shadow of the car
 vec2 cp=P-carPos.xz;vec2 cl=vec2(dot(cp,vec2(-carFwd.y,carFwd.x)),dot(cp,carFwd));vec2 cq=abs(cl)-vec2(.62,1.62);float cd=length(max(cq,0.))+min(max(cq.x,cq.y),0.);float hgt=max(0.,carPos.y-vW.y);gAO*=mix(1.,smoothstep(-.35,.55+hgt*.6,cd),.88/(1.+hgt*hgt*2.));
 gAO*=1.-.18*fo;{float tc=texture2D(tOcc,(P+1024.)/2048.).r;gAO*=1.-.50*tc;col*=1.-.15*tc;}diffuseColor.rgb=col;`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;')
 .replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')
 .replace('#include <aomap_fragment>',`reflectedLight.indirectDiffuse*=gAO;reflectedLight.directDiffuse*=mix(gAO,1.,.4);reflectedLight.indirectSpecular*=mix(gAO,1.,gPud*.5);{vec3 Rv=reflect(normalize(vW-cameraPosition),gN);reflectedLight.indirectSpecular*=mix(.22,1.,smoothstep(.04,.42,Rv.y));}
 if(gPud>.02&&ssr>.5&&dist<90.){vec3 V=normalize(vW-cameraPosition),R=reflect(V,gN);R.y=abs(R.y)+.01;float F=.02+.98*pow(1.-max(dot(-V,gN),0.),5.);vec4 r=refl(vW+vec3(0,.03,0),normalize(R));float mud=.62+.30*vn(vW.xz*.8+time*.05);reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,r.rgb*F,r.a*gPud);reflectedLight.indirectSpecular*=mix(1.,mud*.78,gPud);}`)};
 return m}
// sunlight reaching any point: hill shadows everywhere, tree shadows past the shadow map, drifting cloud
export function sunlit(scene){const F=THREE.ShaderChunk.lights_fragment_begin,k='getDirectionalLightInfo( directionalLight, directLight );';if(!F.includes(k))throw Error('light chunk changed');const L=F.replace(k,k+'\n directLight.color*=sunVis();'),seen=new Set;
 scene.traverse(o=>{const m=o.material;if(!m||!m.isMeshStandardMaterial||seen.has(m))return;seen.add(m);const f=m.onBeforeCompile,key=m.customProgramCacheKey.call(m)+'S';m.customProgramCacheKey=()=>key;m.onBeforeCompile=(s,r)=>{f.call(m,s,r);for(const n of['tSun','sunK','sunC'])s.uniforms[n]=G[n];if(!s.uniforms.time)s.uniforms.time=G.time;s.uniforms.sunTm=G.time;
  s.fragmentShader=s.fragmentShader.replace('#include <fog_pars_fragment>',`#include <fog_pars_fragment>
  uniform sampler2D tSun;uniform float sunK,sunTm;uniform vec2 sunC;float sunVis(){
  #ifdef USE_FOG
  if(sunK<.01)return 1.;vec2 s=texture2D(tSun,(vFw.xz+1024.)/2048.).rg;float a=smoothstep(-.2,2.,s.g-vFw.y),b=smoothstep(-.2,1.6,s.r-vFw.y)*smoothstep(32.,44.,distance(vFw.xz,sunC))*.88;float c=sin(vFw.x*.011+sunTm*.06+1.7*sin(vFw.z*.007))*sin(vFw.z*.013+1.3*sin(vFw.x*.006+sunTm*.02));return 1.-sunK*max(max(a,b),.50*smoothstep(.5,.9,c));
  #else
  return 1.;
  #endif
  }`).replace('#include <lights_fragment_begin>',L)}})}
export class Terrain{
 constructor(world,mat){this.w=world;const q=64,g=new THREE.InstancedBufferGeometry(),v=[],ix=[];for(let j=0;j<=q;j++)for(let i=0;i<=q;i++)v.push(i/q,0,j/q);for(let j=0;j<q;j++)for(let i=0;i<q;i++){const a=j*(q+1)+i;(i+j)&1?ix.push(a,a+q+1,a+1,a+1,a+q+1,a+q+2):ix.push(a,a+q+1,a+q+2,a,a+q+2,a+1)}
  g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix);this.max=500;this.a=new THREE.InstancedBufferAttribute(new Float32Array(this.max*4),4);this.a.setUsage(THREE.DynamicDrawUsage);g.setAttribute('iP',this.a);this.g=g;
  this.mesh=new THREE.Mesh(g,mat);this.mesh.frustumCulled=false;this.mesh.receiveShadow=true;
  // node bounds pyramid
  this.mm=[];let s=32,n=N/s,A=new Float32Array(n*n*2);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=1e9,b=-1e9;for(let y=0;y<=s;y+=2)for(let x=0;x<=s;x+=2){const h=world.H[Math.min(N-1,j*s+y)*N+Math.min(N-1,i*s+x)];if(h<a)a=h;if(h>b)b=h}A[(j*n+i)*2]=a-1;A[(j*n+i)*2+1]=b+1}this.mm[32]=A;
  while(n>1){const p=A,m=n;n>>=1;s*=2;A=new Float32Array(n*n*2);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=1e9,b=-1e9;for(const[x,y]of[[0,0],[1,0],[0,1],[1,1]]){const k=((j*2+y)*m+i*2+x)*2;a=Math.min(a,p[k]);b=Math.max(b,p[k+1])}A[(j*n+i)*2]=a;A[(j*n+i)*2+1]=b}this.mm[s]=A}
  this.box=new THREE.Box3;this.detail=1}
 update(cam,fr){let c=0;const P=cam.position,a=this.a.array,rec=(x,z,s)=>{const k=Math.max(32,s),i=(x+W)/k|0,j=(z+W)/k|0,n=N/k,m=this.mm[k],o=(Math.min(n-1,j)*n+Math.min(n-1,i))*2;this.box.min.set(x,m[o],z);this.box.max.set(x+s,m[o+1],z+s);if(!fr.intersectsBox(this.box))return;
   const dx=Math.max(x-P.x,0,P.x-x-s),dz=Math.max(z-P.z,0,P.z-z-s),dy=Math.max(m[o]-P.y,0,P.y-m[o+1]),d=Math.hypot(dx,dy,dz),R=s*1.7*this.detail;
   if(s>16&&d<R){const h=s/2;rec(x,z,h);rec(x+h,z,h);rec(x,z+h,h);rec(x+h,z+h,h)}else if(c<this.max){a[c*4]=x;a[c*4+1]=z;a[c*4+2]=s;a[c*4+3]=s*2*1.7*this.detail;c++}};
  for(let z=-W;z<W;z+=512)for(let x=-W;x<W;x+=512)rec(x,z,512);this.g.instanceCount=c;this.a.needsUpdate=true}}
export function distantHills(){const rad=[1000,1040,1100,1180,1290,1430,1600,1820,2100,2450,2900,3500,4300,5400],seg=360,v=[],c=[],ix=[];
 const sq=(a,r)=>{const x=Math.cos(a),z=Math.sin(a),k=r<1500?1/Math.max(Math.abs(x),Math.abs(z)):1+(1/Math.max(Math.abs(x),Math.abs(z))-1)*Math.max(0,1-(r-1430)/900);return[x*r*k,z*r*k]};
 rad.forEach((r,j)=>{for(let i=0;i<=seg;i++){const[x,z]=sq(i/seg*Math.PI*2,r),h=baseHeight(x,z);v.push(x,h-(j==0?9:j==1?.5:0),z);const t=.5+.5*Math.sin(x*.011+2*Math.sin(z*.007));c.push(.05+.03*t,.095+.045*t,.03+.012*t)}});
 for(let j=0;j<rad.length-1;j++)for(let i=0;i<seg;i++){const a=j*(seg+1)+i;ix.push(a,a+1,a+seg+1,a+1,a+seg+2,a+seg+1)}
 const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9,side:THREE.DoubleSide}));m.frustumCulled=false;return m}
