{
  const $ = id => document.getElementById(id), body = document.body, { WORKS, TEAM, CONTACTS } = window;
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

  /* Сторінка роботи. Жива версія важка, тому завантажується лише після натискання */
  function project(w) {
    const next = works[(works.indexOf(w) + 1) % works.length];
    $('project').innerHTML = `
      <div class="top"><h1 id="p-h" tabindex="-1">${esc(w.title)}</h1><p class="lead">${esc(w.short)}</p></div>
      <figure class="cover">${pic(w.cover, w.coverAlt, 1536, 1024, 'Головний екран')}</figure>
      ${w.facts ? `<dl class="facts">${w.facts.map(([n, t]) => `<div><dt>${esc(t)}</dt><dd>${esc(n)}</dd></div>`).join('')}</dl>` : ''}
      <section class="band task"><h2>Завдання</h2><p>${esc(w.task)}</p></section>
      <section class="band"><h2>${esc(w.stepsTitle || 'Як зроблено')}</h2><div class="steps">${w.steps.map(([h, t, src, alt]) => `<div>${pic(src, alt, 390, 800, 'Екран телефона')}<h3>${esc(h)}</h3><p>${esc(t)}</p></div>`).join('')}</div></section>
      <section class="try"><div class="txt"><h2>Результат</h2><p>${esc(w.result)}</p>${w.demo ? '<button class="btn" id="open">Відкрити на весь екран</button>' : ''}${w.note ? `<small>${esc(w.note)}</small>` : ''}</div>
      <div class="phone">${pic(w.phone, w.phoneAlt, 390, 800, 'Жива версія сайту')}</div></section>
      <div class="end"><a class="btn" href="#roboty">Усі роботи</a><a class="btn" href="#kontakty">Написати нам</a>${next !== w ? `<a class="btn" href="#${next.id}">Далі: ${esc(next.title)}</a>` : ''}</div>`;
    if (w.demo) $('open').onclick = () => { $('fullbox').innerHTML = `<iframe src="${w.demo}" title="${esc(w.title)}"></iframe>`; $('full').showModal(); history.pushState({ full: 1 }, '');
      /* Esc усередині живої версії теж її закриває, якщо там не відкрито власне вікно */
      const f = $('fullbox').firstChild;
      f.onload = () => { try { const d = f.contentDocument; d.addEventListener('keydown', e => e.key === 'Escape' && !d.querySelector('dialog[open]') && $('full').close(), true); } catch {} };
    };
  }
  /* Команда й контакти */
  $('coders').innerHTML = TEAM.map(n => `<li><b>${esc(n)}</b></li>`).join('');
  $('ways').innerHTML = CONTACTS.map(([n, text, url]) => url
    ? `<li><a href="${esc(url)}"${url.startsWith('http') ? ' target="_blank" rel="noopener"' : ''}><b>${esc(n)}</b><span>${esc(text)}</span></a></li>`
    : `<li class="soon"><b>${esc(n)}</b><span>тут буде адреса</span></li>`).join('');

  $('close').onclick = () => $('full').close();
  /* «Назад» на телефоні закриває живу версію, а не сторінку проєкту */
  $('full').addEventListener('close', () => { $('fullbox').innerHTML = ''; if (history.state?.full) history.back(); });
  addEventListener('popstate', () => $('full').open && $('full').close());

  /* Екрани: вхід, роботи, сторінка роботи. Адреса після # дає посилання на кожен */
  let view = 'intro', start = 0, settle = 1;
  const PAGES = { roboty: 'works', komanda: 'team', kontakty: 'contacts' };
  const HEAD = { intro: 'enter', works: 'w-h', project: 'p-h', team: 't-h', contacts: 'c-h' }, NAME = { works: 'Роботи', team: 'Команда', contacts: 'Контакти' };
  const route = () => { const h = location.hash.slice(1), w = works.find(x => x.id === h); return w ? ['project', w] : PAGES[h] ? [PAGES[h]] : ['intro']; };
  function show(first) {
    const [v, w] = route(), from = view;
    const swap = () => {
      if ($('full').open) $('full').close();
      view = v; body.dataset.view = v; start = 0; body.classList.remove('going');
      for (const n of Object.keys(HEAD)) $(n).hidden = n !== v;
      if (w) project(w); else $('project').innerHTML = '';
      document.title = w ? w.title : NAME[v] || 'Портфоліо';
      $('works').classList.toggle('come', v === 'works' && from === 'intro');
      document.querySelectorAll('nav a').forEach(a => PAGES[a.hash.slice(1)] === (v === 'project' ? 'works' : v) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
      scrollTo(0, 0);
      if (!first) $(HEAD[v]).focus({ preventScroll: true });
      dirty = true;
    };
    swap();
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

  let last = 0, clock = 4, odd = false;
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
    }
    /* поза входом тло тихе, тож вистачає половини кадрів */
    if (view !== 'intro' && settle < .02 && (odd = !odd) && !still.matches) return;
    render?.({ t: clock, dt: still.matches || view !== 'intro' ? 0 : raw, e, dim, calm: view !== 'intro', m: still.matches ? [9, 9] : m, lx: l[0], ly: l[1] });
  };
  addEventListener('hashchange', () => show());
  show(true);
  requestAnimationFrame(frame);
}
