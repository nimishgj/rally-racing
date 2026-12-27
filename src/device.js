// What are we running on? Picks the graphics level and asset set before anything loads, and makes downloads survive a flaky connection
const qs=new URLSearchParams(location.search),read=k=>{try{return JSON.parse(localStorage.getItem('laterite.'+k))}catch{return null}},write=(k,v)=>{try{localStorage.setItem('laterite.'+k,JSON.stringify(v))}catch{}};
export const TOUCH=qs.has('touch')||matchMedia('(pointer:coarse)').matches;
const L=['high','med','low','lite'],saved=read('opt')?.gfx;let g=L.includes(qs.get('gfx'))?qs.get('gfx'):L.includes(saved)?saved:TOUCH?'lite':'high';
// a phone that died while loading last time goes back to the lightest setting instead of dying again
if(TOUCH){if(read('booting'))g='lite';write('booting',1)}
export const booted=()=>write('booting',0);
export const GFX=g,LITE=g==='lite',DIR=LITE?'lite/':'assets/';
// smooth sampling of 32-bit height maps is missing on many phones; blend by hand there
export const MANH=LITE||(()=>{try{const c=document.createElement('canvas').getContext('webgl2'),ok=!!c.getExtension('OES_texture_float_linear');c.getExtension('WEBGL_lose_context')?.loseContext();return !ok}catch{return false}})();
export const dl={bytes:0};const net=globalThis.fetch.bind(globalThis);let busy=0;const wait=[];
const turn=()=>busy<6?(busy++,Promise.resolve()):new Promise(r=>wait.push(r)),done=()=>{const n=wait.shift();n?n():busy--};
const get=async u=>{await turn();try{for(let i=0;;i++){try{const r=await net(u,{signal:AbortSignal.timeout?.(90000)});if(!r.ok)throw Error(r.status+' '+u);const b=await r.blob();dl.bytes+=b.size;return new Response(b,{status:200,headers:{'content-type':b.type}})}catch(e){if(i>=5)throw Object.assign(Error('download'),{net:true,cause:e});await new Promise(r=>setTimeout(r,[400,1000,2000,4000,6000][i]))}}}finally{done()}};
globalThis.fetch=(u,o)=>{const s=typeof u==='string'?u:u.url;return /^(blob|data):/.test(s)||(o&&o.method&&o.method!=='GET')?net(u,o):get(s)};
// rejects when a texture that nobody awaits can't be downloaded
export let fail;export const lost=new Promise((_,r)=>fail=r);lost.catch(()=>{});
