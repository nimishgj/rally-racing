// co-driver default: new player, old save with voice on, and a player who turns voice on
import {chromium} from 'playwright';const b=await chromium.launch({channel:'chrome',args:['--use-angle=metal','--mute-audio']});const U='http://localhost:5199/';
const c=await b.newContext(),p=await c.newPage(),e=[];p.on('pageerror',x=>e.push(x.message));const rd=async()=>{await p.waitForFunction(()=>window.__ready,null,{timeout:40000});return p.evaluate(()=>({menu:voice.selectedOptions[0].text,saved:__g.opt.voice,car:__g.opt.car}))};
await p.goto(U);console.log('new player',await rd());
await p.evaluate(()=>localStorage.setItem('laterite.opt',JSON.stringify({car:'jeep-sand',wx:'mist',cam:'2',gfx:'high',box:'auto',help:'1',voice:'1',vol:'.5'})));await p.reload();console.log('old save',await rd());
await p.selectOption('#voice','1');await p.reload();console.log('chose voice',await rd());
await p.click('#home .go');await p.waitForTimeout(900);console.log('errors',e);await b.close();
