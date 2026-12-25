// На сервере каждая страница отдельная (window.BANIA), в макете всё в одном файле
const PROD=window.BANIA||null,MK=window.MAKET||'',HOME=!!document.getElementById('lazni'),URLOF=(l,s='')=>(l==='uk'?'/':`/${l}/`)+(s?s+'/':''),PAGE=s=>PROD?URLOF(document.documentElement.lang,s):'#/'+s,ANCHOR=h=>PROD&&!HOME?URLOF(document.documentElement.lang)+h:h;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
$$('.nj').forEach(e=>e.remove());
const names={uk:'Українська',ru:'Русский',en:'English'};
const store={get(){try{return localStorage.getItem('bania-lang')}catch{return null}},set(v){try{localStorage.setItem('bania-lang',v)}catch{}}};
const tx=s=>String(s).replace(/_/g,'\u00a0'),L=()=>T[document.documentElement.lang];
function setLang(l){
  const t=T[l];document.documentElement.lang=l;if(!PROD)document.title=t.title;
  $$('[data-t]').forEach(e=>{e.textContent=tx(e.dataset.t.split('.').reduce((o,k)=>o[k],t))});
  $$('[data-a]').forEach(e=>e.setAttribute('aria-label',t[e.dataset.a]));
  $('.lang>button').setAttribute('aria-label',t.lang+': '+names[l]);
  $$('.lang li button').forEach(b=>b.setAttribute('aria-current',String(b.lang===l)));
  $('.toast').textContent='';if(!PROD)store.set(l);lists();
}
const lb=$('.lang>button'),lu=$('.lang ul');
const openLang=o=>{lu.hidden=!o;lb.setAttribute('aria-expanded',String(o))};
if(!PROD)lu.innerHTML=Object.keys(names).map(l=>`<li><button type="button" lang="${l}">${names[l]}</button></li>`).join('');
if(PROD)lu.addEventListener('click',e=>{const a=e.target.closest('a');if(a)store.set(a.lang)});
lb.onclick=()=>openLang(lu.hidden);
lu.onclick=e=>{const b=e.target.closest('button');if(b){setLang(b.lang);openLang(false);lb.focus()}};
document.addEventListener('click',e=>{if(!e.target.closest('.lang'))openLang(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!lu.hidden){openLang(false);lb.focus()}});
// Пар и искры: мягкие спрайты на маленьком холсте, без фильтров, чтобы телефон не грелся.
const calm=matchMedia('(prefers-reduced-motion:reduce)');
function puff(rgb){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');
  for(let i=0;i<26;i++){const a=Math.random()*6.28,q=Math.random()*30,r=16+Math.random()*24,cx=64+Math.cos(a)*q,cy=64+Math.sin(a)*q,g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,`rgba(${rgb},.13)`);g.addColorStop(1,`rgba(${rgb},0)`);x.fillStyle=g;x.fillRect(0,0,128,128)}return c}
function atmosphere(cv,emitters,sparks){
  const x=cv.getContext('2d');let W,H,ps=[],ss=[],raf=0,last=0,on=true;
  const size=()=>{const r=cv.getBoundingClientRect(),k=Math.min(.6,900/Math.max(r.width,r.height,1));W=cv.width=Math.max(1,r.width*k);H=cv.height=Math.max(1,r.height*k)};
  const born=(e,age=0)=>({e,s:e.img,x:e.x+(Math.random()-.5)*e.w,y:e.y,r:e.r*(.6+Math.random()*.7),v:e.v*(.7+Math.random()*.6),d:(Math.random()-.4)*e.drift,a:Math.random()*6.28,w:(Math.random()-.5)*.25,life:e.life*(.7+Math.random()*.6),t:age});
  emitters.forEach(e=>{for(let i=0;i<e.n;i++){const p=born(e);p.t=Math.random()*p.life;ps.push(p)}});
  const n=sparks?14:0;for(let i=0;i<n;i++)ss.push({t:Math.random()*3,l:1.4+Math.random()*2,x:Math.random(),p:Math.random()*6});
  const draw=dt=>{x.clearRect(0,0,W,H);const M=Math.max(W,H);
    ps.forEach((p,i)=>{p.t+=dt;if(p.t>p.life)p=ps[i]=born(p.e);const k=p.t/p.life,r=p.r*M*(.55+k*1.3);x.globalAlpha=Math.sin(Math.PI*k)*p.e.o;x.save();x.translate(p.x*W+p.d*k*M,p.y*H-p.v*p.t*M);x.rotate(p.a+p.w*p.t);x.drawImage(p.s,-r,-r,r*2,r*2);x.restore()});
    if(sparks){const s=sparks();ss.forEach(p=>{p.t+=dt;if(p.t>p.l){p.t=0;p.x=Math.random()}const k=p.t/p.l;x.globalAlpha=(1-k)*.9;x.fillStyle=k<.4?'#ffd08a':'#ff7a2a';const z=Math.max(1,M*.0016);x.fillRect((s.x+(p.x-.5)*s.w)*W+Math.sin(p.t*4+p.p)*M*.006,(s.y-k*s.h)*H,z,z)})}
    x.globalAlpha=1};
  const loop=t=>{raf=0;const dt=Math.min(.05,(t-last)/1000||0);if(t-last>30){last=t;draw(dt)}go()};
  const go=()=>{if(on&&!document.hidden&&!calm.matches&&!raf)raf=requestAnimationFrame(loop)};
  new ResizeObserver(()=>{size();if(!calm.matches)draw(0)}).observe(cv);
  new IntersectionObserver(e=>{on=e[0].isIntersecting;go()}).observe(cv);
  document.addEventListener('visibilitychange',go);calm.addEventListener('change',go);size();if(!calm.matches)draw(0);go();
}
// Живое пламя поверх нарисованного: размещается по координатам печи на картинке.
function flames(cv){
  const g=cv.getContext('webgl',{premultipliedAlpha:true,alpha:true});if(!g||calm.matches)return;
  const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);return o};
  const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,'attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}'));
  g.attachShader(p,sh(g.FRAGMENT_SHADER,`precision mediump float;varying vec2 u;uniform float t;
  float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.35);return fract(p.x*p.y);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float f(vec2 p){return n(p)*.55+n(p*2.1+3.)*.3+n(p*4.3+7.)*.15;}
  void main(){vec2 q=vec2(u.x*4.2,u.y*1.7-t*1.15);q.x+=(f(q*.8+t*.2)-.5)*1.1;
  float v=f(q)*1.75-u.y*1.12-pow(abs(u.x-.5)*2.,3.)*.6;
  float a=smoothstep(.18,.5,v);vec3 c=mix(vec3(.75,.12,.01),vec3(1.,.47,.08),smoothstep(.2,.5,v));c=mix(c,vec3(1.,.9,.6),smoothstep(.55,1.,v));
  a*=smoothstep(0.,.06,u.y);gl_FragColor=vec4(c*a,a);}`));
  g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))return;g.useProgram(p);
  g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
  const l=g.getAttribLocation(p,'p');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);const ut=g.getUniformLocation(p,'t');
  cv.width=220;cv.height=170;g.viewport(0,0,220,170);let raf=0,on=true,last=0;
  const loop=t=>{raf=0;if(t-last>30){last=t;g.uniform1f(ut,t/1000%600);g.drawArrays(g.TRIANGLES,0,3)}go()};
  const go=()=>{if(on&&!document.hidden&&!raf)raf=requestAnimationFrame(loop)};
  new IntersectionObserver(e=>{on=e[0].isIntersecting;go()}).observe(cv);document.addEventListener('visibilitychange',go);cv.classList.add('live');go();
}
