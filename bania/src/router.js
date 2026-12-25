// Внутренние страницы живут в этом же файле, адрес после #/ совпадает с адресом на сайте клиента
const PG={};let shown=PROD&&!HOME?'page':'';const fillPrices=u=>u.replaceChildren(...PRICES.map((c,i)=>{const li=el('li');li.append(el('span','',L().s.i[i]),el('b','',(i===5?L().s.from:'')+c+L().s.cur));return li}));const home=$('#main'),pageEl=$('#page');
function nav(h){if(PROD&&!HOME){location.href=ANCHOR(h);return}if(location.hash===h)route();else location.hash=h}
function route(soft){if(PROD){mountGuide();const c=PROD.slug.split('/')[0];$$('.nav a').forEach(a=>c&&a.pathname===PAGE(c)&&!a.hash?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));return}if(!MK&&!document.getElementById('p-pages'))return;const lg=document.documentElement.lang;if(!PG[lg]){Promise.resolve(MK?pack('pages-'+lg):pack('pages')[lg]).then(x=>{if(!PG[lg]){PG[lg]=x;route(soft)}}).catch(e=>console.error(e));return}const h=decodeURIComponent(location.hash).replace(/\/$/,''),P=PG[lg],p=h.startsWith('#/')&&P[h.slice(2)];
 if(!p){const back=shown;shown='';pageEl.hidden=true;home.hidden=false;mountServ();$('.head').classList.toggle('solid',scrollY>innerHeight*.12);if(back)pageEl.replaceChildren();if((back||!soft)&&h!=='#bron'){const t=h.length>1&&!h.includes('/')&&document.getElementById(h.slice(1));if(t)t.scrollIntoView({behavior:'instant'});else if(back)scrollTo({top:0,behavior:'instant'})}mark('');return}
 const fresh=shown!==h;shown=h;pageEl.innerHTML=p.h;home.hidden=true;pageEl.hidden=false;document.title=p.t;$('.head').classList.add('solid');
 $$('[data-p]',pageEl).forEach(m=>{const [b,n]=m.dataset.p.split('-');m.src=shot(b,n-1)});
 $$('[data-prices]',pageEl).forEach(fillPrices);
 mountServ();mountGuide();mark(h);if(fresh){scrollTo({top:0,behavior:'instant'});if(!soft)pageEl.focus({preventScroll:true})}}
const mark=h=>$$('.nav a').forEach(a=>{const k=a.getAttribute('href');h&&k.startsWith('#/')&&h.startsWith(k)?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current')});
addEventListener('hashchange',e=>{if(PROD)return;if(location.hash==='#bron'){history.replaceState(null,'',shown||' ');return}route()});
addEventListener('DOMContentLoaded',()=>route(true));
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#bron"]');if(a)e.preventDefault()});
// сцена «из парной в прорубь»
const dive=$('.dive');function diveUI(){if(!HOME)return;const d=L().dv;$('.dw',dive).textContent=d.w;$('.dn',dive).textContent=d.n;$('.dts',dive).replaceChildren(...d.t.map(([a,b],i)=>{const x=el('div','dt');x.append(el('h2','',a),el('p','',b));if(i===4){const k=el('a','btn hot',d.c);k.href='#lazni';x.append(k)}return x}));diveText(diveP)}
let diveP=0;const span=[[.02,.21],[.29,.43],[.47,.60],[.68,.80],[.89,1.1]];
function diveText(p){$$('.dt',dive).forEach((x,i)=>{const [a,b]=span[i],o=Math.max(0,Math.min(1,(p-a)/.035,(b-p)/.035));x.style.opacity=o;x.style.visibility=o>0?'visible':'hidden';x.style.transform=calm.matches?'':`translateY(${(1-o)*(p<(a+b)/2?26:-26)}px)`});$('.dn',dive).style.opacity=Math.max(0,Math.min(1,(p-.44)/.04,(.82-p)/.04))}
if(HOME){let D=null,go=false;const read=()=>{const r=dive.getBoundingClientRect();if(!r.height)return $('.head').classList.remove('over');diveP=Math.max(0,Math.min(1,-r.top/(r.height-innerHeight)));diveText(diveP);$('.head').classList.toggle('over',r.top<=40&&r.bottom>innerHeight-10);D&&D.to(diveP)};
 addEventListener('scroll',read,{passive:true});addEventListener('resize',read);
 new IntersectionObserver(e=>{const on=e[0].isIntersecting;if(on&&!go){go=true;three().then(B=>B.plunge($('.cv',dive),$('.veil',dive),pack,()=>calm.matches)).then(d=>{if(!go){d.kill();return}D=d;d.see(true);read();dive.classList.add('on')}).catch(e=>{console.error(e);dive.classList.add('flat')})}D&&D.see(on)},{rootMargin:'60% 0px'}).observe(dive);
 // на телефоні далека сцена не тримає пам’ять
 if(TOUCH)new IntersectionObserver(e=>{if(e[0].isIntersecting||!go)return;go=false;dive.classList.remove('on');D?.kill();D=null},{rootMargin:'200% 0px'}).observe(dive)}
