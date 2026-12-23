{
  const QUOTES = ['Поки інші обіцяють, ми робимо', 'Спершу зроби. Потім говори', 'Великі справи не чекають дозволу'];
  const NAMES = ['portal', 'pluses', 'monolith'], TIME = { portal: 2300, pluses: 1700, monolith: 1700 };
  const $ = id => document.getElementById(id), body = document.body, stage = $('stage');
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  let name = 'portal', quote = 0, start = 0, inside = false, dirty = true;

  let render = null;
  try { render = window.createScenes($('gl'), innerWidth < 760 || navigator.hardwareConcurrency < 5); } catch (e) { console.error(e); }
  if (!render) document.documentElement.classList.add('nogl');

  const setQuote = i => { quote = i % 3; $('quote').textContent = QUOTES[quote]; $('qn').textContent = `${quote + 1} з 3`; };
  function choose(n, q) {
    name = n; body.dataset.v = n; leave(); setQuote(q); dirty = true;
    document.querySelectorAll('.seg button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === n));
  }
  function leave() { start = 0; inside = false; body.classList.remove('going'); $('inside').hidden = true; $('intro').inert = false; $('veil').style.opacity = 0; dirty = true; }
  function arrive() { inside = true; start = 0; $('inside').hidden = false; $('in-h').focus({ preventScroll: true }); $('veil').animate?.([{ opacity: 1 }, { opacity: 0 }], { duration: still.matches ? 0 : 700 }); $('veil').style.opacity = 0; }
  function enter() {
    if (start || inside) return;
    $('intro').inert = true; body.classList.add('going');
    if (!render || still.matches) arrive(); else start = performance.now();
  }

  document.querySelectorAll('.seg button').forEach(b => b.onclick = () => { history.replaceState(null, '', '#' + b.dataset.v); choose(b.dataset.v, NAMES.indexOf(b.dataset.v)); });
  $('next').onclick = () => { if (inside) leave(); setQuote(quote + 1); };
  $('enter').onclick = enter;
  $('back').onclick = () => { leave(); $('enter').focus({ preventScroll: true }); };
  const fromHash = () => { const n = location.hash.slice(1); if (NAMES.includes(n)) choose(n, NAMES.indexOf(n)); };
  addEventListener('hashchange', fromHash);
  choose('portal', 0); fromHash();

  /* Курсор або палець: m для ефекту поруч із ним, l для плавного повороту сцени */
  const to = [0, 0], l = [0, 0], m = [9, 9]; let over = false;
  const move = e => {
    const r = stage.getBoundingClientRect(); to[0] = (e.clientX - r.left) / r.width * 2 - 1; to[1] = 1 - (e.clientY - r.top) / r.height * 2;
    if (!over) { m[0] = to[0]; m[1] = to[1]; } over = true;
  };
  stage.addEventListener('pointermove', move); stage.addEventListener('pointerdown', move);
  const out = () => { over = false; to[0] = to[1] = 0; m[0] = m[1] = 9; };
  stage.addEventListener('pointerleave', out); stage.addEventListener('pointercancel', out);
  /* Мишею можна натиснути й на саму сцену; палець грається зі сценою, а входить кнопкою */
  let down = null;
  $('gl').addEventListener('pointerdown', e => down = e.pointerType === 'mouse' && [e.clientX, e.clientY]);
  $('gl').addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 8) enter(); down = null; });
  addEventListener('resize', () => dirty = true);

  let last = 0, clock = 0, old = 0;
  const frame = now => {
    requestAnimationFrame(frame);
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    if (inside || (still.matches && !dirty)) return;
    dirty = false; if (!still.matches) clock += dt;
    const k = 1 - Math.exp(-dt * 5), k2 = 1 - Math.exp(-dt * 12);
    for (const i of [0, 1]) { l[i] += (to[i] - l[i]) * k; if (over) m[i] += (to[i] - m[i]) * k2; }
    const p = start ? Math.min(1, (now - start) / TIME[name]) : 0, e = p * p * (1.6 - .6 * p);
    render(name, { t: clock + 4, e, speed: Math.min(1, Math.max(0, (e - old) / Math.max(dt, .001))) * (start ? 1 : 0), m: still.matches ? [9, 9] : m, lx: still.matches ? -.12 : l[0], ly: still.matches ? 0 : l[1] });
    old = e;
    if (start) { const f = Math.max(0, (p - .74) / .26); $('veil').style.opacity = f * f; if (p >= 1) arrive(); }
  };
  if (render) requestAnimationFrame(frame);
}
