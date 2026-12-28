// The other players' cars: loading, movement, see-through when close, name tags
import * as THREE from 'three';import {buildCar} from './car.js';import {CARS} from './physics.js';import {LITE} from './device.js';import {sunlit} from './terrain.js';import {COL} from './net.js';
const cl=(x,a,b)=>x<a?a:x>b?b:x,v=new THREE.Vector3;
export function others({scene,cam,net,refl,box,r,post}){const E=new Map;let chain=Promise.resolve();
 const kill=e=>{e.dead=true;e.tag.remove();if(e.car)gone(e.car)},gone=c=>{scene.remove(c.root);c.root.traverse(o=>{o.geometry?.dispose();o.material?.dispose?.()})};
 return{E,
  sync(room){const want=new Map((room?.players||[]).filter(p=>p.slot!==room.you).map(p=>[p.slot,p]));for(const[s,e]of E)if(want.get(s)?.car!==e.key){kill(e);E.delete(s)}
   for(const[s,p]of want){let e=E.get(s);if(!e){const C=CARS[p.car];e={key:p.car,tag:document.createElement('div'),S:{pos:new THREE.Vector3,pp:null,quat:new THREE.Quaternion,pq:null,steer:0,brk:0,hb:0,rpm:0,speed:0,gear:1,wh:[0,1,2,3].map(i=>({x:i&1?C.tx:-C.tx,z:i<2?C.WF:C.WR,y:0,st:0,rot:0}))}};e.S.pp=e.S.pos;e.S.pq=e.S.quat;e.tag.style.setProperty('--c',COL[s]);e.tag.hidden=true;box.append(e.tag);E.set(s,e);
     // one at a time, so joining players never stall the game
     chain=chain.then(async()=>{if(e.dead)return;const c=await buildCar(scene,false,C,true);c.root.visible=false;c.setView(false);if(e.dead)return gone(c);sunlit(c.root);if(LITE)c.root.traverse(o=>o.castShadow=false);if(refl())c.reflect(refl());c.U.mud.value=.3;c.R=C.r;
      // get the shaders ready now, in the lobby, not at the start line
      const t=r.getRenderTarget();r.setRenderTarget(post.s[0]);const ready=r.compileAsync(c.root,cam,scene);r.setRenderTarget(t);await Promise.race([ready,new Promise(k=>setTimeout(k,4000))]);if(e.dead)return gone(c);e.car=c}).catch(x=>console.error('car',x))}
    if(e.tag.textContent!==p.name)e.tag.textContent=p.name}},
  hide(){for(const e of E.values()){if(e.car)e.car.root.visible=false;e.tag.hidden=true}},
  reflect(t){for(const e of E.values())e.car?.reflect(t)},
  update(dt,me){net.play(dt);for(const[s,e]of E){const c=net.cars.get(s),on=!!(c?.vis&&e.car);if(e.car)e.car.root.visible=on;if(!on)continue;const S=e.S;S.pos.copy(c.pos);S.quat.copy(c.quat);S.speed=c.vel.length();S.steer=c.st;S.brk=c.f&1;S.hb=c.f&2?1:0;S.wh.forEach((w,i)=>{w.rot=c.rot/e.car.R;w.st=i<2?c.st*.5:0});e.car.update(S,1,dt,{});
    // cars pass through each other: fade the other one out as they overlap
    e.car.U.fade.value=cl((c.pos.distanceTo(me)-1.2)/2.2,.22,1)}},
  tags(){const w=innerWidth,h=innerHeight;for(const[s,e]of E){const c=net.cars.get(s);if(!c?.vis||!e.car){e.tag.hidden=true;continue}v.copy(c.pos);v.y+=2.35;const d=v.distanceTo(cam.position);v.project(cam);const on=v.z<1&&Math.abs(v.x)<1.1&&Math.abs(v.y)<1.1&&d<140;e.tag.hidden=!on;if(on){e.tag.style.transform=`translate(${((v.x+1)*w/2).toFixed(1)}px,${((1-v.y)*h/2).toFixed(1)}px) translate(-50%,-100%) scale(${cl(1.15-d/170,.6,1).toFixed(2)})`;e.tag.style.opacity=cl((140-d)/40,0,1)}}}}}
