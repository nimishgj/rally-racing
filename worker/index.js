// Multiplayer rooms. One Durable Object per room code: keeps the player list, starts races, relays car positions, collects finish times.
import {DurableObject} from 'cloudflare:workers';
const CH='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',MAX=4,CARS=['jeep-olive','jeep-sand','jeep-red','hatch'],WX=['rain','pour','mist','sun'],PK=42;
const json=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json','cache-control':'no-store'}});
export default{async fetch(q,env){const u=new URL(q.url);if(!u.pathname.startsWith('/api/'))return env.ASSETS.fetch(q);
 // only pages served from this site (or a developer's own machine) may use rooms
 const o=q.headers.get('origin');if(o){const h=new URL(o);if(h.host!==u.host&&h.hostname!=='localhost')return json({error:'origin'},403)}
 if(u.pathname==='/api/rooms'&&q.method==='POST'){for(let i=0;i<6;i++){const code=[...crypto.getRandomValues(new Uint8Array(4))].map(b=>CH[b&31]).join('');if(await env.ROOMS.get(env.ROOMS.idFromName(code)).create(code))return json({code})}return json({error:'busy'},503)}
 const m=/^\/api\/rooms\/([A-Z2-9]{4})\/ws$/.exec(u.pathname);if(m&&q.headers.get('upgrade')==='websocket')return env.ROOMS.get(env.ROOMS.idFromName(m[1])).fetch(q);
 return json({error:'not found'},404)}};
const clean=s=>String(s??'').replace(/[\p{C}<>]/gu,'').replace(/\s+/g,' ').trim().slice(0,14)||'Driver';
export class Room extends DurableObject{
 constructor(ctx,env){super(ctx,env);this.r=null;this.rate=new Map;ctx.blockConcurrencyWhile(async()=>{this.r=await ctx.storage.get('r')??null})}
 async create(code){if(this.r)return false;this.r={code,phase:'lobby',wx:'rain',laps:3,at:0,end:0,host:null,players:{},last:null,idle:Date.now()+6e5};await this.save();return true}
 fetch(){const[a,b]=Object.values(new WebSocketPair);this.ctx.acceptWebSocket(b);return new Response(null,{status:101,webSocket:a})}
 live(){return this.ctx.getWebSockets().filter(w=>w.readyState===1&&w.deserializeAttachment()?.id)}
 async save(){await this.ctx.storage.put('r',this.r);const r=this.r,t=[],on=Object.values(r.players).some(p=>p.on);for(const p of Object.values(r.players))if(!p.on)t.push(p.left+15e3);if(r.phase==='race')t.push(r.end);if(!on)t.push(r.idle);if(t.length)await this.ctx.storage.setAlarm(Math.max(Date.now()+200,Math.min(...t)))}
 tell(){const r=this.r,P=Object.values(r.players).sort((a,b)=>a.slot-b.slot).map(({slot,name,car,on,in:i,ms,dnf})=>({slot,name,car,on,in:!!i,ms:ms??null,dnf:!!dnf}));
  for(const w of this.live()){const id=w.deserializeAttachment().id,p=r.players[id];if(p)try{w.send(JSON.stringify({t:'room',code:r.code,you:p.slot,host:r.players[r.host]?.slot??-1,phase:r.phase,wx:r.wx,laps:r.laps,at:r.at,players:P,last:r.last,now:Date.now()}))}catch{}}}
 // hand the room to someone else when the host is gone; close the race when nobody is left driving
 settle(){const r=this.r,A=Object.entries(r.players);if(!r.players[r.host]?.on){const n=A.filter(([,p])=>p.on).sort((a,b)=>a[1].joined-b[1].joined)[0];if(n)r.host=n[0]}
  if(r.phase==='race'){const run=A.map(([,p])=>p).filter(p=>p.in);if(run.every(p=>p.ms!=null||p.dnf)||Date.now()>=r.end)this.finish()}}
 finish(){const r=this.r;r.last={wx:r.wx,laps:r.laps,at:r.at,rows:[...Object.values(r.players).filter(p=>p.in).map(p=>({slot:p.slot,name:p.name,car:p.car,ms:p.ms??null})),...(r.gone||[])].sort((a,b)=>(a.ms??1e12)-(b.ms??1e12))};r.gone=[];r.phase='lobby';for(const p of Object.values(r.players)){p.in=false;p.ms=null;p.dnf=false}}
 async webSocketMessage(w,d){const at=w.deserializeAttachment();
  if(typeof d!=='string'){ // car position: check it, stamp the sender's slot on it, pass it on
   if(!at||d.byteLength!==PK||this.r?.phase!=='race')return;const n=Date.now(),k=this.rate.get(at.slot)||{t:n,c:0};if(n-k.t>1000){k.t=n;k.c=0}this.rate.set(at.slot,k);if(++k.c>40)return;const b=new Uint8Array(d);b[0]=at.slot;for(const o of this.live())if(o!==w)try{o.send(b)}catch{}return}
  if(d.length>600)return w.close(1009,'big');let m;try{m=JSON.parse(d)}catch{return}
  if(m.t==='ping')return w.send(JSON.stringify({t:'pong',c:m.c,s:Date.now()}));
  const r=this.r,no=why=>{w.send(JSON.stringify({t:'err',why}));w.close(4000,why)};if(!r)return no('none');
  if(m.t==='hi'){const id=String(m.id||'');if(!/^[a-z0-9]{16,40}$/.test(id))return no('bad');let p=r.players[id];
   if(!p){const used=new Set(Object.values(r.players).map(p=>p.slot));let s=0;while(used.has(s))s++;if(s>=MAX)return no('full');p=r.players[id]={slot:s,joined:Date.now()}}
   for(const o of this.live())if(o!==w&&o.deserializeAttachment().id===id){o.serializeAttachment(null);o.close(4001,'replaced')}
   p.on=true;p.name=clean(m.name);p.car=CARS.includes(m.car)?m.car:CARS[0];if(!r.host)r.host=id;w.serializeAttachment({id,slot:p.slot});this.settle();await this.save();return this.tell()}
  const p=at&&r.players[at.id];if(!p)return;
  if(m.t==='opt'&&at.id===r.host&&r.phase==='lobby'){if(WX.includes(m.wx))r.wx=m.wx;if([1,3,5].includes(m.laps))r.laps=m.laps}
  else if(m.t==='go'&&at.id===r.host&&r.phase==='lobby'){r.phase='race';r.at=Date.now()+5000;r.end=r.at+18e5;r.last=null;r.gone=[];for(const x of Object.values(r.players)){x.in=x.on;x.ms=null;x.dnf=false}}
  else if(m.t==='fin'&&r.phase==='race'&&p.in&&p.ms==null){const ms=Math.round(+m.ms);if(!(ms>=r.laps*2e4&&ms<=Date.now()-r.at+4000))return;p.ms=ms;r.end=Math.min(r.end,Date.now()+12e4);this.settle()}
  else if(m.t==='quit'&&r.phase==='race'&&p.in&&p.ms==null){p.dnf=true;this.settle()}
  else if(m.t==='bye'){this.drop(at.id);w.serializeAttachment(null);w.close(1000,'bye');this.settle()}
  else return;await this.save();this.tell()}
 drop(id){const r=this.r,p=r.players[id];if(!p)return;if(p.in&&r.phase==='race')(r.gone??=[]).push({slot:p.slot,name:p.name,car:p.car,ms:p.ms??null});delete r.players[id];if(r.host===id)r.host=null;if(!Object.keys(r.players).length)r.idle=Date.now()+6e5}
 async webSocketClose(w){try{w.close(1000)}catch{}const a=w.deserializeAttachment();if(!a||!this.r)return;w.serializeAttachment(null);const p=this.r.players[a.id];if(!p||this.live().some(o=>o!==w&&o.deserializeAttachment().id===a.id))return;p.on=false;p.left=Date.now();this.r.idle=Date.now()+6e5;this.settle();await this.save();this.tell()}
 webSocketError(w){return this.webSocketClose(w)}
 async alarm(){const r=this.r;if(!r)return;const n=Date.now();for(const[id,p]of Object.entries(r.players))if(!p.on&&n>=p.left+14900)this.drop(id);this.settle();if(!Object.values(r.players).some(p=>p.on)&&n>=r.idle-100){this.r=null;await this.ctx.storage.deleteAll();return}await this.save();this.tell()}
}
