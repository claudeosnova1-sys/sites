/* 3D-поле знаків на чистому WebGL2, без бібліотек. Три вигляди: плюси, мінуси з цифрами та рядки коду на Python.
   Щоб сцена була легкою, кожен знак це плоска картка з картинкою з одного набору знаків,
   а товщину дає темніша копія позаду. Рух, хвилі й реакцію на курсор рахує відеокарта.
   Якщо кадри не встигають, render сам зменшує чіткість і кількість далеких знаків. */
window.createScene = function (canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, powerPreference: 'high-performance' });
  if (!gl) return null;

  /* Набір знаків: 8 × 8 клітинок */
  const CODE = [
    'def build(idea, pages=12, speed=60):',
    'for i in range(0, 128): total += i - 1',
    'x = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]',
    'if lag > 16.7: quality -= 1',
    'import math; r = math.sqrt(x**2 + y**2)',
    'print(f"{done}/{100} + {left} - {bugs}")',
    'while bugs > 0: fix(); bugs -= 1',
    'colors = {"black": 0, "white": 255}',
    'return sum(n * 2 - 1 for n in data[1:-1])',
    'grid = [[0, 1, 1, 0], [1, 0, 0, 1]]  # 0b0110',
    'z = (a + b) * 0.5 - 1024 / 2 ** 8'
  ];
  const chars = ['+', '-', ...new Set('0123456789' + CODE.join('').replace(/[ +-]/g, ''))].slice(0, 64);
  const CELL = 64, pad = document.createElement('canvas'); pad.width = pad.height = CELL * 8;
  const tex = gl.createTexture();
  function atlas() {
    const c = pad.getContext('2d'); c.fillStyle = '#000'; c.fillRect(0, 0, 512, 512); c.fillStyle = '#fff';
    c.font = '700 50px "JetBrains Mono",ui-monospace,Menlo,Consolas,monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    chars.forEach((ch, i) => {
      const x = (i % 8) * CELL + 32, y = (i >> 3) * CELL + 32;
      if (i < 2) { c.fillRect(x - 24, y - 6, 48, 12); if (!i) c.fillRect(x - 6, y - 24, 12, 48); } else c.fillText(ch, x, y + 2);
    });
    gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, pad); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_NEAREST);
  }
  atlas(); document.fonts?.load('700 50px "JetBrains Mono"').then(atlas, () => { });

  const vs = `#version 300 es
  precision highp float;
  layout(location=0) in vec3 v; layout(location=1) in vec4 a; layout(location=2) in float g;
  uniform float t, e, asp, dim, L, code, size; uniform vec2 m, look, cam2; uniform float camz;
  out vec2 uv; out float br;
  mat2 r2(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
  vec4 proj(vec3 p){vec3 q=p-vec3(cam2,camz); q.xz=r2(look.x)*q.xz; q.yz=r2(look.y)*q.yz; return vec4(q.xy*vec2(1.9/asp,1.9),0,-q.z);}
  void main(){
    float z=mod(a.z+t*.45,L)-L+7., s=a.w, dist=camz-z;
    float fog=exp(-max(dist-3.,0.)*.115)*smoothstep(.2,1.4,dist)*smoothstep(-L+7.,-L+13.,z);
    gl_Position=vec4(2,2,2,1); uv=vec2(0); br=0.;
    if(fog<.035||(dist>11.&&mod(v.z,2.)>.5)) return; /* далекі знаки без товщини: її там не видно */
    float y=a.y*(1.75+.34*sin(a.x*.55+t*.8)*cos(z*.42-t*.5)+.0024*z*z);
    vec3 p=vec3(a.x,y,z); vec4 c=proj(p); vec2 n=c.xy/max(c.w,.1);
    vec2 d=(n-m)*vec2(asp,1.); float k=exp(-dot(d,d)*7.), b=e*e;
    /* поруч із курсором код і цифри перетворюються на плюси й мінуси */
    float id=k>.3?step(.5,s)*code:g; if(v.z>1.5&&id>.5) return;
    p.xy+=normalize(d+1e-4)*k*(.5+.09*dist)+normalize(p.xy+vec2(s-.5,.01))*b*(5.+9.*s); p.z+=b*(s-.5)*8.;
    float calm=mix(1.,.22,code);
    float a1=sin(t*.6+a.x*.4+z*.3)*.35*calm+k*3.1+b*9.*s, a2=.5*a.y*calm+k*1.2+b*7.*(1.-s);
        float back=mod(v.z,2.), arm=step(1.5,v.z);
    /* картка обрізана по самому знаку: порожні пікселі коштують стільки ж, скільки й видимі */
    vec2 box=id<.5?(arm>.5?vec2(.24,.8):vec2(.8,.24)):id<1.5?vec2(.8,.24):vec2(.56,.9), f=v.xy*box;
    vec3 q=vec3(f*size*(1.+k*.7),-back*.075);
    q.xy=r2(a1)*q.xy; q.yz=r2(a2)*q.yz;
    uv=(vec2(mod(id,8.),7.-floor(id/8.))+.5+f*.5)/8.;
    float light=(.72+.28*cos(a2*1.3+.5))*(1.+k*.6)*(s>.94?1.9:1.);
    fog*=mix(mix(.3,1.,smoothstep(.05,.45,abs(n.y)))*mix(1.,.1,smoothstep(.68,.92,n.y)),1.,e);
    br=light*fog*dim*mix(.8,.3,back);
    gl_Position=proj(p+q);
  }`;
  const fs = `#version 300 es
  precision mediump float; uniform sampler2D tx; in vec2 uv; in float br; out vec4 o;
  void main(){o=vec4(vec3(texture(tx,uv).r*br),1);}`;
  const pr = gl.createProgram();
  for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const sh = gl.createShader(k); gl.shaderSource(sh, s); gl.compileShader(sh); gl.attachShader(pr, sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
  }
  gl.linkProgram(pr); gl.useProgram(pr);
  const U = {}; for (const n of ['t', 'e', 'asp', 'dim', 'L', 'code', 'size', 'm', 'look', 'cam2', 'camz']) U[n] = gl.getUniformLocation(pr, n);

  /* дві смуги (плюс складається з обох), кожна з темнішою копією позаду */
  const quad = []; for (const back of [1, 3, 0, 2]) for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) quad.push(x, y, back);
  const QB = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, QB); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(quad), gl.STATIC_DRAW);

  /* full: повна кількість знаків, half: удвічі менше стовпців для слабких пристроїв */
  const mixed = () => { const r = Math.random(); return r < .4 ? '-' : r < .55 ? '+' : String(Math.random() * 10 | 0); };
  function field(code, cols, dx, dz, rows) {
    const d = []; let n = 0;
    for (let z = 0; z < rows; z++) for (const side of [-1, 1]) {
      const line = code === 2 ? Array.from({ length: cols }, mixed).join('') : code ? (CODE[(z * 2 + (side > 0 ? 5 : 0)) % CODE.length] + '   ' + CODE[(z * 3 + 4) % CODE.length]).padEnd(cols).slice(0, cols) : '';
      for (let x = 0; x < cols; x++) {
        if (code && line[x] === ' ') continue;
        d.push((x - (cols - 1) / 2) * dx, side, z * dz, Math.random(), code ? chars.indexOf(line[x]) : 0); n++;
      }
    }
    const va = gl.createVertexArray(); gl.bindVertexArray(va);
    gl.bindBuffer(gl.ARRAY_BUFFER, QB); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 20, 0); gl.vertexAttribDivisor(1, 1);
    gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 20, 16); gl.vertexAttribDivisor(2, 1);
    return { va, n, L: rows * dz };
  }
  const SETS = {
    plus: [field(0, 46, .66, .66, 40), field(0, 28, .66, .9, 24)],
    num: [field(2, 46, .66, .66, 40), field(2, 28, .66, .9, 24)],
    code: [field(1, 74, .36, .78, 34), field(1, 46, .36, 1.05, 22)]
  };
  gl.enable(gl.BLEND); gl.blendEquation(gl.MAX); gl.clearColor(0, 0, 0, 1);

  /* Рівні якості: [чіткість, набір]. Старт із середини, далі за виміряною швидкістю */
  const LEVELS = [[1.5, 0], [1.2, 0], [1, 0], [.8, 0], [.8, 1], [.6, 1], [.45, 1]];
  let level = Math.max(devicePixelRatio > 1.3 ? 1 : 2, innerWidth < 760 ? 1 : 0), sum = 0, frames = 0, wait = 30, fps = 0, ups = 0;
  function pace(dt) {
    if (dt > .25) return;
    if (wait) { wait--; return; }
    sum += dt; if (++frames < 40) return;
    const ms = sum / frames * 1000; fps = Math.round(1000 / ms); sum = frames = 0;
    if (ms > 20 && level < LEVELS.length - 1) { level += ms > 34 ? 2 : 1; level = Math.min(level, LEVELS.length - 1); wait = 15; ups = 99; }
    else if (ms < 17.5 && level > 0 && LEVELS[level - 1][0] <= (devicePixelRatio || 1) && ups < 1) { level--; ups++; wait = 15; }
  }
  /* s: kind вигляд, t час, dt тривалість кадру, e розліт 0…1, dim яскравість, m курсор, lx і ly нахил камери */
  function render(s) {
    if (s.dt) pace(s.dt);
    const [q, set] = LEVELS[level], dpr = Math.min(devicePixelRatio || 1, 2), k = Math.min(q, dpr, 1440 / Math.min(canvas.clientWidth, canvas.clientHeight));  /* не більше 1440p */
    const w = Math.max(1, Math.round(canvas.clientWidth * k)), h = Math.max(1, Math.round(canvas.clientHeight * k));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    const f = SETS[s.kind][canvas.clientWidth < 760 && s.kind !== 'code' ? 1 : set];
    gl.viewport(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindVertexArray(f.va);
    gl.uniform1f(U.t, s.t); gl.uniform1f(U.e, s.e); gl.uniform1f(U.asp, w / h); gl.uniform1f(U.dim, s.dim ?? 1); gl.uniform1f(U.L, f.L);
    gl.uniform1f(U.code, s.kind === 'plus' ? 0 : 1); gl.uniform1f(U.size, s.kind === 'plus' ? .226 : .27); gl.uniform2fv(U.m, s.m);
    gl.uniform2f(U.look, s.lx * .1, -s.ly * .08); gl.uniform2f(U.cam2, s.lx * .5, s.ly * .25); gl.uniform1f(U.camz, 6.5 - 10.5 * s.e);
    gl.drawArraysInstanced(gl.TRIANGLES, 0, 24, f.n);
  }
  render.info = () => ({ fps, level, sharp: canvas.width + '×' + canvas.height });
  return render;
};
