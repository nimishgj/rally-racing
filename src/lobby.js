// "Play with friends": create or join a room, the lobby, and the shared results table
import {COL} from './net.js';
const CARN={'jeep-olive':'Jeep, olive','jeep-sand':'Jeep, sand','jeep-red':'Jeep, red',hatch:'Hatchback'},WXN={rain:'Steady rain',pour:'Downpour',mist:'Mist',sun:'Sun after rain'};
const WHY={none:'That room does not exist or has closed. Check the code, or create a new room.',full:'That room is full. Rooms hold 4 players.',lost:'Lost the connection to the room. Join again to carry on.',replaced:'You opened this room in another tab, so it closed here.',bad:'Could not join that room. Reload the page and try again.'};
const $=i=>document.getElementById(i),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const url=code=>{const u=new URL(location);u.search='';u.hash='';if(code)u.searchParams.set('room',code);return u};
export const codeInUrl=()=>{const c=(new URLSearchParams(location.search).get('room')||'').toUpperCase();return /^[A-Z2-9]{4}$/.test(c)?c:''};
export function lobby({net,opt,save,fmt,show,ready,touch}){let busy=false;
 const err=t=>{$('jerr').textContent=t||''},ss=(v)=>{try{if(v===undefined)return sessionStorage.getItem('laterite.room');v?sessionStorage.setItem('laterite.room',v):sessionStorage.removeItem('laterite.room')}catch{}};
 const name=()=>{const n=$('jname').value.replace(/\s+/g,' ').trim().slice(0,14);opt.name=n;save();return n||'Driver'};
 const enter=code=>{err('Joining the room');ready();busy=true;lock();net.join(code,{name:name(),car:opt.car})};const lock=()=>{for(const b of['jmake','jjoin'])$(b).disabled=busy};
 $('jname').value=opt.name||'';$('jcode').value=codeInUrl();
 $('jmake').onclick=async()=>{if(busy)return;busy=true;lock();err('Creating a room');ready();try{enter(await net.create())}catch{busy=false;lock();err('Could not reach the room server. Check your connection and try again.')}};
 const join=()=>{if(busy)return;const c=$('jcode').value.toUpperCase().replace(/[^A-Z0-9]/g,'');if(!/^[A-Z2-9]{4}$/.test(c))return err('Room codes are 4 letters or numbers.');enter(c)};$('jjoin').onclick=join;$('jcode').onkeydown=e=>{if(e.key==='Enter')join()};$('jcode').oninput=()=>{$('jcode').value=$('jcode').value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,4)};
 $('rcopy').onclick=async()=>{const u=url(net.code).href,b=$('rcopy').querySelector('b');if(touch&&navigator.share){try{await navigator.share({title:'Laterite',text:`Race me in Laterite. Room code ${net.code}`,url:u})}catch{}return}let ok=false;try{await navigator.clipboard.writeText(u);ok=true}catch{const i=el('textarea');i.value=u;document.body.append(i);i.select();try{ok=document.execCommand('copy')}catch{}i.remove()}b.textContent=ok?'Link copied':u;setTimeout(()=>b.textContent='Copy invite link',ok?1800:9000)};
 $('rgo').onclick=()=>net.say({t:'go'});for(const k of['rwx','rlaps'])$(k).oninput=()=>net.say({t:'opt',wx:$('rwx').value,laps:+$('rlaps').value});
 $('rcar').onchange=()=>{$('car').value=$('rcar').value;$('car').dispatchEvent(new Event('input'))};
 const row=(s,n,note,r,off)=>{const t=el('li',off?'off':'');const d=el('i');d.style.background=COL[s];t.append(d,el('b','',n),el('span','',note),el('em','',r));return t};
 return{
  // back in the same room after a page reload (changing car reloads the page)
  resume(){const c=codeInUrl();if(!c)return false;if(ss()===c){enter(c);show('join');err('Joining room '+c)}else{show('join');$('jname').focus()}return true},
  joined(m){busy=false;lock();err('');if(ss()!==m.code){ss(m.code)}if(codeInUrl()!==m.code)history.replaceState(null,'',url(m.code))},
  left(why){busy=false;lock();ss('');history.replaceState(null,'',url(''));$('jcode').value=why==='lost'?$('rcode').textContent:$('jcode').value;err(WHY[why]||'')},
  wait(){$('rnote').textContent='Connection lost. Reconnecting';$('rgo').hidden=true},
  draw(m){const me=m.you,host=me===m.host,H=m.players.find(p=>p.slot===m.host),race=m.phase==='race';$('rcode').textContent=m.code;const L=$('rlist');L.replaceChildren();
   if(race){const P=m.players.filter(p=>p.in).sort((a,b)=>(a.ms??1e12)-(b.ms??1e12));P.forEach((p,i)=>L.append(row(p.slot,p.name+(p.slot===me?' (you)':''),CARN[p.car],p.ms!=null?`${i+1}.  ${fmt(p.ms/1000)}`:p.dnf?'Gave up':p.on?'Racing':'Away',!p.on)))}
   else for(const p of m.players)L.append(row(p.slot,p.name+(p.slot===me?' (you)':''),CARN[p.car],!p.on?'Away':p.slot===m.host?'Host':'Ready',!p.on));
   const R=$('rlast');R.hidden=race||!m.last;if(!R.hidden){R.replaceChildren(el('h3','',`Last race, ${m.last.laps} ${m.last.laps>1?'laps':'lap'}`));const o=el('ol');const b=m.last.rows[0]?.ms;m.last.rows.forEach((p,i)=>o.append(row(p.slot,`${p.ms!=null?i+1+'. ':''}${p.name}`,'',p.ms==null?'Did not finish':i?`+${((p.ms-b)/1000).toFixed(1)}`:fmt(p.ms/1000))));R.append(o)}
   $('rwx').value=m.wx;$('rlaps').value=m.laps;$('rcar').value=opt.car;$('rset').hidden=race;for(const k of['rwx','rlaps'])$(k).disabled=!host;$('rgo').hidden=race||!host;const n=m.players.filter(p=>p.on).length;$('rgo').querySelector('span').textContent=n>1?`${n} players`:'Just you so far';
   $('rnote').textContent=race?'Race in progress. You join the next one when it ends.':host?(n>1?'':'Send the link or the code to up to 3 friends.'):`${H?.name||'The host'} starts the race`;if(race&&m.players.find(p=>p.slot===me)?.ms!=null)$('rnote').textContent='Waiting for the others to finish'}}}
