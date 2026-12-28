// Multiplayer client: room connection, shared race clock, and smooth playback of the other cars
import * as THREE from 'three';
const clk=()=>performance.timeOrigin+performance.now(),cl=(x,a,b)=>x<a?a:x>b?b:x,V3=THREE.Vector3,Q4=THREE.Quaternion;export const COL=['#f2a516','#5fd0c5','#ff7d62','#9db7ff'];
const ss=(k,v)=>{try{if(v===undefined)return sessionStorage.getItem('laterite.'+k);sessionStorage.setItem('laterite.'+k,v)}catch{return null}};
export const myId=()=>{let i=ss('id');if(!i){i=[...crypto.getRandomValues(new Uint8Array(16))].map(b=>b.toString(16).padStart(2,'0')).join('');ss('id',i)}return i};
export class Net{constructor(on){this.on=on;this.room=null;this.code=null;this.off=0;this.best=1e9;this.cars=new Map;this.tries=0}
 now(){return clk()+this.off}
 // time of the frame being drawn; steadier than reading the clock halfway through it
 frame(n){this.ft=performance.timeOrigin+n}
 fnow(){const c=clk();return(this.ft&&Math.abs(c-this.ft)<120?this.ft:c)+this.off}
 // a request can stall on a poor connection: give up after 7 s and ask again
 async create(){for(let i=0;;i++)try{const r=await fetch('/api/rooms',{method:'POST',signal:AbortSignal.timeout(7000)});if(!r.ok)throw Error('create');return(await r.json()).code}catch(e){if(i>=2)throw e;await new Promise(r=>setTimeout(r,500))}}
 join(code,me){this.leave(true);this.code=code;this.me=me;this.tries=0;this.open()}
 open(){clearTimeout(this.again);clearInterval(this.watch);this.rx=performance.now();const w=this.ws=new WebSocket(`${location.protocol==='https:'?'wss':'ws'}://${location.host}/api/rooms/${this.code}/ws`);w.binaryType='arraybuffer';
  w.onopen=()=>{if(w!==this.ws)return;this.best=1e9;w.send(JSON.stringify({t:'hi',id:myId(),...this.me}));let n=0;const p=()=>{if(w!==this.ws||w.readyState!==1)return;w.send(JSON.stringify({t:'ping',c:performance.now()}));setTimeout(p,++n<6?250:this.room?.phase==='race'?2000:15000)};p()};
  // a dead network often says nothing: no answer for a while means reconnect
  this.watch=setInterval(()=>{if(w!==this.ws)return;const q=performance.now()-this.rx;if(w.readyState===2||(w.readyState===0&&q>10000)||(w.readyState===1&&q>(this.room?.phase==='race'?5500:34000)))this.redo(w)},700);
  w.onmessage=e=>{if(w!==this.ws)return;this.rx=performance.now();if(typeof e.data!=='string')return this.pos(new DataView(e.data));const m=JSON.parse(e.data);
   if(m.t==='pong'){const rt=performance.now()-m.c;this.rtt=rt;if(rt<this.best+4){this.best=Math.min(this.best,rt);this.off=m.s+rt/2-clk()}}
   else if(m.t==='err'){this.ws=null;this.code=null;this.room=null;this.on.err(m.why)}
   else if(m.t==='room'){if(this.best>1e8)this.off=m.now-clk();this.tries=0;const old=this.room;this.room=m;this.on.room(m,old)}};
  w.onclose=e=>{if(w!==this.ws||!this.code)return;if(e.code===4001||e.code===4000){this.ws=null;this.code=null;this.room=null;return this.on.err(e.code===4000?e.reason:'replaced')}this.redo(w)}}
 redo(w){clearInterval(this.watch);if(w!==this.ws||!this.code)return;w.onmessage=w.onclose=w.onopen=null;try{w.close()}catch{}if(++this.tries>8){this.ws=null;this.code=null;this.room=null;return this.on.err('lost')}this.on.wait();this.again=setTimeout(()=>{if(w===this.ws&&this.code)this.open()},Math.min(4000,400*this.tries))}
 // back from another app: reconnect straight away instead of waiting for the next retry
 nudge(){if(this.code&&this.ws&&this.ws.readyState>1){this.tries=0;this.open()}}
 say(o){if(this.ws?.readyState===1)this.ws.send(JSON.stringify(o))}
 leave(quiet){clearTimeout(this.again);clearInterval(this.watch);const w=this.ws;this.ws=null;this.code=null;this.room=null;if(w){try{if(w.readyState===1)w.send('{"t":"bye"}');w.close()}catch{}}for(const s of[...this.cars.keys()])this.drop(s)}
 get host(){return!!this.room&&this.room.you===this.room.host}
 // 42 bytes: slot, flags, steer, time, position, rotation, velocity, distance
 send(S,dist,behind=0){if(this.ws?.readyState!==1||this.ws.bufferedAmount>2000)return;const d=new DataView(new ArrayBuffer(42)),p=S.pos,q=S.quat,v=S.vel;d.setUint8(1,(S.brk>.05?1:0)|(S.hb>.3?2:0));d.setInt16(2,S.steer*30000);d.setFloat64(4,this.fnow()-behind);d.setFloat32(12,p.x);d.setFloat32(16,p.y);d.setFloat32(20,p.z);[q.x,q.y,q.z,q.w].forEach((x,i)=>d.setInt16(24+i*2,x*32767));[v.x,v.y,v.z].forEach((x,i)=>d.setInt16(32+i*2,cl(x*200,-32767,32767)));d.setFloat32(38,dist);this.ws.send(d)}
 pos(d){if(d.byteLength!==42)return;const s=d.getUint8(0),c=this.car(s),n=this.now(),t=d.getFloat64(4),a={t,f:d.getUint8(1),st:d.getInt16(2)/30000,p:new V3(d.getFloat32(12),d.getFloat32(16),d.getFloat32(20)),q:new Q4(d.getInt16(24),d.getInt16(26),d.getInt16(28),d.getInt16(30)).normalize(),v:new V3(d.getInt16(32),d.getInt16(34),d.getInt16(36)).divideScalar(200),d:d.getFloat32(38)};
  if(![a.t,a.p.x,a.p.y,a.p.z,a.q.w,a.d].every(Number.isFinite)||Math.abs(t-n)>8000)return;const B=c.b;if(B.length&&t<=B[B.length-1].t)return;B.push(a);if(B.length>40)B.shift();c.d=a.d;c.seen=n;
  // play back just far enough behind to hide this player's network jitter
  c.want=Math.max(cl(n-t+85,95,900),c.want-1.2)}
 car(s){let c=this.cars.get(s);if(!c)this.cars.set(s,c={slot:s,b:[],lag:150,want:150,d:-99,seen:0,pos:new V3,quat:new Q4,vel:new V3,rot:0,vis:false,o:null,st:0,f:0});return c}
 drop(s){const c=this.cars.get(s);if(c){this.cars.delete(s);this.on.gone(c)}}
 fresh(){for(const c of this.cars.values()){c.b=[];c.d=-99;c.seen=0;c.vis=false;c.lag=c.want=150}}
 // distance driven, brought forward by the time the message took
 dist(s){const c=this.cars.get(s);return c&&c.b.length?c.d+c.b[c.b.length-1].v.length()*cl((this.now()-c.b[c.b.length-1].t)/1000,0,.6):-99}
 // where is each car right now?
 play(dt){const n=this.fnow();for(const c of this.cars.values()){const B=c.b;
   // change the delay gradually: the car drives a touch faster or slower instead of jumping
   {const e=c.want-c.lag;c.lag=Math.abs(e)>350?c.want:c.lag+cl(e,-dt*45,dt*110)}c.vis=B.length>1&&n-c.seen<3000;if(!c.vis)continue;const t=n-c.lag;let i=B.length-1;while(i>0&&B[i].t>t)i--;const a=B[i],b=B[i+1];
  if(b&&t>=a.t){const T=(b.t-a.t)/1000,u=cl((t-a.t)/(b.t-a.t),0,1);if(a.p.distanceTo(b.p)>12+T*70){c.pos.copy(b.p);c.quat.copy(b.q)}else{const u2=u*u,u3=u2*u;c.pos.copy(a.p).multiplyScalar(2*u3-3*u2+1).addScaledVector(a.v,(u3-2*u2+u)*T).addScaledVector(b.p,-2*u3+3*u2).addScaledVector(b.v,(u3-u2)*T);c.quat.copy(a.q).slerp(b.q,u)}c.vel.copy(a.v).lerp(b.v,u);c.st=a.st+(b.st-a.st)*u}
  else{const e=cl((t-a.t)/1000,0,.35);c.pos.copy(a.p).addScaledVector(a.v,e);c.quat.copy(a.q);c.vel.copy(a.v);c.st=a.st}c.f=a.f;c.rot+=c.vel.length()*dt}}
}
