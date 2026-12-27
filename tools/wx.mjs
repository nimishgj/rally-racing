// time each weather change from the menu: longest blocked frame, program count, errors. usage: wx.mjs url
import {chromium} from 'playwright';const url=process.argv[2]||'http://localhost:5199/';
const b=await chromium.launch({channel:'chrome',args:['--use-angle=metal','--mute-audio']});const p=await b.newPage({viewport:{width:1280,height:720}});const e=[];
p.on('pageerror',x=>e.push(x.message));p.on('console',m=>m.type()==='error'&&e.push(m.text()));
await p.goto(url);await p.waitForFunction(()=>!document.getElementById('load')&&document.querySelector('#wx'),null,{timeout:60000}).catch(x=>e.push('WAIT '+x.message.slice(0,60)));await p.waitForTimeout(1500);
const vals=await p.evaluate(()=>[...document.querySelector('#wx').options].map(o=>o.value));console.log(vals.join());
const seq=[...vals.slice(1),...vals,...vals.slice().reverse()].slice(0,10);
for(const v of seq){const r=await p.evaluate(async v=>{const s=document.querySelector('#wx');let mx=0,l=performance.now(),n=0,on=true,sum=0;const f=()=>{const t=performance.now();mx=Math.max(mx,t-l);l=t;n++;if(on)requestAnimationFrame(f)};requestAnimationFrame(f);const t0=performance.now();s.value=v;s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}));const sync=performance.now()-t0;await new Promise(r=>setTimeout(r,2500));on=false;return{v,handlerMs:Math.round(sync),worstFrame:Math.round(mx),frames:n,progs:window.__g?.r.info.programs.length,tex:window.__g?.r.info.memory.textures}},v);console.log(JSON.stringify(r))}
console.log('errors',JSON.stringify(e));await b.close();
