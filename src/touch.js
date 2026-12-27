// Thumb controls: steer pad on the left; gas, brake and drift on the right; camera, reset and pause on top
export const T={on:false,steer:0,thr:0,brk:0,hb:0};
export function touchControls(act){const $=i=>document.getElementById(i);T.on=true;document.body.classList.add('touch');$('pads').hidden=false;
 const pad=$('steer'),knob=pad.querySelector('i');let id=null;const aim=e=>{const r=pad.getBoundingClientRect(),x=Math.max(-1,Math.min(1,(e.clientX-r.left-r.width/2)/(r.width*.40)));T.steer=Math.abs(x)<.10?0:Math.sign(x)*((Math.abs(x)-.10)/.90)**1.15;knob.style.transform=`translateX(${x*r.width*.33}px)`};
 const off=()=>{id=null;T.steer=0;knob.style.transform='';pad.classList.remove('on')};
 pad.addEventListener('pointerdown',e=>{e.preventDefault();id=e.pointerId;try{pad.setPointerCapture(id)}catch{}pad.classList.add('on');aim(e)});pad.addEventListener('pointermove',e=>{if(e.pointerId===id)aim(e)});for(const n of['pointerup','pointercancel','lostpointercapture'])pad.addEventListener(n,e=>{if(e.pointerId===id)off()});
 // one thumb can slide between gas, brake and drift without lifting
 const ks=[...document.querySelectorAll('#pads [data-k]')],held=new Map,upd=()=>{for(const b of ks){const on=[...held.values()].includes(b);T[b.dataset.k]=on?1:0;b.classList.toggle('on',on)}},hit=e=>{const b=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('[data-k]');return b||null};
 const zone=$('pedals');zone.addEventListener('pointerdown',e=>{const b=hit(e);if(!b)return;e.preventDefault();try{zone.setPointerCapture(e.pointerId)}catch{}held.set(e.pointerId,b);upd()});zone.addEventListener('pointermove',e=>{if(!held.has(e.pointerId))return;const b=hit(e);if(b&&b!==held.get(e.pointerId)){held.set(e.pointerId,b);upd()}});for(const n of['pointerup','pointercancel','lostpointercapture'])zone.addEventListener(n,e=>{if(held.delete(e.pointerId))upd()});
 for(const b of document.querySelectorAll('#pads [data-act]'))b.addEventListener('click',()=>act[b.dataset.act]());
 T.clear=()=>{held.clear();upd();off()};document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault())}
// landscape and full screen where the browser allows it (Android); iPhones just get the turn-your-phone note
export async function wide(){try{if(!document.fullscreenElement)await document.documentElement.requestFullscreen({navigationUI:'hide'});await screen.orientation.lock('landscape')}catch{}}
