/* Три 3D-входи на чистому WebGL2, без бібліотек.
   Кожна сцена малює одну просту форму багато разів; рух рахує відеокарта. */
window.createScenes = function (canvas, light) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
  if (!gl) return null;
  const R = Math.random, TAU = Math.PI * 2;

  const HEAD = `#version 300 es
  precision highp float;
  uniform float t, e, asp, speed; uniform vec2 m, look; uniform vec3 cam;
  mat2 r2(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
  `;
  const PROJ = `
  vec4 proj(vec3 p){vec3 v=p-cam; v.xz=r2(look.x)*v.xz; v.yz=r2(look.y)*v.yz;
    return vec4(v.x*1.9/asp, v.y*1.9, -1.002*v.z-.1, -v.z);}
  `;
  const FRAG = HEAD + 'out vec4 o;\n';

  function program(vs, fs) {
    const p = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, HEAD + PROJ + vs], [gl.FRAGMENT_SHADER, FRAG + fs]]) {
      const sh = gl.createShader(k); gl.shaderSource(sh, s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    const u = {};
    for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
    return { p, u };
  }
  /* mesh: [розмір, дані][] для вершин, inst: те саме для копій */
  function vao(mesh, inst) {
    const a = gl.createVertexArray(); gl.bindVertexArray(a); let loc = 0;
    for (const [list, div] of [[mesh, 0], [inst, 1]]) for (const [size, data] of list) {
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(loc++, div);
    }
    return { a, verts: mesh[0][1].length / mesh[0][0], count: inst.length ? inst[0][1].length / inst[0][0] : 1 };
  }
  function draw(pr, v, set, extra) {
    gl.useProgram(pr.p); gl.bindVertexArray(v.a);
    const all = { ...set, ...extra };
    for (const n in pr.u) { const x = all[n]; Array.isArray(x) ? gl['uniform' + x.length + 'fv'](pr.u[n], x) : gl.uniform1f(pr.u[n], x); }
    gl.drawArraysInstanced(gl.TRIANGLES, 0, v.verts, v.count);
  }
  function box(hx, hy, hz) {
    const v = [], n = [];
    for (const [a, b, c] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const s of [1, -1]) for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) {
      const p = [0, 0, 0], q = [0, 0, 0]; p[a] = s; p[b] = i; p[c] = j; q[a] = s;
      v.push(p[0] * hx, p[1] * hy, p[2] * hz); n.push(...q);
    }
    return [v, n];
  }
  const QUAD = [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1];

  /* А. Портал: кільця зі світлових штрихів ідуть углиб */
  const streaks = [], N = light ? 5200 : 10500;
  for (let i = 0; i < N; i++) {
    const main = i < N * .5, ring = main ? 0 : 1 + (R() * 15 | 0), g = R() * R();
    streaks.push(R() * TAU, main ? (R() < .72 ? g * .5 : (R() - .3) * 1.5) : R() * .22, main ? (R() - .5) * .5 : -ring * 4.5 + (R() - .5), R());
  }
  const portal = program(`
  layout(location=0) in vec2 q; layout(location=1) in vec4 a; uniform float rad;
  out vec2 uv; out float br;
  void main(){
    float far=step(a.z,-2.), s=a.w;
    float an=a.x+t*(.1+.35*s)*(1.-far*.6)*mix(1.,-1.,step(.86,s));
    float r=rad*(1.+a.y*.42+.018*sin(an*5.+t*1.3+s*6.)+.05*sin(an*2.-t*.7));
    vec3 p=vec3(cos(an)*r,sin(an)*r,a.z+sin(an*3.+t)*.1);
    vec4 c0=proj(p); vec2 d=(c0.xy/max(c0.w,.1)-m)*vec2(asp,1.);
    float near=exp(-dot(d,d)*9.)*(1.-far);
    p.xy*=1.+near*.16; p.z+=near*1.2;
    vec3 tan=normalize(vec3(-sin(an),cos(an),.0)+vec3(0,0,speed*3.));
    vec3 side=normalize(cross(tan,normalize(cam-p)));
    float len=(.05+.22*s*s)*(1.+speed*5.), w=.006+.012*fract(s*7.);
    vec4 c=proj(p+tan*q.x*len+side*q.y*w);
    gl_Position=c; uv=q;
    float dist=max(cam.z-p.z,0.);
    br=(.35+.65*fract(s*13.))*mix(1.,(.5+3.5*e)*exp(-dist*.035),far)*smoothstep(.1,1.2,dist)*(1.+near*2.);
  }`, `
  in vec2 uv; in float br;
  void main(){float f=(1.-uv.y*uv.y)*(1.-uv.x*uv.x);o=vec4(vec3(f*br),1);}`);
  const halo = program(`
  layout(location=0) in vec2 q; uniform float rad; out vec2 uv;
  void main(){uv=q*2.2; gl_Position=proj(vec3(uv*rad,0));}`, `
  in vec2 uv;
  void main(){float r=length(uv),a=atan(uv.y,uv.x);
    float b=.72+.28*sin(a*2.-t*.6)+.14*sin(a*5.+t*.9), d=r-1.02;
    float g=d>0.?exp(-d*4.2)*.34:exp(d*13.)*.42; g+=exp(-d*d*2600.)*.9;
    g*=b*smoothstep(2.2,1.5,r);
    g+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5)-.5)/200.;
    o=vec4(vec3(max(g,0.)),1);}`);
  const vStreak = vao([[2, QUAD]], [[4, streaks]]), vQuad = vao([[2, QUAD]], []);

  /* Б. Плюси: підлога і стеля з тисяч плюсів */
  const cells = [], cols = light ? 30 : 50, rows = 46;
  for (const side of [-1, 1]) for (let x = 0; x < cols; x++) for (let z = 0; z < rows; z++) cells.push((x - (cols - 1) / 2) * .66, side, z * .66, R());
  const [b1, n1] = box(.17, .042, .042), [b2, n2] = box(.042, .17, .042);
  const plus = program(`
  layout(location=0) in vec3 v; layout(location=1) in vec3 n; layout(location=2) in vec4 a;
  out vec3 nn; out float fog, hot;
  void main(){
    float L=${(rows * .66).toFixed(2)}, z=mod(a.z+t*.45,L)-L+7.;
    float y=a.y*(1.75+.34*sin(a.x*.55+t*.8)*cos(z*.42-t*.5)+.02*(z*z)*.12);
    vec3 p=vec3(a.x,y,z); vec4 c=proj(p);
    vec2 d=(c.xy/max(c.w,.1)-m)*vec2(asp,1.); float k=exp(-dot(d,d)*7.);
    vec2 dir=normalize(d+1e-4);
    p.xy+=dir*k*(.5+.09*max(cam.z-z,0.)); 
    float b=e*e; p.xy+=normalize(p.xy+vec2(a.w-.5,.01))*b*(5.+9.*a.w); p.z+=b*(a.w-.5)*8.;
    vec3 q=v*(1.+k*.7), m2=n;
    float s1=sin(t*.6+a.x*.4+z*.3)*.35+k*3.1+b*9.*a.w, s2=.5*a.y+k*2.+b*7.*(1.-a.w);
    q.xy=r2(s1)*q.xy; m2.xy=r2(s1)*m2.xy; q.yz=r2(s2)*q.yz; m2.yz=r2(s2)*m2.yz;
    gl_Position=proj(p+q); nn=m2; hot=k;
    float dist=cam.z-p.z; fog=exp(-max(dist-3.,0.)*.115)*smoothstep(.2,1.4,dist)*smoothstep(-L+7.,-L+13.,z)*(a.w>.94?1.9:1.);
    float sy=c.y/max(c.w,.1); fog*=mix(mix(.3,1.,smoothstep(.05,.45,abs(sy)))*mix(1.,.1,smoothstep(.68,.92,sy)),1.,e);
  }`, `
  in vec3 nn; in float fog, hot;
  void main(){vec3 n=normalize(nn);
    float l=.16+.62*max(dot(n,normalize(vec3(-.4,.55,.75))),0.)+.35*max(dot(n,normalize(vec3(.8,-.5,.3))),0.);
    o=vec4(vec3(l*(1.+hot*.6)*fog),1);}`);
  const vPlus = vao([[3, [...b1, ...b2]], [3, [...n1, ...n2]]], [[4, cells]]);

  /* В. Моноліт: чорні глянцеві блоки, зібрані в плиту */
  const blocks = [], S = [.29, .29, .3], G = [4, 8, 2];
  for (let x = 0; x < G[0]; x++) for (let y = 0; y < G[1]; y++) for (let z = 0; z < G[2]; z++)
    blocks.push((x - (G[0] - 1) / 2) * S[0] * 2, (y - (G[1] - 1) / 2) * S[1] * 2, (z - (G[2] - 1) / 2) * S[2] * 2, R());
  const [b3, n3] = box(...S.map(s => s - .006));
  const mono = program(`
  layout(location=0) in vec3 v; layout(location=1) in vec3 n; layout(location=2) in vec4 a;
  uniform vec3 at; uniform vec2 rot; uniform float size, flip; out vec3 nn, wp, lp; out float fade;
  void main(){
    float b=e*e;
    vec3 c=a.xyz, w=c; w.xz=r2(rot.x)*w.xz; w.yz=r2(rot.y)*w.yz;
    vec4 s=proj(w*size+at); vec2 d=(s.xy/s.w-m)*vec2(asp,1.); float k=exp(-dot(d,d)*13.)*(1.-e);
    c.z+=sign(c.z)*(k*.42+.035*sin(t*1.1+a.w*40.)*step(.6,a.w));
    c+=normalize(c+vec3(0,0,.01))*b*(3.+6.*a.w)+vec3(0,0,b*3.*(a.w-.3));
    vec3 q=v, m2=n+(v*.3+a.xyz*vec3(.2,.1,0.))*(1.-abs(n));
    float r=b*(a.w-.5)*9.; q.xy=r2(r)*q.xy; m2.xy=r2(r)*m2.xy; q.xz=r2(r*1.3)*q.xz; m2.xz=r2(r*1.3)*m2.xz;
    vec3 p=c+q; p.xz=r2(rot.x)*p.xz; m2.xz=r2(rot.x)*m2.xz; p.yz=r2(rot.y)*p.yz; m2.yz=r2(rot.y)*m2.yz;
    p=p*size+at; fade=1.;
    if(flip>0.){float fl=at.y-2.62*size; fade=.3*exp(-(p.y-fl)*1.1)*(1.-e); p.y=2.*fl-p.y; m2.y=-m2.y;}
    wp=p; nn=m2; lp=v/vec3(${S.map(s => s.toFixed(3)).join()}); gl_Position=proj(p);
  }`, `
  in vec3 nn, wp, lp; in float fade;
  float band(float x,float c,float w,float s){return smoothstep(w+s,w,abs(x-c));}
  void main(){
    vec3 n=normalize(nn), v=normalize(wp-cam), r=reflect(v,n);
    float az=atan(r.x,r.z), el=r.y;
    float L=band(az,-1.15,.16,.12)*band(el,.1,.62,.2)*1.25;
    L+=band(az,1.5,.05,.05)*band(el,.0,.8,.15)*1.1;
    L+=smoothstep(.62,.95,el)*.75;
    L+=band(az,.35,.5,.6)*band(el,.42,.05,.12)*.5;
    float f=pow(1.-max(dot(-v,n),0.),4.);
    vec3 al=abs(lp); float mid=max(min(al.x,al.y),min(max(al.x,al.y),al.z)), edge=smoothstep(.93,1.,mid);
    float c=.016+L*(.62+.38*f)+f*.10+edge*(.05+.25*L);
    c+=e*.5*smoothstep(0.,1.,e);
    o=vec4(vec3(c*fade),1);}`);
  const glow = program(`
  layout(location=0) in vec2 q; uniform vec3 at; uniform float size; out vec2 uv;
  void main(){uv=q; gl_Position=proj(at+vec3(q*size*(5.+e*8.),-1.2*size));}`, `
  in vec2 uv; void main(){float r=length(uv*vec2(1.15,.9));
    float g=exp(-r*r*7.)*.13*(1.-r)+e*exp(-r*r*(9.-6.*e))*1.4;
    g+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5)-.5)/200.; o=vec4(vec3(max(g*smoothstep(1.,.7,r),0.)),1);}`);
  const vMono = vao([[3, b3], [3, n3]], [[4, blocks]]);

  gl.clearColor(0, 0, 0, 1); gl.blendFunc(gl.ONE, gl.ONE); gl.depthFunc(gl.LEQUAL);
  const lerp = (a, b, k) => a + (b - a) * k;

  return function render(name, s) {
    const dpr = Math.min(devicePixelRatio || 1, light ? 1.5 : 1.75), w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const asp = w / h, half = 9 * asp / 1.9, set = { t: s.t, e: s.e, asp, speed: s.speed, m: s.m, look: [s.lx * .1, -s.ly * .08], cam: [0, 0, 9] };
    if (name === 'portal') {
      set.rad = Math.min(3.15, half * .84); /* камера облітає портал, його центр лишається на місці */
      const cx = s.lx * 2.6 * (1 - s.e), cy = s.ly * 2 * (1 - s.e);
      set.cam = [cx, cy, lerp(9, -52, s.e)]; set.look = [Math.atan(cx / 9), Math.atan(cy / 9)];
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND);
      if (set.cam[2] > .3) draw(halo, vQuad, set);
      draw(portal, vStreak, set);
    } else if (name === 'pluses') {
      set.cam = [s.lx * .5, s.ly * .25, lerp(6.5, -4, s.e)];
      gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); draw(plus, vPlus, set);
    } else {
      const tall = canvas.clientWidth <= 700, size = tall ? Math.min(.92, half * .42) : 1.42;
      const own = { at: [lerp(tall ? 0 : half * .5, 0, s.e), tall ? 1.55 : .25, 0], size, rot: [-.55 + s.lx * .55 + Math.sin(s.t * .4) * .14, s.ly * .28 + .06], flip: 0 };
      set.cam = [0, 0, lerp(9, 3, s.e)];
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); draw(glow, vQuad, set, own);
      gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
      draw(mono, vMono, set, { ...own, flip: 1 }); draw(mono, vMono, set, own);
    }
  };
};
