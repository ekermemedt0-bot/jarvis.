/* The home screen. `Bridge` is NeonBridge.java. */
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const ico=n=>`<svg viewBox="0 0 24 24" aria-hidden="true">${I[n]}</svg>`;
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const os=$('#os'),lang=navigator.language,calm=matchMedia('(prefers-reduced-motion:reduce)');
let S={},apps=[],kinds={},pins=null,notes=[],open=null,noteV=-1,holdUntil=0;

/* ---------- apps ---------- */
const TINT={pic:'#a07bff',heart:'#a07bff',music:'#a07bff',wallet:'#a07bff',gear:'#6f9bff',web:'#6f9bff',file:'#6f9bff'};
/* Samsung and system apps that have a neon icon of their own */
const KNOWN=[[/calculator/,'calc'],[/myfiles|documentsui/,'file'],[/samsung.*\.notes/,'note'],[/shealth|apps\.fitness/,'heart'],[/voicenote|recorder/,'rec'],[/spay|walletnfc/,'wallet'],[/daemonapp|\.weather/,'rain'],[/jarvis/,'mic']];
const glyph=a=>Object.keys(kinds).find(k=>kinds[k]==a.p)||(KNOWN.find(k=>k[0].test(a.p))||[])[1];
const pic=a=>`/icon?id=${encodeURIComponent(a.id)}&v=${a.v}`;
const tile=a=>{const g=glyph(a);return`<button class="app" data-id="${esc(a.id)}"><span class="ic"${TINT[g]?` style="--c:${TINT[g]}"`:''}>${g?ico(g):`<img src="${esc(pic(a))}" alt="" loading="lazy" draggable="false">`}</span><span>${esc(a.n)}</span></button>`};
const byId=id=>apps.find(a=>a.id==id);
const save=()=>Bridge.savePins(JSON.stringify(pins));
const drawPins=()=>{for(const[k,el]of[['grid','#pins'],['dock','#dock']])$(el).innerHTML=pins[k].map(byId).filter(Boolean).map(tile).join('')};
const drawAll=()=>{const q=fold($('#find').value);$('#all').innerHTML=apps.filter(a=>fold(a.n).includes(q)).map(tile).join('')||'<p class="empty" style="grid-column:1/-1">No apps match</p>'};
/* Search ignores accents and the two kinds of Turkish i */
const fold=s=>s.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i');
const loadApps=()=>{const d=JSON.parse(Bridge.apps());apps=d.apps;kinds=d.kinds;
 if(!pins)try{pins=JSON.parse(d.pins)}catch{}
 if(!pins||!pins.dock){const pick=(list,n)=>{const out=[];for(const k of list){const a=apps.find(a=>a.p==kinds[k]&&!used.has(a.id))||apps.find(a=>glyph(a)==k&&!used.has(a.id));if(a&&out.length<n){out.push(a.id);used.add(a.id)}}return out},used=new Set;
  pins={dock:pick(['phone','msg','web','cam'],4),grid:pick(['pic','cal','map','music','clock','bag','gear','mic','note','file','calc','mail'],8)};save()}
 drawPins();drawAll()};
const launch=(id,el)=>{const r=(el.querySelector('.ic')||el).getBoundingClientRect(),d=devicePixelRatio;Bridge.launch(id,r.left*d|0,r.top*d|0,r.width*d|0,r.height*d|0)};

/* ---------- moving between screens ---------- */
const go=s=>{os.classList.remove('pop');if(s!='drawer'){$('#find').blur();if($('#find').value){$('#find').value='';drawAll()}}else $('.scroll').scrollTop=0;
 os.dataset.s=s;for(const l of $$('[data-l]'))l.inert=l.dataset.l!=s;if(s=='notes')drawNotes(true)};
const menu=(title,items)=>{const m=$('.menu');m.innerHTML=`<h2>${esc(title)}</h2>`+items.map(([t],i)=>`<button data-i="${i}">${t}</button>`).join('');m.onclick=e=>{const b=e.target.closest('button');if(b){os.classList.remove('pop');items[b.dataset.i][1]()}};os.classList.add('pop');Bridge.buzz()};
const appMenu=id=>{const a=byId(id);if(!a)return;const at=['grid','dock'].find(k=>pins[k].includes(id)),it=[];
 const live=k=>pins[k].filter(byId);
 const put=(k,max)=>{pins[k]=[...live(k),id].slice(0,max);save();drawPins()};
 if(at){const l=pins[at]=live(at),i=l.indexOf(id);const move=d=>{l.splice(i,1);l.splice(i+d,0,id);save();drawPins()};
  if(i>0)it.push(['Move left',()=>move(-1)]);if(i<l.length-1)it.push(['Move right',()=>move(1)]);
  it.push([at=='dock'?'Remove from dock':'Remove from home screen',()=>{l.splice(i,1);save();drawPins()}])}
 else{if(live('grid').length<8)it.push(['Add to home screen',()=>put('grid',8)]);if(live('dock').length<4)it.push(['Add to dock',()=>put('dock',4)]);
  if(!it.length)it.push(['Home screen is full. Choose an app to replace',()=>menu('Replace which app?',live('grid').map(o=>[esc(byId(o).n),()=>{pins.grid[pins.grid.indexOf(o)]=id;save();drawPins()}]))])}
 it.push(['App info',()=>Bridge.app(id,'info')],['Uninstall',()=>Bridge.app(id,'remove')]);menu(a.n,it)};

/* ---------- notifications ---------- */
const ago=t=>{const m=(Date.now()-t)/6e4|0;return m<1?'Now':m<60?m+'m':m<1440?(m/60|0)+'h':(m/1440|0)+'d'};
const drawNotes=force=>{if(drag||(!force&&os.dataset.s!='notes'))return;
 if(!S.canNotes){$('#list').innerHTML='<div class="empty">Galaxy Neon needs your permission to show notifications here.<button class="go" data-tool="access">Allow access</button></div>';$('#clear').classList.add('off');return}
 notes=JSON.parse(Bridge.notes());noteV=S.notes;
 $('#list').innerHTML=notes.map((n,i)=>`<div class="nc gl${open==n.k?' open':''}" data-i="${i}" role="button" tabindex="0"><i class="sw"></i><span class="ni">${n.id?`<img src="${esc(pic({id:n.id,v:0}))}" alt="">`:ico('shield')}</span><span class="h"><span>${esc(n.h||n.app)}</span><time>${ago(n.at)}</time></span>${n.h?`<span class="ap">${esc(n.app)}</span>`:''}<span class="m">${esc(n.m)}</span>${n.pr>=0?`<span class="pr"><i style="width:${Math.min(100,n.pr)}%"></i></span>`:''}${n.acts.length?`<span class="acs">${n.acts.map(a=>`<button data-act="${a.i}">${esc(a.t)}</button>`).join('')}</span>`:''}</div>`).join('')||'<p class="empty">No notifications</p>';
 $('#clear').classList.toggle('off',!notes.some(n=>!n.fixed))};

/* ---------- phone state ---------- */
const TG=[['sound','Sound','vol'],['plane','Flight mode','plane'],['torch','Flashlight','torch'],['save','Power saving','leaf'],['eye','Eye comfort','eye'],['loc','Location','pin'],['settings','Settings','gear'],['dnd','Do not disturb','dnd']];
$('.tg').innerHTML=TG.map(([k,n,i])=>`<button data-tool="${k}"><span class="rd">${ico(i)}</span>${n}</button>`).join('');
$('.al').innerHTML=ico('alarm');$('[data-tool=wifi] .rd').innerHTML=ico('wifi');$('[data-tool=bt] .rd').innerHTML=ico('bt');$('[data-go=setup]').innerHTML=ico('gear');$('.find span').innerHTML=ico('find');
$$('.ri')[0].innerHTML=ico('sun');$$('.ri')[1].innerHTML=ico('vol');
$('.cell').innerHTML='<i></i>'.repeat(15);
const text=(s,t)=>$$(s).forEach(e=>{if(e.textContent!=t)e.textContent=t});
const html=(el,h)=>{if(el._h!=h){el._h=h;el.innerHTML=h}};
const clip=ms=>{const s=ms/1000|0;return(s/60|0)+':'+String(s%60).padStart(2,'0')};
const slider=(id,v)=>{const r=$('#'+id);r.value=v;r.parentNode.style.setProperty('--v',(v-r.min)/(r.max-r.min));r.parentNode.lastElementChild.textContent=v+'%'};
const running=()=>!/^Stopped/.test(S.jarvis);
const clock=()=>{const d=new Date;text('.hh',String(d.getHours()).padStart(2,'0'));text('.mm',String(d.getMinutes()).padStart(2,'0'));text('.date',d.toLocaleDateString(lang,{weekday:'short',day:'numeric',month:'long'}))};
const step=(ok,title,why,tool,label)=>`<div class="gl step"><div><b>${title}</b><small>${why}</small></div>${ok?`<span class="done" role="img" aria-label="Done">${ico('ok')}</span>`:`<button class="go" data-tool="${tool}">${label}</button>`}</div>`;
const refresh=()=>{S=JSON.parse(Bridge.state());clock();
 const k=Math.min(innerWidth/412,innerHeight/820);os.style.setProperty('--k',k);os.style.setProperty('--st',Math.max(24,S.top)/k+'px');os.style.setProperty('--nb',Math.max(6,S.bottom)/k+'px');
 const al=S.alarm&&new Date(S.alarm);text('#next',al?'Alarm '+al.toLocaleString(lang,{weekday:'short',hour:'2-digit',minute:'2-digit'}):'No alarm set');
 text('.pct',S.bat+'%');text('#lvl',S.bat);$('#r1').setAttribute('stroke-dasharray',S.bat+' 100');$('#r2').setAttribute('stroke-dasharray',S.disk+' 100');text('#disk',(S.charging?'Charging, s':'S')+'torage '+S.disk+'%');
 const n=Math.max(1,Math.round(S.bat*.15));$$('.cell i').forEach((c,i)=>c.className=(i<n?'on':'')+(i==n-1?' tip':''));$('.bat').classList.toggle('chg',S.charging);text('#chg',S.charging?'Charging':S.save?'Power saving is on':'On battery');
 for(const b of $$('.quick [data-tool]'))if(typeof S[b.dataset.tool]=='boolean')b.setAttribute('aria-pressed',S[b.dataset.tool]);
 text('[data-tool=wifi] small',S.wifi?'On':'Off');text('[data-tool=bt] small',S.bt?'On':'Off');
 if(Date.now()>holdUntil){slider('bri',Math.max(1,S.bri));slider('vol',S.vol)}
 html($$('.ri')[1],ico(S.vol?'vol':'mute'));
 $('#jarvis').classList.toggle('live',running());text('#jst',!running()?'Tap to start':/^Listening/.test(S.jarvis)?'Listening':S.jarvis.split(/[.,:]/)[0].slice(0,16));
 const m=S.media;html($('.med'),m?`<div class="art"${m.art?` style="background-image:url('/art?${encodeURIComponent(m.t).replace(/'/g,'%27')}')"`:''}>${m.art?'':ico('music')}</div><div><b>${esc(m.t)}</b><small>${esc(m.a)}</small></div><div class="ctl"><button data-m="prev" aria-label="Previous song">${ico('prev')}</button><button data-m="toggle" aria-label="${m.on?'Pause':'Play'}">${ico(m.on?'pause':'play')}</button><button data-m="next" aria-label="Next song">${ico('next')}</button></div><div class="bar"><span></span><div><i></i></div><span></span></div>`
  :S.canNotes?'<div class="ask"><div><b>Nothing playing</b><small>Music controls show up here</small></div></div>':'<div class="ask"><div><b>Music controls</b><small>Needs notification access</small></div><button class="go" data-tool="access">Allow</button></div>');
 if(m){const[a,b]=$$('.bar>span');a.textContent=clip(m.at);b.textContent=m.len>0?clip(m.len):'Live';$('.bar i').style.width=m.len>0?Math.min(100,m.at/m.len*100)+'%':'100%'}
 html($('.steps'),step(S.isHome,'Use as home screen','Home button and swipe up bring you here','home','Set')+step(S.canNotes,'Notification access','Shows notifications and music controls. They stay on this phone.','access','Allow')+step(S.canBri,'Brightness slider','Lets the slider change your screen','bright','Allow')+step(false,'Lock screen picture','Puts the neon city on your lock screen','lockpaper','Apply')+step(running(),'Hey Jarvis','Your key, voice and microphone','jarvisapp','Open')+'<p class="tip-t">If Android says a setting is restricted, open <button data-tool="info">App info</button>, tap the three dots, choose Allow restricted settings, then try again.</p>');
 if(noteV!=S.notes)drawNotes()};
const later=()=>{refresh();setTimeout(refresh,350)};

/* ---------- globe: turns while Jarvis is running ---------- */
const globe=a=>{const c=$('canvas'),x=c.getContext('2d'),R=196,cx=196,cy=206,ti=.38;x.clearRect(0,0,537,474);x.globalCompositeOperation='lighter';
 const g=x.createRadialGradient(cx,cy,R*.3,cx,cy,R*1.25);g.addColorStop(0,'#0a7bff12');g.addColorStop(.76,'#1191ff4a');g.addColorStop(.82,'#1191ff30');g.addColorStop(1,'#1191ff00');x.fillStyle=g;x.fillRect(0,0,537,474);
 const pt=(la,lo)=>{const X=Math.cos(la)*Math.sin(lo+a),Y=Math.sin(la),Z=Math.cos(la)*Math.cos(lo+a);return[cx+R*X,cy-R*(Y*Math.cos(ti)-Z*Math.sin(ti)),Y*Math.sin(ti)+Z*Math.cos(ti)]};
 const path=f=>{for(let i=0;i<40;i++){const p=f(i/40),q=f((i+1)/40),z=(p[2]+q[2])/2;x.strokeStyle=z>0?`rgba(90,190,255,${.18+z*.5})`:'rgba(120,90,255,.13)';x.beginPath();x.moveTo(p[0],p[1]);x.lineTo(q[0],q[1]);x.stroke()}};
 x.lineWidth=2;for(let i=0;i<12;i++)path(t=>pt((t-.5)*Math.PI,i*Math.PI/6));for(let i=-2;i<=2;i++)path(t=>pt(i*Math.PI/6,t*Math.PI*2));
 x.strokeStyle='#7fd2ff';x.lineWidth=3;x.beginPath();x.arc(cx,cy,R,0,7);x.stroke()};
let turned=0;globe(0);
const spin=t=>{requestAnimationFrame(spin);if(t-turned<33||calm.matches||os.dataset.s!='home'||!running()||S.save)return;turned=t;globe(t/5200)};

/* ---------- touch ---------- */
const scrolls=el=>el&&el.scrollHeight>el.clientHeight+2;
let drag=null,moved=false,timer=0;
os.addEventListener('pointerdown',e=>{moved=false;clearTimeout(timer);if(e.target.closest('input,.menu')||os.classList.contains('pop'))return;
 drag={x:e.clientX,y:e.clientY,n:e.target.closest('.nc'),in:scrolls(e.target.closest('.scroll,.list'))};
 const id=e.target.closest('.app')?.dataset.id,jar=e.target.closest('#jarvis'),bare=e.target.closest('.home')&&!e.target.closest('button');
 timer=setTimeout(()=>{if(moved||!drag)return;drag=null;moved=true;id?appMenu(id):jar?(Bridge.buzz(),Bridge.tool('jarvisapp')):bare?menu('Home screen',[['Galaxy Neon setup',()=>go('setup')],['All apps',()=>go('drawer')],['Neon city on lock screen',()=>Bridge.tool('lockpaper')],['Phone settings',()=>Bridge.tool('settings')]]):moved=false},480)});
addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>12){moved=true;clearTimeout(timer)}
 if(drag.n&&moved&&Math.abs(dx)>Math.abs(dy)&&!notes[drag.n.dataset.i]?.fixed){drag.n.style.transition='none';drag.n.style.transform=`translateX(${dx}px)`;drag.n.style.opacity=1-Math.abs(dx)/320}});
addEventListener('pointercancel',()=>{clearTimeout(timer);if(drag?.n)drag.n.style.cssText='';drag=null});
addEventListener('pointerup',e=>{clearTimeout(timer);if(!drag)return;const q=drag,dx=e.clientX-q.x,dy=e.clientY-q.y,s=os.dataset.s,hor=Math.abs(dx)>Math.abs(dy);drag=null;if(!moved)return;
 if(q.n){const n=notes[q.n.dataset.i];q.n.style.cssText='';if(hor&&Math.abs(dx)>90&&n&&!n.fixed){q.n.remove();Bridge.dismiss(n.k);setTimeout(refresh,250);return}}
 if(hor){if(Math.abs(dx)>60&&!q.n){if(s=='notes'&&dx<0)go('quick');if(s=='quick'&&dx>0)go('notes')}return}
 if(Math.abs(dy)<45||q.in)return;
 if(dy<0){if(s=='home')go('drawer');else if(s!='drawer')go('home')}
 else if(s=='home')go(q.x>innerWidth/2?'quick':'notes');else if(s=='drawer'||s=='setup')go('home')});
/* The app list scrolls by itself; pulling down at its top closes it */
let pull=null;const list=$('.scroll');
list.addEventListener('touchstart',e=>{pull=list.scrollTop<=0?e.touches[0].clientY:null},{passive:true});
list.addEventListener('touchend',e=>{if(pull!=null&&e.changedTouches[0].clientY-pull>90)go('home');pull=null},{passive:true});
for(const t of['contextmenu','dragstart'])os.addEventListener(t,e=>e.preventDefault());
os.addEventListener('click',e=>{if(moved&&e.detail){moved=false;return}const t=s=>e.target.closest(s);let b;
 if(t('.menu'))return;
 if(t('.shade'))os.classList.remove('pop');
 else if(b=t('.app'))launch(b.dataset.id,b);
 else if(t('.up'))go('drawer');
 else if(t('#jarvis')){Bridge.tool('jarvis');setTimeout(refresh,500)}
 else if(b=t('[data-m]')){Bridge.play(b.dataset.m);setTimeout(refresh,250)}
 else if(b=t('[data-act]')){const n=notes[b.closest('.nc').dataset.i];n&&Bridge.openNote(n.k,+b.dataset.act)}
 else if(t('#clear')){Bridge.dismiss('');setTimeout(refresh,300)}
 else if(b=t('[data-go]'))go(b.dataset.go);
 else if(b=t('[data-tool]')){Bridge.tool(b.dataset.tool);later()}
 else if(b=t('.nc')){const n=notes[b.dataset.i],m=$('.m',b);if(!n)return;if(open!=n.k&&m.scrollHeight>m.clientHeight+4){open=n.k;b.classList.add('open')}else Bridge.openNote(n.k,-1)}});
os.addEventListener('input',e=>{const r=e.target;if(r.id=='find')drawAll();else{holdUntil=Date.now()+900;
 if(r.id=='bri'&&!S.canBri){slider('bri',S.bri);return}slider(r.id,+r.value);Bridge.slide(r.id,+r.value)}});
$('#bri').addEventListener('change',()=>{if(!S.canBri)Bridge.tool('bright')});
$('#find').addEventListener('keydown',e=>{if(e.key=='Enter'){const a=$('#all .app');if(a)launch(a.dataset.id,a)}});

/* ---------- called by NeonActivity ---------- */
window.neon={apps:loadApps,resume:()=>{loadApps();refresh()},home:()=>go('home'),back:()=>{if(os.classList.contains('pop'))os.classList.remove('pop');else if(os.dataset.s!='home')go('home')}};
addEventListener('resize',()=>{if(document.activeElement!=$('#find'))refresh()});
refresh();loadApps();go(S.seen?'home':'setup');Bridge.setupSeen();os.classList.remove('wait');
setInterval(refresh,1000);setTimeout(()=>{refresh();window.neonReady=true},300);requestAnimationFrame(spin);
