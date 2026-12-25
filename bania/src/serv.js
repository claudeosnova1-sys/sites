// Послуги: 3D-полиця зі списком. Один вузол на сторінку: у макеті він переїжджає між головною і «Послугами».
const SID=['steam','ritual','venik','grill','coal','grillman','towel','sheet','slippers','hat'];
const SHT={
uk:{hint:'Оберіть річ на полиці',flat:'Натисніть на назву, щоб прочитати більше',sack:['ВУГІЛЛЯ','3 КГ']},
ru:{hint:'Выберите предмет на полке',flat:'Нажмите на название, чтобы прочитать больше',sack:['УГОЛЬ','3 КГ']},
en:{hint:'Pick something from the shelf',flat:'Tap a name to read more',sack:['CHARCOAL','3 KG']}};
const SH_=()=>SHT[document.documentElement.lang],cost=i=>(i===5?L().s.from:'')+PRICES[i]+L().s.cur,small=matchMedia('(max-width:940px)');
let sv=null,svHost=null,S3=null,S3t=false,ssel=2,shov=null;
// вибір кількості: «Додати» на тому ж місці стає лічильником
function fillQ(h){const i=+h.dataset.q,t=L(),n=bag.q[i]||0,key=n+t.k.add;if(h.dataset.v===key)return;const f=h.contains(document.activeElement)&&document.activeElement,k=f?f.tagName==='SELECT'?1:f===$('.step button',h)?0:2:0;h.dataset.v=key;if(n)h.replaceChildren(stepper(n,0,99,v=>setQ(i,v),t.s.i[i],'',true));else{const b=el('button','add',t.k.add);b.type='button';b.setAttribute('aria-label',t.k.add+': '+t.s.i[i]);b.onclick=()=>setQ(i,1);h.replaceChildren(b)}if(f)(n?[...h.querySelectorAll('button,select')][k]:$('.add',h)).focus({preventScroll:true})}
function about(i){const s=SV[document.documentElement.lang],[what,who,how,tip]=s.i[i],d=el('div','sh-d');d.append(el('p','',what));const x=el('details');x.append(el('summary','',how.length?s.l[2]:s.o));if(how.length){const o=el('ol');how.forEach(y=>o.append(el('li','',y)));x.append(o)}x.append(el('p','',who));if(tip)x.append(el('p','',tip));d.append(x);return d}
function buildServ(){sv=el('div','sh');sv.innerHTML=`<div class="sh-top"><div class="sh-l"><p class="sh-hint"></p><div class="sh-s"><div class="sh-cv" aria-hidden="true"></div><div class="sh-tags" aria-hidden="true"></div><div class="sh-tip" aria-hidden="true"></div><p class="sh-wait" role="status"></p></div><div class="sh-p"></div></div><div class="sh-r"><div class="sh-list"></div><div class="sh-go"><button type="button" class="btn hot tocart" data-cart></button></div></div></div>`;
 $('.sh-list',sv).append(...[2,4,4].map(()=>{const g=el('div');g.append(el('h3'),el('ul'));return g}));
 SID.forEach((_,i)=>{const r=el('li','sh-i'),l=el('div','rl'),b=el('button','sh-n'),q=el('div','qty');b.type='button';q.dataset.q=i;b.onclick=()=>pickS(i,true);l.append(b,el('span','sh-c'),q);r.append(l);r.onpointerenter=e=>e.pointerType==='mouse'&&S3?.hover(SID[i]);r.onpointerleave=()=>S3?.hover(null);$$('.sh-list ul',sv)[i<2?0:i<6?1:2].append(r);$('.sh-tags',sv).append(el('b'))});
 const near=()=>new IntersectionObserver((e,o)=>{if(!e.some(x=>x.isIntersecting))return;o.disconnect();shelf()},{rootMargin:'60% 0px'}).observe($('.sh-s',sv));
 // у макеті моделі лежать у кінці файлу, чекаємо, поки він прочитається
 if(PROD||document.readyState!=='loading')near();else addEventListener('DOMContentLoaded',near)}
function mountServ(){const h=$$('[data-serv]').find(e=>!e.closest('[hidden]'));if(!h||(h===svHost&&h.contains(sv)))return;if(!sv)buildServ();const l=$('.sh-l',sv),old=$('.sh-h',sv),hd=$('.sh-h',h);if(old&&old!==hd&&svHost)svHost.append(old);h.replaceChildren(sv);l.prepend(hd);svHost=h}
async function shelf(){const w=$('.sh-wait',sv),flat=e=>{if(e)console.warn(e);S3=null;w.textContent='';sv.classList.add('flat');servUI()};w.textContent=L().v.load;
 try{const B=await three();await Promise.race([Promise.all(['ВУГІЛЛЯ 3 від','CHARCOAL'].map(x=>document.fonts.load('400 90px Zrub',x))),new Promise(r=>setTimeout(r,2500))]);await new Promise(r=>setTimeout(r,30));
  const tags=$$('.sh-tags b',sv),tip=$('.sh-tip',sv);
  S3=B.shelf($('.sh-cv',sv),{items:SID.map((id,i)=>({id,price:cost(i)})),sack:SH_().sack,calm:calm.matches,onLost:()=>flat(),onPick:id=>pickS(SID.indexOf(id)),onHover:id=>{shov=id;tip.classList.toggle('on',!!id);$$('.sh-i',sv).forEach((r,k)=>r.classList.toggle('hov',SID[k]===id));if(id){const i=SID.indexOf(id);tip.textContent=L().s.i[i]+', '+cost(i)}},
   onDraw:pr=>{tags.forEach((b,i)=>{if(b.hidden)return;const p=pr(SID[i]);b.style.transform=`translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`});if(shov){const p=pr(shov,true),o=tip.offsetWidth,W=$('.sh-cv',sv).clientWidth;tip.style.transform=`translate(${Math.max(8,Math.min(W-o-8,p.x-o/2)).toFixed(1)}px,${(p.y+4).toFixed(1)}px)`}}});
  S3t=document.documentElement.lang;w.textContent='';shelfQ();S3.select(SID[ssel])}catch(e){flat(e)}}
const shelfQ=()=>SID.forEach((id,i)=>{const n=bag.q[i]||0,b=$$('.sh-tags b',sv)[i];b.hidden=!n;b.textContent=n;S3?.qty(id,n)});
function pickS(i,list){const inl=small.matches||sv.classList.contains('flat'),rows=$$('.sh-i',sv),d=$('.sh-d',rows[i]),open=inl&&list&&d.hidden;ssel=i;S3?.select(SID[i]);rows.forEach((r,k)=>{$('.sh-d',r).hidden=!(open&&k===i);r.classList.toggle('sel',k===i);const b=$('.sh-n',r);b.removeAttribute(inl?'aria-pressed':'aria-expanded');b.setAttribute(inl?'aria-expanded':'aria-pressed',String(inl?open&&k===i:k===i))});
 const p=$('.sh-p',sv),h=el('div','sh-ph'),q=el('div','qty'),t=about(i);q.dataset.q=i;h.append(el('h3','',L().s.i[i]),el('span','sh-c',cost(i)),q);t.setAttribute('aria-live','polite');p.replaceChildren(h,t);fillQ(q);p.scrollTop=0}
small.addEventListener('change',()=>sv&&pickS(ssel));
function servUI(){mountServ();if(!sv)return;const t=L(),e=SH_(),s=SV[document.documentElement.lang],x=(q,v)=>$(q,sv).textContent=v;
 x('.sh-hint',sv.classList.contains('flat')?e.flat:e.hint);$$('.sh-list h3',sv).forEach((b,k)=>b.textContent=s.g[k]);
 $$('.sh-i',sv).forEach((r,i)=>{$('.sh-n',r).textContent=t.s.i[i];$('.sh-c',r).textContent=cost(i);$('.sh-d',r)?.remove();const d=about(i);d.hidden=true;r.append(d)});pickS(ssel);
 if(S3&&S3t!==document.documentElement.lang){S3t=document.documentElement.lang;S3.lang(SID.map((_,i)=>cost(i)),e.sack)}}
const shelfUI=()=>{if(!sv)return;$$('[data-q]',sv).forEach(fillQ);shelfQ()};
