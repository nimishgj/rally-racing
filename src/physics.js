// Rapier rigid bodies + custom 4WD rally tyre/suspension/drivetrain model, fixed 120 Hz
import RAPIER from '@dimforge/rapier3d-compat';import * as THREE from 'three';
const HATCH={glb:'car',mass:1230,WF:-1.27,WR:1.25,tx:.77,r:.322,rest:.30,travel:.24,drop:.06,sit:.09,k:[36000,33000],c:[3300,3100],arb:[9000,7000],cog:.50,I:[1750,1950,480],
 fd:4.35,tq:1,air:.52,df:.75,wI:1.5,grip:[1.02,.80],pud:.20,wade:1,hull:[[.80,.20,1.90,.10,0,.62,.02],[.52,.18,.90,.08,0,1.17,.50]],
 eye:[.36,1.165,.30],bonnet:[0,1.13,-.72],lift:0,wheel:[.36,.885,-.235],lamp:[.5,.72,-1.95],screen:[.67,.545,.972,1.35,-.765,-.105,.05],snd:1,turbo:1,key:''};
// 4x4: heavier, taller and softer, lower top speed, but keeps its grip in puddles, water and off the racing line
const JEEP={...HATCH,glb:'jeep',open:true,mass:1390,tx:.80,r:.39,rest:.34,travel:.27,drop:.08,sit:.11,k:[33000,33000],c:[3900,3900],arb:[12500,9500],cog:.58,I:[2050,2250,620],
 fd:5.55,tq:.94,air:.80,df:.35,wI:2.5,grip:[1.0,.90],pud:.08,wade:.55,hull:[[.83,.24,2.0,.10,0,.82,.03],[.56,.26,.48,.08,0,1.38,.03]],
 eye:[.36,1.43,.26],bonnet:[0,1.40,-1.12],lift:.30,wheel:[.36,1.11,-.26],lamp:[.385,.855,-1.9],screen:[.64,.575,1.155,1.605,-.622,-.468,0],snd:.80,turbo:.15,key:'.jeep'};
export const CARS={'jeep-olive':{...JEEP,paint:0x4b5a2c},'jeep-sand':{...JEEP,paint:0xb58a4a},'jeep-red':{...JEEP,paint:0x9c2313},hatch:HATCH};
export const CAR={};export const pickCar=k=>Object.assign(CAR,CARS[k]||CARS['jeep-olive']);
const V3=THREE.Vector3,cl=(x,a,b)=>x<a?a:x>b?b:x;
const GEAR=[-3.3,0,3.25,2.18,1.62,1.28,1.05,.88],TQ=[[0,120],[1500,210],[2500,330],[3500,455],[4500,480],[5500,455],[6500,400],[7500,330],[8200,120]];
const torque=r=>{for(let i=1;i<TQ.length;i++)if(r<TQ[i][0]){const a=TQ[i-1],b=TQ[i];return a[1]+(b[1]-a[1])*(r-a[0])/(b[0]-a[0])}return 0};
export async function initPhysics(world,solids){await RAPIER.init();const FD=CAR.fd;const w=new RAPIER.World({x:0,y:-9.81,z:0});w.timestep=1/120;const DT=1/120;
 const body=w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0,50,0).setCcdEnabled(true).setAngularDamping(.12).setLinearDamping(0).setCanSleep(false));
 body.setAdditionalMassProperties(CAR.mass,{x:0,y:CAR.cog,z:.04},{x:CAR.I[0],y:CAR.I[1],z:CAR.I[2]},{x:0,y:0,z:0,w:1},true);
 const col=(d,x,y,z,f=.35)=>w.createCollider(d.setTranslation(x,y,z).setDensity(0).setFriction(f).setRestitution(.12).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(9000),body);
 CAR.hull.forEach((h,i)=>col(RAPIER.ColliderDesc.roundCuboid(h[0],h[1],h[2],h[3]),h[4],h[5],h[6],i?.3:.35));
 const ev=new RAPIER.EventQueue(true);
 // ---- streamed static colliders
 const tiles=new Map,TS=32,mkTile=(i,j)=>{const n=32,h=new Float32Array((n+1)*(n+1));for(let a=0;a<=n;a++)for(let b=0;b<=n;b++)h[a*(n+1)+b]=world.height(i*TS+a,j*TS+b)-.03;const c=[w.createCollider(RAPIER.ColliderDesc.heightfield(n,n,h,{x:TS,y:1,z:TS}).setTranslation((i+.5)*TS,0,(j+.5)*TS).setFriction(.5))];
  for(let a=0;a<4;a++)for(let b=0;b<4;b++)for(const s of solids.get((i*TS/8+a)*4096+j*TS/8+b)||[])c.push(w.createCollider(s.rock?RAPIER.ColliderDesc.ball(s.r*.95).setTranslation(s.x,s.y+s.r*.1,s.z):RAPIER.ColliderDesc.cylinder(3,s.r+.05).setTranslation(s.x,s.y+2.5,s.z)));return c};
 const stream=(x,z)=>{const i=Math.floor(x/TS),j=Math.floor(z/TS);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const k=(i+a)*10000+j+b;if(!tiles.has(k))tiles.set(k,mkTile(i+a,j+b))}if(tiles.size>16)for(const[k,c]of tiles){const b=((k%10000)+15000)%10000-5000,a=Math.round((k-b)/10000);if(Math.abs(a-i)>2||Math.abs(b-j)>2){c.forEach(q=>w.removeCollider(q,false));tiles.delete(k)}}};
 const addBox=(x,y,z,yaw,hx,hy,hz)=>w.createCollider(RAPIER.ColliderDesc.cuboid(hx,hy,hz).setTranslation(x,y,z).setRotation({x:0,y:Math.sin(yaw/2),z:0,w:Math.cos(yaw/2)}));
 const wh=[0,1,2,3].map(i=>({x:i&1?CAR.tx:-CAR.tx,z:i<2?CAR.WF:CAR.WR,f:i<2,om:0,rot:0,comp:0,load:0,slip:0,lat:0,grd:false,surf:null,p:new V3,n:new V3(0,1,0),st:0,y:0,water:0}));
 const S={body,w,wh,rpm:950,gear:2,thr:0,brk:0,steer:0,hb:0,shift:0,speed:0,boost:0,cut:false,pos:new V3,quat:new THREE.Quaternion,vel:new V3,ang:new V3,pp:new V3,pq:new THREE.Quaternion,impact:0,air:0,auto:true,assist:1,slipA:0,locked:false,gLat:0,gLon:0,upright:1,damage:0};
 const q=new THREE.Quaternion,p=new V3,v=new V3,o=new V3,com=new V3,fw=new V3,rt=new V3,up=new V3,r=new V3,t=new V3,pv=new V3,wf=new V3,ws=new V3,F=new V3,n=new V3;
 const force=(f,at)=>{r.copy(at).sub(com);t.crossVectors(r,f);body.addForce(f,true);body.addTorque(t,true)};
 S.reset=(x,y,z,yaw)=>{body.setTranslation({x,y,z},true);q.setFromAxisAngle(new V3(0,1,0),yaw);body.setRotation(q,true);body.setLinvel({x:0,y:0,z:0},true);body.setAngvel({x:0,y:0,z:0},true);S.gear=2;S.rpm=950;S.steer=0;S.drift=0;S.dT=0;S.dDir=0;S.path=0;S.hd=undefined;for(const a of wh){a.om=0;a.comp=CAR.sit;a.y=CAR.sit-CAR.drop}stream(x,z);read();S.pp.copy(S.pos);S.pq.copy(S.quat);S.vel.set(0,0,0)};
 const read=()=>{const a=body.translation(),b=body.rotation(),c=body.linvel(),d=body.angvel();S.pos.set(a.x,a.y,a.z);S.quat.set(b.x,b.y,b.z,b.w);S.vel.set(c.x,c.y,c.z);S.ang.set(d.x,d.y,d.z)};
 S.step=(inp)=>{S.pp.copy(S.pos);S.pq.copy(S.quat);body.resetForces(false);body.resetTorques(false);p.copy(S.pos);q.copy(S.quat);v.copy(S.vel);o.copy(S.ang);com.set(0,CAR.cog,.04).applyQuaternion(q).add(p);
  fw.set(0,0,-1).applyQuaternion(q);rt.set(1,0,0).applyQuaternion(q);up.set(0,1,0).applyQuaternion(q);S.upright=up.y;const vf=v.dot(fw),vs=v.dot(rt),sp=v.length();S.speed=vf;S.slipA=sp>2?Math.atan2(vs,Math.abs(vf)):0;
  // steering: rate limited, with speed-sensitive lock and gentle opposite-lock help
  const lock=.60/(1+Math.max(0,sp-6)*.030);let tgt=inp.steer*lock;if(S.assist&&sp>5&&vf>0)tgt+=cl(S.slipA,-.55,.55)*.62*S.assist;tgt=cl(tgt,-.62,.62);S.steer+=cl(tgt-S.steer,-DT*3.4,DT*3.4);
  let thr=inp.thr,brk=inp.brk;const lk=S.locked;if(lk){brk=0;}
  if(S.auto&&!lk){if(S.gear===0){[thr,brk]=[brk,thr];if(vf>-1&&inp.thr>.1){S.gear=2}}else if(brk>.1&&thr<.1&&vf<.8&&inp.revOK!==false&&(S.still=(S.still||0)+DT)>.35){S.gear=0;S.shift=.12;thr=brk;brk=0}if(brk<.1||vf>=.8)S.still=0;if(S.assist&&S.gear>0&&brk>.1)thr=0}
  S.thr+=(thr-S.thr)*.15;S.brk=brk;S.hb=lk?1:inp.hb;
  // drift state: the handbrake starts it, throttle keeps it alive, straightening up, braking or lifting off ends it
  const pull=!lk&&S.hb>.3&&vf>5;if(pull)S.dT=.45;else S.dT=Math.max(0,(S.dT||0)-DT);if(pull&&Math.abs(S.slipA)<.12&&Math.abs(inp.steer)>.15)S.dDir=-Math.sign(inp.steer);else if(Math.abs(S.slipA)>.15&&(pull||!(S.drift>.05)))S.dDir=Math.sign(S.slipA);
  const alive=vf>1&&sp>4.5&&brk<.2&&S.upright>.5&&(S.dT>0||(S.drift>.05&&S.thr>.25&&S.slipA*S.dDir>.13));S.drift=cl((S.drift||0)+(alive?DT*7:-DT*4),0,1);const D=S.drift;
  // turn rate of the travel direction, used to hold a steady angle
  const hd=Math.atan2(-v.x,-v.z);if(sp>3){let dh=hd-(S.hd??hd);if(dh>Math.PI)dh-=Math.PI*2;if(dh<-Math.PI)dh+=Math.PI*2;S.path=(S.path||0)+(cl(dh/DT,-3,3)-(S.path||0))*.08}else S.path=0;S.hd=hd;
  // engine
  const gr=GEAR[S.gear]*FD;let wm=0;for(const a of wh)wm+=a.om*(a.f?.45:.55)/2;const clutchRpm=Math.abs(wm*gr)*9.549;const launch=lk||clutchRpm<2600;const idle=lk?1000+thr*4300:950+S.thr*2600;let want=launch?Math.max(clutchRpm,idle):clutchRpm;S.rpm+=(want-S.rpm)*(launch?.05:.35);
  S.shift=Math.max(0,S.shift-DT);S.cut=S.rpm>7900;const boostT=S.thr*cl((S.rpm-1800)/2200,0,1);S.boost+=(boostT-S.boost)*(boostT>S.boost?.012:.05);
  let tq=S.shift>0||S.cut||lk?0:torque(S.rpm)*CAR.tq*S.thr*(.55+.45*S.boost);if(S.thr<.05&&!launch&&S.shift<=0)tq=-38-S.rpm*.008;let drive=tq*gr*.86*(1-.8*Math.min(1,S.hb));
  if(S.auto&&!lk&&S.gear>=2&&S.shift<=0){const slipHi=wh.reduce((m,a)=>Math.max(m,a.slip),0);if(S.rpm>7350&&S.gear<7&&vf*GEAR[S.gear]*FD/CAR.r*9.549>5200){S.gear++;S.shift=.09;S.up=1}else{const d=S.gear>2&&Math.max(vf,0)*GEAR[S.gear-1]*FD/CAR.r*9.549;if(S.gear>2&&d<(S.thr>.7?5900:4300)&&slipHi<9){S.gear--;S.shift=.09;S.down=1}}}
  else if(!S.auto&&!lk){if(inp.up&&S.gear<7){S.gear++;S.shift=.08;S.up=1}if(inp.down&&S.gear>0){const nr=Math.max(vf,0)*Math.abs(GEAR[S.gear-1]||0)*FD/CAR.r*9.549;if(nr<8000){S.gear--;S.shift=.08;S.down=1}}}inp.up=inp.down=false;
  // suspension
  let ng=0;for(const a of wh){t.set(a.x,CAR.r+CAR.rest-CAR.drop,a.z).applyQuaternion(q).add(p);const s=world.surface(t.x,t.z);a.surf=s;world.normal(t.x,t.z,n);a.n.copy(n);const uy=Math.max(.25,up.dot(n));const dist=(t.y-s.y)*n.y/uy;const len=dist-CAR.r;const prev=a.comp;a.comp=cl(CAR.rest-len,0,CAR.travel+.06);a.grd=len<CAR.rest&&up.y>.1;a.pc=prev;a.p.copy(t).addScaledVector(up,-(CAR.rest-a.comp)-CAR.r);a.y=a.comp-CAR.drop;const wl=world.waterLevel(t.x,t.z);a.water=Math.max(0,wl-a.p.y)}
  for(const a of wh){a.load=0;if(!a.grd){a.slip=0;continue}ng++;const b=wh[wh.indexOf(a)^1],i=a.f?0:1;let f=CAR.k[i]*(a.comp+Math.max(0,a.comp-CAR.travel+.05)*4)+cl((a.comp-a.pc)/DT,-3,3)*CAR.c[i]*((a.comp>a.pc)?.85:1.15)+CAR.arb[i]*(a.comp-(b.grd?b.comp:0));a.load=cl(f,0,21000)}
  S.air=ng?0:S.air+DT;
  // drivetrain split: open-ish centre, locks with slip
  const fA=(wh[0].om+wh[1].om)/2,rA=(wh[2].om+wh[3].om)/2,cTq=S.hb>.3?0:cl((fA-rA)*170,-1500,1500)*(1-.7*D);
  for(const a of wh){const b=wh[wh.indexOf(a)^1];let T=drive*(a.f?.45-.20*D:.55+.20*D)/2+(a.f?-cTq:cTq)/2-cl((a.om-b.om)*90,-700,700);let B=brk*(a.f?3100:1900)+(!a.f?S.hb*3400:0)+(lk?4000:0)+ (a.grd?14+a.load*.0042:4);const I=CAR.wI+(S.gear>1?.012*gr*gr*.25:.4);
   const st=a.f?S.steer:0;a.st=st;const N=a.load;if(N<=0){a.om+=T/I*DT;const br=B/I*DT;a.om=Math.abs(a.om)<br?0:a.om-Math.sign(a.om)*br;a.rot+=a.om*DT;continue}
   wf.copy(fw).multiplyScalar(Math.cos(st)).addScaledVector(rt,Math.sin(st)).addScaledVector(a.n,-(fw.dot(a.n)*Math.cos(st)+rt.dot(a.n)*Math.sin(st))).normalize();ws.crossVectors(wf,a.n).normalize();
   pv.crossVectors(o,r.copy(a.p).sub(com)).add(v);const vx=pv.dot(wf),vy=pv.dot(ws),s=a.surf;
   let mu=s.on?CAR.grip[0]-CAR.pud*s.puddle:CAR.grip[1]-.12*s.tea-.08*s.forest,drag=s.on?.012+.03*CAR.wade*s.puddle:.035+.10*s.tea+.03*s.forest;if(a.water>.02){mu*=1-.15*CAR.wade;drag+=(.05+a.water*.5)*CAR.wade}
   if(!a.f)mu*=1-.16*D-(pull?.14:0);
   const re=Math.max(Math.abs(vx),3.2);const kpk=.13,apk=.17; // wide loose-surface peaks
   // semi-implicit wheel spin: solve one Newton step against the slip curve
   const curve=u=>u<1?u*(2-u):1-.13*Math.min(1,(u-1)/3);let om=a.om+T/I*DT;const sy=vy/(Math.max(Math.abs(vx),2.4))/apk;const bk=1+.55*brk;const fx=w0=>{const sx=(w0*CAR.r-vx)/re/kpk,u=Math.hypot(sx,sy);return u<1e-5?[0,u,sx]:[mu*N*curve(u)*sx/u*(sx*vx<0?bk:1),u,sx]};
   for(let it=0;it<3;it++){const[f0]=fx(om),h=.05,[f1]=fx(om+h),g=om-(a.om+(T-f0*CAR.r)/I*DT),dg=1+((f1-f0)/h*CAR.r)/I*DT;om-=g/Math.max(1,dg)}
   const br=B/I*DT;om=Math.abs(om)<br?0:om-Math.sign(om)*br;if(br>Math.abs(a.om)*1.2&&B>1200&&Math.abs(vx)>.5&&Math.abs(om)<1)om=0;if(S.assist&&brk>.05&&!(S.hb>.3&&!a.f)&&!lk&&Math.abs(vx)>2.2){const k=vx*.86/CAR.r;if(vx>0?om<k:om>k)om=k}a.om=om;a.rot+=om*DT;
   const[X,u,sx]=fx(om);let Y=u<1e-5?0:-mu*N*curve(u)*sy/u;const low=Math.abs(vx)+Math.abs(vy)<1.2;if(low)Y=cl(-vy*N*.6,-mu*N*.8,mu*N*.8);let Xx=X;if(low&&(B>800)&&Math.abs(om)<.5)Xx=cl(-vx*N*.8,-mu*N*.8,mu*N*.8);
   Xx-=cl(vx,-1,1)*N*drag+(a.water>.02?vx*Math.abs(vx)*a.water*22*CAR.wade:0);a.slip=Math.hypot(om*CAR.r-vx,vy);a.lat=vy;a.u=u;
   F.copy(a.n).multiplyScalar(N).addScaledVector(wf,Xx).addScaledVector(ws,Y);r.copy(a.p).addScaledVector(up,.17);force(F,r)}
  // air drag + downforce, light yaw damping for keyboard players
  F.copy(v).multiplyScalar(-CAR.air*sp);F.addScaledVector(up,-sp*sp*CAR.df);force(F,com);if(ng>=2){const yr=o.dot(up);const over=S.assist?Math.max(0,Math.abs(S.slipA)-.65)*Math.sign(S.slipA)*2600*Math.min(1,sp/10):0;body.addTorque(t.copy(up).multiplyScalar(-yr*(420+320*S.assist)*(1-.6*D)-over*(1-D)),true);
   // driving help: steer into the slide for more angle, ease off for less, steer the other way to straighten up
   if(S.assist&&D>.02&&S.dDir){const into=-inp.steer*S.dDir,want=S.dDir*(into>=0?.08+.64*into:Math.max(-.12,.08+.4*into)),yw=(S.path||0)+cl((want-S.slipA)*3.4,-2,2);body.addTorque(t.copy(up).multiplyScalar(cl((yw-yr)*CAR.I[1]*7,-11000,11000)*D),true)}}else if(S.air>.12){body.addTorque(t.copy(o).multiplyScalar(-900),true)}
  stream(p.x,p.z);const ov=t.copy(v).clone();w.step(ev);read();S.gLat+=((S.vel.dot(rt)-ov.dot(rt))/DT/9.81-S.gLat)*.1;S.gLon+=((S.vel.dot(fw)-ov.dot(fw))/DT/9.81-S.gLon)*.1;
  ev.drainContactForceEvents(e=>{S.impact=Math.max(S.impact,e.totalForceMagnitude())})};
 S.addBox=addBox;const sq=new THREE.Quaternion,M4=new THREE.Matrix4;
 // sloped barrier segment between two ground points: overlapping boxes, tall and buried, so there is no gap to slip through
 S.addRail=(a,b,h=6)=>{const x=(a.x+b.x)/2,z=(a.z+b.z)/2,y=(a.y+b.y)/2,d=new V3(b.x-a.x,b.y-a.y,b.z-a.z),L=d.length();M4.lookAt(new V3,d,new V3(0,1,0));sq.setFromRotationMatrix(M4);w.createCollider(RAPIER.ColliderDesc.cuboid(.16,(h+.8)/2,L/2+.12).setTranslation(x,y+h/2-.4,z).setRotation(sq).setFriction(.12).setRestitution(.18).setFrictionCombineRule(RAPIER.CoefficientCombineRule.Min))};
 return S}
