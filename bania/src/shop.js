// Кошик: лазня, години, послуги. Живе у браузері, на сервер нічого не йде.
const BAG='bania-cart',bag=(()=>{const d={bath:null,hours:2,q:{}};try{const o=JSON.parse(localStorage.getItem(BAG));if(!o)return d;if(BATHS[o.bath])d.bath=+o.bath;d.hours=Math.min(24,Math.max(1,+o.hours|0||2));for(const i in o.q||{})if(PRICES[i]&&o.q[i]>0)d.q[i]=Math.min(99,o.q[i]|0)}catch{}return d})();
const keep=()=>{try{localStorage.setItem(BAG,JSON.stringify(bag))}catch{}cartUI()};
const stepper=(v,min,max,set,name,unit='')=>{const t=L().k,d=el('div','step sm'),m=el('button','','−'),o=el('output','',v+unit),p=el('button','','+');m.type=p.type='button';m.setAttribute('aria-label',t.less+': '+name);p.setAttribute('aria-label',t.more+': '+name);m.disabled=v<=min;p.disabled=v>=max;m.onclick=()=>{set(v-1);refocus(d,0)};p.onclick=()=>{set(v+1);refocus(d,1)};d.dataset.n=name;d.append(m,o,p);return d};
// після перемальовування повертаємо фокус на ту саму кнопку
const refocus=(d,i)=>{const n=[...document.querySelectorAll('.step.sm')].find(e=>e.dataset.n===d.dataset.n&&e.offsetParent);const b=n&&$$('button',n)[i];if(b)(b.disabled?$$('button',n)[1-i]:b).focus()};
const setQ=(i,v)=>{v>0?bag.q[i]=v:delete bag.q[i];keep()};
function cartUI(){const t=L(),k=t.k,n=Object.values(bag.q).reduce((a,b)=>a+b,0)+(bag.bath!=null?1:0),cur=t.s.cur,p=bag.bath!=null?BATHS[bag.bath][day()]:0;
 $('.bag i').textContent=n;$('.bag i').hidden=!n;$('.bag').setAttribute('aria-label',k.open+(n?': '+n:''));$('.cartd [data-close]').setAttribute('aria-label',t.v.close);
 let sum=p*bag.hours,from=false;for(const i in bag.q){sum+=PRICES[i]*bag.q[i];if(i==5)from=true}
 $$('.plist li').forEach((li,i)=>{const q=$('.qty',li);if(bag.q[i])q.replaceChildren(stepper(bag.q[i],0,99,v=>setQ(i,v),t.s.i[i]));else{const c=i>5?guests:1,b=el('button','add',c>1?k.all(c):k.add);b.type='button';b.setAttribute('aria-label',b.textContent+': '+t.s.i[i]);b.onclick=()=>{setQ(i,c);const e=$$('.plist li')[i].querySelector('.step button:last-child');e&&e.focus()};q.replaceChildren(b)}});
 $('.tocart').textContent=k.h+(sum?': '+(from?k.from:'')+sum+cur:'');$('.tocart').hidden=!n;
 $('#ch').textContent=k.h;const cb=$('.cb');cb.replaceChildren();const row=(name,sub,ctl,cost,del)=>{const r=el('div','crow'),a=el('div');a.append(el('b','',name.replace('\u00ad','')));if(sub)a.append(el('span','',sub));const x=el('button','del',k.del);x.type='button';x.setAttribute('aria-label',k.del+': '+name.replace('\u00ad',''));x.onclick=()=>{del();$('.cartd [data-close]').focus()};r.append(a,el('strong','',cost),ctl,x);cb.append(r)};
 if(!n)cb.append(el('p','emp',k.empty));
 if(bag.bath!=null)row(t.b.i[bag.bath][0],`${p} ${t.b.hr}, ${day()==='wd'?k.wd:k.we}, ${k.for(guests)}`,stepper(bag.hours,1,24,v=>{bag.hours=v;keep()},k.hours,'\u00a0'+k.hu),p*bag.hours+cur,()=>{bag.bath=null;keep()});
 for(const i in bag.q)row(t.s.i[i],PRICES[i]+cur,stepper(bag.q[i],0,99,v=>setQ(i,v),t.s.i[i]+' '),(i==5?k.from:'')+PRICES[i]*bag.q[i]+cur,()=>setQ(i,0));
 const f=$('.cf');f.replaceChildren();if(n){const l=el('div','sum');l.append(el('span','',k.total),el('b','',(from?k.from:'')+sum+cur));f.append(l);if(guests>1)f.append(el('p','',k.each(Math.ceil(sum/guests))))}
 const mk=(c,x,fn)=>{const b=el('button',c,x);b.type='button';b.onclick=fn;return b},go=h=>()=>{$('.cartd').close();$(h).scrollIntoView({behavior:calm.matches?'auto':'smooth'})};
 if(bag.bath==null)f.append(mk('btn hot',k.pick,go('#lazni')));else f.append(mk('btn hot',k.go,()=>say(t.soon)));f.append(mk('btn ghost',k.more2,go('#posluhy')));if(n)f.append(el('p','',k.note))}
function setG(v){guests=v;pickBath();cartUI();viewUI()}
const say=x=>{const d=document.querySelector('dialog[open]')||document.body,s=$('.toast');d.append(s);s.textContent=x;clearTimeout(tt);tt=setTimeout(()=>s.textContent='',6000)};
const openD=d=>{d.showModal();document.documentElement.classList.add('lock')};
$$('dialog').forEach(d=>{d.addEventListener('close',()=>{document.documentElement.classList.remove('lock');$('.toast').textContent='';document.body.append($('.toast'))});d.addEventListener('click',e=>{if(e.target===d||e.target.closest('[data-close]'))d.close()})});
document.addEventListener('click',e=>{const c=e.target.closest('[data-cart]'),k=e.target.closest('[data-take]'),s=e.target.closest('[data-see]');if(k){bag.bath=+k.dataset.take;keep()}if(c||k)openD($('.cartd'));if(s)see(+s.dataset.see)});
// 3D: бібліотека й моделі лежать у сторінці текстом і розпаковуються лише тоді, коли потрібні
let lib;const three=()=>lib??=new Promise((ok,no)=>{const s=document.createElement('script');s.textContent=$('#lib3d').textContent;document.head.append(s);window.Bania3D?ok(window.Bania3D):no(new Error('3d'))});
const packs={},pack=n=>packs[n]??=(e=>e?JSON.parse(e.textContent):null)(document.getElementById('p-'+n));
let V3=null,vi=0,room='outside',busy=0;const ids=()=>[...Array(Math.min(guests,BATHS[vi].max)).keys()];
function viewUI(){const t=L().v,d=$('.view3');if(!d)return;$('#vh').textContent=L().b.i[vi][0].replace('\u00ad','');$$('.rooms span',d).forEach((s,i)=>s.textContent=[t.out,t.steam,t.lounge][i]);$('.pl').textContent=t.ppl;const m=BATHS[vi].max,g=Math.min(guests,m);$('.ppl output').textContent=g;$('.pm').disabled=g<=1;$('.pp').disabled=g>=m;$('.pm').setAttribute('aria-label',L().b.less);$('.pp').setAttribute('aria-label',L().b.more);$('.sp').textContent=t.spot;$('.sp').hidden=room==='outside';$('.bu').textContent=t.burst;$('.bu').hidden=room!=='steam';$('.tk').textContent=t.cart;$('[data-close]',d).setAttribute('aria-label',t.close);
 if(!d.open)return;const s=V3?V3.seats(BATHS[vi].id+'_'+room):99,x=g-s;$('.vn').textContent=guests>m?t.full(m):x>0?(room==='steam'?t.rest:t.resto)(x):t.hint+'. '+t.note+'.';if(V3&&!busy)V3.seat(ids())}
async function room3(){const d=$('.view3'),l=$('.vl'),me=++busy2;busy=1;l.textContent=L().v.load;d.classList.add('wait');await new Promise(r=>setTimeout(r,60));try{const B=await three();V3??=B.create($('.view3 .cv'),pack,()=>calm.matches);await V3.show(BATHS[vi].id+'_'+room,ids());if(me!==busy2)return;V3.go();l.textContent='';busy=0}catch(e){console.error(e);if(me!==busy2)return;l.textContent=L().v.err;busy=0}d.classList.remove('wait');viewUI();if(!d.open&&V3)V3.stop()}
let busy2=0;function see(i){vi=i;room='outside';$('[name=room]').checked=true;openD($('.view3'));viewUI();room3()}
$$('[name=room]').forEach(e=>e.onchange=()=>{room=e.value;viewUI();room3()});let sp=0;$('.sp').onclick=()=>V3&&V3.spot(++sp);$('.bu').onclick=()=>V3&&V3.burst();
$('.pm').onclick=()=>setG(Math.min(guests,BATHS[vi].max)-1);$('.pp').onclick=()=>setG(Math.min(guests,BATHS[vi].max)+1);$('.tk').onclick=()=>{bag.bath=vi;keep();$('.view3').close();openD($('.cartd'))};
$('.view3').addEventListener('close',()=>{V3&&V3.stop()});
$('.view3 .cv').tabIndex=0;$('.view3 .cv').setAttribute('role','img');$('.view3').addEventListener('keydown',e=>{const k={ArrowLeft:[.15,0],ArrowRight:[-.15,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];if(k&&V3&&!e.target.matches('input')){e.preventDefault();V3.turn(...k)}});
// дорога від метро
let W3=null,ws=0,wd=false;function wayUI(){const t=L().m,w=$('#way');$('.steps',w).replaceChildren(...t.steps.map((s,i)=>{const li=el('li'),b=el('button','',s);b.type='button';b.setAttribute('aria-current',String(i===ws));b.onclick=()=>way().then(r=>{r&&(r.pause(),r.jump(i));wayUI()});li.append(b);return li}));$('.cap',w).textContent=t.steps[ws];$('.go',w).textContent=W3?.playing?t.pause:wd?t.again:t.play;$('.sm',w).textContent=t.note;const a=$('.all',w);a.textContent=t.go;a.href=$('.metro').href}
let wp;const way=()=>wp??=three().then(B=>{W3=B.route($('#way .cv'),()=>calm.matches,(i,e)=>{ws=i;wd=e;wayUI()});W3.see(true);new IntersectionObserver(e=>W3.see(e[0].isIntersecting)).observe($('#way .cv'));return W3}).catch(e=>{console.error(e);$('#way .scr').hidden=true;return null});
$('#way .go').onclick=()=>way().then(r=>{if(!r)return;r.playing?r.pause():r.play();wayUI()});
new IntersectionObserver((e,o)=>{if(e[0].isIntersecting&&e[0].target.offsetParent){o.disconnect();way().then(r=>{if(r&&!calm.matches)r.play();wayUI()})}},{threshold:.45}).observe($('#way .scr'));
