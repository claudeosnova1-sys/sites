// Сцена при прокрутке: парная, дверь на террасу, лестница, прорубь, тишина под водой, берег.
import {Scene,Group,Mesh,PlaneGeometry,SphereGeometry,ShaderMaterial,MeshBasicMaterial,Vector3,Sprite,SpriteMaterial,CanvasTexture,BackSide,DoubleSide,Points,BufferGeometry,BufferAttribute,PointsMaterial,AdditiveBlending,CylinderGeometry} from 'three';
import {create} from './view3d.js';
import {ratio3,pace} from './light3d.js';
const HX=-1.2,HZ=-7.15; // центр проруби, лестница спускается у её края
const NOISE='float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.35);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n(p)*.5+n(p*2.1+3.)*.28+n(p*4.3+7.)*.14+n(p*9.1)*.08;}float hole(vec2 p){vec2 q=abs(p-vec2('+HX.toFixed(2)+','+HZ.toFixed(2)+'))-vec2(1.55,1.12);return length(max(q,0.))+min(max(q.x,q.y),0.)-.22+(n(p*2.3)-.5)*.22+(n(p*9.)-.5)*.05;}';
const VS='varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}';
const END='\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}';
const ease=k=>k*k*(3-2*k),seg=(p,a,b)=>Math.max(0,Math.min(1,(p-a)/(b-a)));
export async function plunge(host,veil,pack,calm){
 const V=create(host,pack,calm),{R,_cam:cam,_i:I}=V;R.setPixelRatio(ratio3(1.5,1.25));R.domElement.style.touchAction='';
 const pS=await I.load('prytulok_steam');await I.people();const pO=await I.load('prytulok_outside');
 // парная
 const A=new Scene();A.add(pS.mesh);const [W,D,H]=pS.j.info.size,s=pS.j.info.steam,at=[s[0],s[2],-s[1]],st=I.steam(A,at,30,[W,D,H]);
 let third;[0,1,2].forEach(i=>{const q=pS.j.seats[i],m=I.human(i+1,q[4],pS.env,pS.j.info,false);m.position.set(q[0],q[2],-q[1]);m.rotation.y=-q[3];A.add(m);if(i===2)third=m});
 // улица: сумерки, лёд, снег
 const B=new Scene(),sk=new Mesh(new SphereGeometry(200,48,24),I.sky(1));sk.renderOrder=-2;B.add(sk);
 const cold=pO.mats.map(m=>{if(!m.lightMap)return m;const c=m.clone();c.onBeforeCompile=m.onBeforeCompile;c.customProgramCacheKey=m.customProgramCacheKey;c.defines=m.defines;c.color.multiply(new (m.color.constructor)(.80,.88,1.12));return c});B.add(new Mesh(pO.g,cold));
 const ice=new Mesh(new PlaneGeometry(260,260),new ShaderMaterial({side:DoubleSide,uniforms:{eye:{value:cam.position}},vertexShader:VS,fragmentShader:'varying vec3 w;uniform vec3 eye;'+NOISE+`
 void main(){vec2 p=w.xz;float e=hole(p);if(e<0.)discard;float d=length(eye-w),far=smoothstep(60.,14.,d);
 float a=fb(p*.35),b=fb(p*1.7+9.),s=smoothstep(.34,.60,a*.7+b*.35);
 float g=(fb(p*1.7+vec2(9.08,9.))-b)*3.2*far+(n(p*22.)-.5)*.10*far;
 vec3 ic=vec3(.045,.095,.13)+vec3(.05,.07,.08)*n(p*vec2(.8,3.));float cr=smoothstep(.02,.0,abs(fb(p*.9+20.)-.5))*far;ic+=cr*.10;
 vec3 sn=vec3(.30,.37,.50)*(1.+g);vec3 c=mix(ic,sn,s);
 c=mix(c,vec3(.42,.52,.66),smoothstep(.55,.12,e)*.75*(.8+.4*n(p*14.)));
 vec2 q=p-vec2(0.,-5.6);float l=exp(-dot(q*vec2(.30,.42),q*vec2(.30,.42)));c+=vec3(1.,.50,.20)*l*(.10+.30*s)*(1.+g);
 c=mix(c,vec3(.10,.12,.17),smoothstep(18.,110.,d));gl_FragColor=vec4(c,1.);`+END}));ice.rotation.x=-Math.PI/2;ice.position.y=.16;B.add(ice);
 // торец льда и вода в проруби
 const rim=new Mesh(new CylinderGeometry(1,1,.34,96,3,true),new ShaderMaterial({side:DoubleSide,vertexShader:NOISE+`varying float y;varying vec2 q;void main(){y=uv.y;float a=atan(position.z,position.x);vec2 d=vec2(cos(a),sin(a));float t=.6;for(int i=0;i<26;i++){t-=hole(vec2(${HX.toFixed(2)},${HZ.toFixed(2)})+d*t)*.8;}vec2 p=vec2(${HX.toFixed(2)},${HZ.toFixed(2)})+d*t;q=p;gl_Position=projectionMatrix*viewMatrix*vec4(p.x,position.y,p.y,1.);}`,fragmentShader:'varying float y;varying vec2 q;'+NOISE+'void main(){float k=n(vec2(q.x*7.+q.y*7.,y*3.));vec3 c=mix(vec3(.05,.20,.26),vec3(.36,.56,.66),y*y)*(.75+.5*k);gl_FragColor=vec4(c,1.);'+END}));rim.position.y=0;rim.geometry.translate(0,-.01,0);B.add(rim);
 const wat=new Mesh(new PlaneGeometry(4.4,3.4),new ShaderMaterial({uniforms:{t:{value:0},eye:{value:cam.position}},vertexShader:VS,fragmentShader:'varying vec3 w;uniform float t;uniform vec3 eye;'+NOISE+`float H(vec2 p){return n(p*3.+vec2(t*.35,t*.22))*.6+n(p*7.-t*.5)*.3+n(p*15.+t*.8)*.1;}
 void main(){vec2 p=w.xz;float e=.04,a=H(p),b=H(p+vec2(e,0.)),c=H(p+vec2(0.,e));vec3 N=normalize(vec3((a-b)/e*.10,1.,(a-c)/e*.10)),V=normalize(eye-w),r=reflect(-V,N);float f=.03+.97*pow(1.-max(dot(N,V),0.),5.);
 vec3 k=vec3(.004,.022,.030)+vec3(.03,.10,.12)*smoothstep(.5,-.1,-hole(p));vec3 s=mix(vec3(.20,.19,.24),vec3(.05,.08,.15),smoothstep(0.,.6,r.y));k=mix(k,s,f);k+=vec3(1.,.52,.2)*pow(max(dot(r,normalize(vec3(.12,.42,.9))),0.),26.)*.55;gl_FragColor=vec4(k,1.);`+END}));wat.rotation.x=-Math.PI/2;wat.position.set(HX,-.02,HZ);B.add(wat);
 const N=420,pos=new Float32Array(N*3);for(let i=0;i<N;i++)pos.set([(Math.random()-.5)*16,Math.random()*7,-1-Math.random()*16],i*3);const sg=new BufferGeometry();sg.setAttribute('position',new BufferAttribute(pos,3));const snow=new Points(sg,new PointsMaterial({map:I.glow,color:'#dfe8f6',size:.06,transparent:true,opacity:.85,depthWrite:false}));B.add(snow);
 // под водой
 const C=new Scene();const dome=new Mesh(new SphereGeometry(60,40,24),new ShaderMaterial({side:BackSide,depthWrite:false,uniforms:{t:{value:0}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 d;void main(){vec3 v=normalize(d);vec3 c=mix(vec3(.002,.012,.020),vec3(.010,.065,.085),smoothstep(-.7,.9,v.y));gl_FragColor=vec4(c,1.);'+END}));C.add(dome);
 const roof=new Mesh(new PlaneGeometry(60,60),new ShaderMaterial({side:DoubleSide,uniforms:{t:{value:0},eye:{value:cam.position}},vertexShader:VS,fragmentShader:'varying vec3 w;uniform float t;uniform vec3 eye;'+NOISE+`void main(){vec2 p=w.xz;float r=n(p*3.+t*.5)*.5+n(p*6.-t*.6)*.35+n(p*13.+t)*.15;float e=hole(p+(r-.5)*.34);float o=smoothstep(.06,-.10,e);
 vec3 ic=vec3(.012,.075,.10)*(.6+.9*fb(p*.9))+vec3(.02,.09,.11)*exp(-max(e,0.)*1.3);float cr=smoothstep(.03,.0,abs(fb(p*.8+20.)-.5));ic+=cr*vec3(.01,.04,.05);
 vec3 li=mix(vec3(.16,.42,.52),vec3(.80,.86,.82),pow(r,2.2)*1.5);li+=vec3(.9,.42,.12)*smoothstep(-6.8,-5.4,p.y)*(.3+r*.8);
 vec3 c=mix(ic,li,o);float d=length(eye-w);c=mix(vec3(.004,.03,.042),c,exp(-d*.13));gl_FragColor=vec4(c,1.);`+END}));roof.rotation.x=-Math.PI/2;roof.position.y=0;C.add(roof);
 const rays=new Group();const rc=document.createElement('canvas');rc.width=64;rc.height=256;{const x=rc.getContext('2d'),g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(190,235,240,.9)');g.addColorStop(1,'rgba(120,200,215,0)');x.fillStyle=g;x.fillRect(0,0,64,256);const m=x.createLinearGradient(0,0,64,0);m.addColorStop(0,'rgba(0,0,0,1)');m.addColorStop(.5,'rgba(0,0,0,0)');m.addColorStop(1,'rgba(0,0,0,1)');x.globalCompositeOperation='destination-out';x.fillStyle=m;x.fillRect(0,0,64,256)}const rt=new CanvasTexture(rc);
 for(let i=0;i<9;i++){const m=new Mesh(new PlaneGeometry(.5+Math.random()*.6,5.5),new MeshBasicMaterial({map:rt,transparent:true,opacity:.1,blending:AdditiveBlending,depthWrite:false,side:DoubleSide}));const a=i/9*Math.PI;m.position.set(HX+(Math.random()-.5)*2.2,-2.75,HZ+(Math.random()-.5)*1.4);m.rotation.set(0,a,(Math.random()-.5)*.22);m.userData.k=Math.random()*6;rays.add(m)}C.add(rays);
 const lad=new Group(),chrome=new MeshBasicMaterial({color:'#4d8792'});for(const x of[-.25,.25]){const m=new Mesh(new CylinderGeometry(.022,.022,1.2,8),chrome);m.position.set(HX+x,-.55,-5.85);lad.add(m)}for(let i=0;i<3;i++){const m=new Mesh(new CylinderGeometry(.018,.018,.5,8),chrome);m.rotation.z=Math.PI/2;m.position.set(HX,-.2-i*.25,-5.85);lad.add(m)}C.add(lad);
 const bc=document.createElement('canvas');bc.width=bc.height=64;{const x=bc.getContext('2d');x.strokeStyle='rgba(225,250,255,.9)';x.lineWidth=3;x.beginPath();x.arc(32,32,26,0,7);x.stroke();const g=x.createRadialGradient(24,22,1,32,32,28);g.addColorStop(0,'rgba(255,255,255,.9)');g.addColorStop(.25,'rgba(200,240,250,.14)');g.addColorStop(1,'rgba(200,240,250,.10)');x.fillStyle=g;x.fill()}const bt=new CanvasTexture(bc),bub=[...Array(70)].map(()=>{const q=new Sprite(new SpriteMaterial({map:bt,transparent:true,depthWrite:false,opacity:.8}));q.userData={x:(Math.random()-.5)*2.6,z:(Math.random()-.5)*2.2,k:Math.random(),v:.22+Math.random()*.25,r:.012+Math.random()*Math.random()*.06,s:Math.random()*6};C.add(q);return q});
 // путь камеры: [доля, x,y,z, куда смотрим x,y,z, угол]
 const v3=(...a)=>new Vector3(...a),K={
  a:[[0,1.55,1.32,-1.25,.75,1.05,-2.25,46],[.09,1.2,1.5,-.7,1.62,1.3,-2.4,62],[.20,.6,1.55,-.45,2.6,1.22,-2.2,66],[.27,.6,1.5,-.45,2.7,1.1,-1.6,60]],
  b:[[.27,-.1,2.25,-3.75,-.2,1.95,-14,60],[.36,-.35,2.28,-4.5,-.5,1.6,-14,62],[.45,-.5,2.3,-5.15,-1.05,.5,-8.0,64],[.53,-.95,2.05,-5.95,-1.2,-.1,-7.3,64],[.60,-1.2,1.15,-6.75,-1.2,-.4,-7.6,66],[.655,-1.2,.12,-7.15,-1.2,-.7,-7.9,70]],
  c:[[.655,-1.2,-.35,-7.15,-1.25,-1.4,-8.2,70],[.70,-1.25,-1.5,-7.5,-1.2,-1.2,-6.6,72],[.76,-1.35,-2.5,-8.3,-1.2,0,-7.0,66],[.82,-1.25,-1.2,-7.7,-1.2,.4,-7.0,66],[.85,-1.2,-.25,-7.35,-1.2,1.2,-7.0,66]],
  d:[[.85,-1.3,.5,-8.0,-.8,1.6,-4.0,66],[.92,-2.9,1.75,-13.2,-.2,2.5,-3,54],[1,-5.2,2.7,-17.5,.2,2.7,-3,46]]};
 const P=v3(),Q=v3();const cr=(a,b,c,d,t)=>.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
 function path(k,p){let i=0;while(i<k.length-2&&p>k[i+1][0])i++;const a=k[Math.max(0,i-1)],b=k[i],c=k[i+1],d=k[Math.min(k.length-1,i+2)],t=Math.max(0,Math.min(1,(p-b[0])/(c[0]-b[0]))),f=j=>cr(a[j],b[j],c[j],d[j],t);P.set(f(1),f(2),f(3));Q.set(f(4),f(5),f(6));return f(7)}
 const stops=[.08,.36,.53,.76,1],bounds=[.25,.45,.64,.85];let goal=0,p=0,on=false,raf=0,last=0;
 function frame(dt,t){const still=calm();if(still){let i=0;while(i<4&&goal>bounds[i])i++;p=stops[i]}else p+=(goal-p)*(1-Math.exp(-dt*7));
  const S=p<.27?A:p>=.655&&p<.85?C:B,key=S===A?'a':S===C?'c':p<.655?'b':'d';let f=path(K[key],p);if(cam.aspect<1)f=Math.min(84,f*1.18);
  if(!still){P.x+=Math.sin(t*.5)*.02;P.y+=Math.sin(t*.8)*(S===C?.05:.015)}cam.position.copy(P);cam.up.set(0,1,0);cam.lookAt(Q);if(S===C&&!still)cam.rotateZ(Math.sin(t*.4)*.04);if(Math.abs(cam.fov-f)>.01){cam.fov=f;cam.updateProjectionMatrix()}
  R.toneMappingExposure=S===A?1.35*(1-.25*seg(p,.18,.27)):S===C?1.35:p<.7?1.2:1.75;
  if(S===A&&!still)st.step(dt);if(S===B){wat.material.uniforms.t.value=still?0:t%900;if(!still){for(let i=0;i<N;i++){pos[i*3+1]-=dt*(.35+(i%7)*.05);pos[i*3]+=Math.sin(t+i)*dt*.08;if(pos[i*3+1]<.15)pos[i*3+1]=7}sg.attributes.position.needsUpdate=true}}
  if(S===C){roof.material.uniforms.t.value=still?0:t%900;rays.children.forEach(m=>m.material.opacity=(1-seg(p,.77,.81))*.07+(still?0:(1-seg(p,.77,.81))*.05*Math.sin(t*.7+m.userData.k)));bub.forEach(q=>{const u=q.userData;if(!still)u.k=(u.k+dt*u.v/3)%1;const y=-3.2+u.k*3.1;q.position.set(HX+u.x+Math.sin(t*1.6+u.s)*.05,y,HZ-.4+u.z);const r=u.r*(1+u.k*.6)*(1+1.4*Math.max(0,1-Math.abs(p-.67)/.04));q.scale.set(r,r,1);q.material.opacity=.8*Math.min(1,(1-u.k)*6,u.k*8)})}
  // переходы: пар у двери, всплеск у воды
  const v=still?0:Math.max(1-Math.abs(p-.27)/.055,0),w=still?0:Math.max(1-Math.abs(p-.655)/.018,1-Math.abs(p-.85)/.022,0);veil.style.opacity=Math.max(ease(v),ease(Math.min(1,w*1.3))*.94);veil.style.filter=w>0?'hue-rotate(150deg) saturate(1.6) brightness(.82)':'';
  R.render(S,cam)}
 const tempo=pace(R),loop=t=>{raf=0;const dt=last?Math.max(0,Math.min(.1,(t-last)/1000)):.016;last=t;tempo(dt);frame(dt,t/1000);if(!calm())go();else last=0},go=()=>{if(on&&!raf&&!document.hidden)raf=requestAnimationFrame(loop)};document.addEventListener('visibilitychange',go);
 const ro=new ResizeObserver(()=>{const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;R.setSize(w,h,false);cam.aspect=w/h;third.visible=w>h;cam.updateProjectionMatrix();go()});ro.observe(host);
 // заранее собираем шейдеры, чтобы прокрутка не дёргалась
 for(const S of[A,B,C])R.compile(S,cam);
 return{to(v){goal=v;go()},see(v){on=v;if(v)go();else if(raf){cancelAnimationFrame(raf);raf=0;last=0}},kill(){this.see(false);ro.disconnect();document.removeEventListener('visibilitychange',go);V.kill()},_jump(v){goal=p=v;frame(.016,performance.now()/1000);frame(.016,performance.now()/1000)}}}
