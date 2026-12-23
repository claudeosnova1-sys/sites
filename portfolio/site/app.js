{
  const $ = id => document.getElementById(id), body = document.body, WORKS = window.WORKS;
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

  let render = null, dirty = true;
  try { render = window.createScene($('gl'), () => dirty = true); } catch (e) { console.error(e); }
  if (!render) document.documentElement.classList.add('nogl');

  /* Немає картинки чи тексту, показуємо підписане місце під них */
  const pic = (src, alt, w, h, label, cls = '') => src
    ? `<img class="${cls}" src="${src}" width="${w}" height="${h}" alt="${esc(alt || '')}">`
    : `<div class="ph ${cls}" style="aspect-ratio:${w}/${h}"><i></i><span>${label}</span></div>`;
  const BLANK = {
    short: 'Тут буде одне речення про сайт: що це і для кого.',
    task: 'Тут буде завдання: кому й навіщо був потрібен сайт.',
    steps: [['Крок 1', 'З чого почали.'], ['Крок 2', 'Яке рішення знайшли.'], ['Крок 3', 'Як довели до готового.']],
    result: 'Тут буде результат і кнопка, яка відкриває готовий сайт.'
  };
  const works = WORKS.map((w, i) => ({ ...BLANK, title: `Проєкт ${i + 1}`, ...w }));

  /* Список робіт */
  $('list').innerHTML = works.map(w => `<a class="work" href="#${w.id}">
    <div class="txt"><h3>${esc(w.title)}</h3><p class="lead">${esc(w.short)}</p><span class="btn">Відкрити проєкт</span></div>
    <div class="duo"><div>${pic(w.cover, w.coverAlt, 1536, 1024, 'Головний екран', 'wide')}${pic(w.phone, w.phoneAlt, 390, 800, 'Телефон', 'tall')}</div></div></a>`).join('');

  /* Сторінка роботи */
  function project(w) {
    const next = works[(works.indexOf(w) + 1) % works.length];
    $('project').innerHTML = `
      <div class="top"><h1 id="p-h" tabindex="-1">${esc(w.title)}</h1><p class="lead">${esc(w.short)}</p></div>
      <figure class="cover">${pic(w.cover, w.coverAlt, 1536, 1024, 'Головний екран')}</figure>
      ${w.facts ? `<dl class="facts">${w.facts.map(([n, t]) => `<div><dt>${esc(t)}</dt><dd>${esc(n)}</dd></div>`).join('')}</dl>` : ''}
      <section class="band task"><h2>Завдання</h2><p>${esc(w.task)}</p></section>
      <section class="band"><h2>Як зроблено</h2><div class="steps">${w.steps.map(([h, t, src, alt]) => `<div>${pic(src, alt, 390, 800, 'Екран телефона')}<h3>${esc(h)}</h3><p>${esc(t)}</p></div>`).join('')}</div></section>
      <section class="try"><div class="txt"><h2>Результат</h2><p>${esc(w.result)}</p>${w.demo ? '<button class="btn" id="open">Відкрити на весь екран</button>' : ''}${w.note ? `<small>${esc(w.note)}</small>` : ''}</div>
      <div class="phone">${w.demo ? `<iframe loading="lazy" src="${w.demo}" title="${esc(w.title)}: жива версія"></iframe>` : '<div class="ph"><i></i><span>Жива версія сайту</span></div>'}</div></section>
      <div class="end"><a class="btn" href="#roboty">Усі роботи</a>${next !== w ? `<a class="btn" href="#${next.id}">Далі: ${esc(next.title)}</a>` : ''}</div>`;
    if (w.demo) $('open').onclick = () => { $('fullbox').innerHTML = `<iframe src="${w.demo}" title="${esc(w.title)}"></iframe>`; $('full').showModal(); history.pushState({ full: 1 }, ''); };
  }
  $('close').onclick = () => $('full').close();
  /* «Назад» на телефоні закриває живу версію, а не сторінку проєкту */
  $('full').addEventListener('close', () => { $('fullbox').innerHTML = ''; if (history.state?.full) history.back(); });
  addEventListener('popstate', () => $('full').open && $('full').close());

  /* Екрани: вхід, роботи, сторінка роботи. Адреса після # дає посилання на кожен */
  let view = 'intro', start = 0, settle = 1;
  const route = () => { const h = location.hash.slice(1), w = works.find(x => x.id === h); return w ? ['project', w] : h === 'roboty' ? ['works'] : ['intro']; };
  function show(first) {
    const [v, w] = route(), from = view, cover = document.querySelector(`.work[href="#${w?.id}"] .wide`);
    const swap = () => {
      if ($('full').open) $('full').close();
      view = v; body.dataset.view = v; start = 0; body.classList.remove('going');
      for (const n of ['intro', 'works', 'project']) $(n).hidden = n !== v;
      if (w) project(w); else $('project').innerHTML = '';
      document.title = w ? w.title : v === 'works' ? 'Роботи' : 'Портфоліо';
      $('works').classList.toggle('come', v === 'works' && from === 'intro');
      scrollTo(0, 0);
      if (!first) (v === 'project' ? $('p-h') : v === 'works' ? $('w-h') : $('enter')).focus({ preventScroll: true });
      dirty = true;
    };
    /* Знімок роботи плавно виростає в обкладинку сторінки */
    if (!first && from === 'works' && cover && document.startViewTransition && !still.matches) {
      cover.style.viewTransitionName = 'cover';
      document.startViewTransition(() => { cover.style.viewTransitionName = ''; swap(); document.querySelector('.cover>*').style.viewTransitionName = 'cover'; });
    } else swap();
  }
  function enter() {
    if (start || view !== 'intro') return;
    if (!render || still.matches) { location.hash = 'roboty'; return; }
    body.classList.add('going'); start = performance.now();
  }
  $('enter').onclick = e => { e.stopPropagation(); enter(); };
  /* Мишею можна натиснути будь-де, пальцем лише на кнопку: палець грається з кодом */
  $('intro').addEventListener('click', e => e.pointerType === 'mouse' && enter());

  /* Курсор або палець */
  const to = [0, 0], l = [0, 0], m = [9, 9]; let over = false;
  const move = e => {
    to[0] = e.clientX / innerWidth * 2 - 1; to[1] = 1 - e.clientY / innerHeight * 2;
    if (!over) { m[0] = to[0]; m[1] = to[1]; } over = true;
  };
  const out = () => { over = false; to[0] = to[1] = 0; m[0] = m[1] = 9; };
  addEventListener('pointermove', move, { passive: true }); addEventListener('pointerdown', move, { passive: true });
  document.documentElement.addEventListener('pointerleave', out); addEventListener('pointercancel', out);
  addEventListener('pointerup', e => e.pointerType !== 'mouse' && out());
  addEventListener('resize', () => dirty = true);

  let last = 0, clock = 4;
  const frame = now => {
    requestAnimationFrame(frame);
    const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now;
    if (view === 'project' || (still.matches && !dirty)) return;
    dirty = false; if (!still.matches) clock += dt;
    const k = 1 - Math.exp(-dt * 5), k2 = 1 - Math.exp(-dt * 12);
    for (const i of [0, 1]) { l[i] += (to[i] - l[i]) * k; if (over) m[i] += (to[i] - m[i]) * k2; }
    let e = 0, dim = 1;
    if (view === 'intro') {
      const p = start ? Math.min(1, (now - start) / 1500) : 0;
      e = p * p * (1.6 - .6 * p); dim = 1 - Math.max(0, (p - .6) / .4); settle = 1;
      if (p >= 1) { start = 0; location.hash = 'roboty'; dim = 0; }
    } else {
      /* код збирається знову, але тихіше, щоб не заважати роботам */
      settle = still.matches ? 0 : settle * Math.exp(-dt * 2.6); e = settle; dim = .3 * (1 - settle);
      $('list').style.setProperty('--tx', l[0].toFixed(3)); $('list').style.setProperty('--ty', l[1].toFixed(3));
    }
    render?.({ t: clock, dt: still.matches ? 0 : raw, e, dim, m: still.matches ? [9, 9] : m, lx: l[0], ly: l[1] });
  };
  addEventListener('hashchange', () => show());
  show(true);
  requestAnimationFrame(frame);
}
