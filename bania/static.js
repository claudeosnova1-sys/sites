// Делает макет видимым без скриптов: Telegram и «Файлы» на iPhone показывают HTML, но код в нём не запускают.
// Запуск после build.py: node static.js. Готовые блоки, внутренние страницы и кадры 3D вписываются в index.html,
// а в обычном браузере скрипт убирает их (.nj) и включает всё как раньше.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const F = path.join(__dirname, 'index.html'), src = fs.readFileSync(F, 'utf8'), still = n => 'data:image/webp;base64,' + fs.readFileSync(path.join(__dirname, 'img/still', n + '.webp')).toString('base64');
const names = fs.readdirSync(path.join(__dirname, 'img/still')).map(f => f.replace('.webp', '')), S = Object.fromEntries(names.map(n => [n, still(n)]));
if (src.includes('class="sp nj"')) { console.log('уже готово: сначала python3 build.py'); process.exit(1); }
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({viewport: {width: 390, height: 844}, reducedMotion: 'reduce'})).newPage(), bad = []; p.on('pageerror', e => bad.push(e.message));
  // без 3D: берём только тексты и вёрстку
  await p.addInitScript(() => { HTMLCanvasElement.prototype.getContext = (g => function (t, ...a) { return /webgl/.test(t) ? null : g.call(this, t, ...a); })(HTMLCanvasElement.prototype.getContext); window.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} }; });
  await p.goto('file://' + F, {waitUntil: 'load'}); await p.waitForSelector('.bath'); await p.waitForFunction(() => PG.uk);
  const out = await p.evaluate(async S => {
    const A = (cls, href, text, html) => { const a = el('a', cls + ' nj', text); a.href = href; if (/^http/.test(href)) { a.target = '_blank'; a.rel = 'noopener'; } a.style.textDecoration = 'none'; if (html) a.innerHTML = html; return a; }, pic = (n, alt) => { const i = el('img', 'sti'); i.src = S[n]; i.alt = alt; return i; };
    const slug = i => '#/lazni/' + SLUG[i], bare = e => { const c = e.cloneNode(true); c.querySelectorAll('[id]').forEach(x => x.removeAttribute('id')); return c; };
    // кнопки, которым нужен скрипт, превращаются в ссылки
    const links = r => r.querySelectorAll('button').forEach(k => {
      const c = [...k.classList].filter(x => x !== 'tocart').join(' '), d = k.dataset, t = k.textContent.trim();
      if ('cart' in d && !k.matches('.bag')) k.after(A(c || 'btn hot', '#kontakty', 'Забронювати'));
      else if (d.take != null) k.after(A(c, '#kontakty', 'Забронювати'));
      else if (d.foto != null && k.matches('.btn')) k.after(A(c, slug(d.foto), 'Фото і 3D'));
      else if ('soon' in d) { const a = A(c, 'https://t.me/+380972327080', '', k.innerHTML); a.setAttribute('aria-label', 'Telegram'); k.after(a); }
      else if (k.matches('.menu')) { const a = A('menu', '#nav', '', k.innerHTML); a.setAttribute('aria-label', 'Меню'); k.after(a); } });
    const shelf = r => r.querySelectorAll('.sh-s').forEach(e => e.after(Object.assign(el('div', 'nj'), {innerHTML: pic('polytsia', 'Полиця з послугами: віники, мангал, вугілля, рушники').outerHTML})));
    const pages = []; for (const s of Object.keys(PG.uk)) { location.hash = '#/' + s; await new Promise(r => setTimeout(r, 60)); const x = el('section', 'sp nj'); x.id = '/' + s; const c = bare(pageEl); shelf(c); links(c);
      c.querySelectorAll('button').forEach(k => { if (k.matches('.sh-n')) return; const im = k.querySelector('img'); if (im && !k.matches('.btn')) { const d = k.dataset.foto != null && !s.startsWith('lazni/') ? el('a') : el('div'); if (d.tagName === 'A') d.href = slug(k.dataset.foto); d.className = k.className; d.append(...k.childNodes); k.replaceWith(d); } else k.remove(); });
      c.querySelectorAll('img[data-p]').forEach(m => { m.removeAttribute('src'); m.removeAttribute('loading'); });
      const j = SLUG.indexOf(s.replace('lazni/', '')); if (s.startsWith('lazni/') && j >= 0) { const id = BATHS[j].id, reel = (h, li) => { const w = el('section', 'rlh'), u = el('ul', 'rl3'); w.append(el('h2', '', h)); u.append(...li); w.append(u); return w; };
        const tour = reel('Прогулянка в 3D', [['outside', 'Зовні'], ['steam', 'Парна'], ['lounge', 'Зал відпочинку']].map(([r, n]) => { const li = el('li'), m = pic(id + '-' + r, n); m.className = ''; li.append(m, el('span', '', n)); return li; })), all = reel('Усі фото', [...Array(FOTO[j]).keys()].map(k => { const li = el('li'), m = el('img'); m.dataset.p = id + '-' + String(k + 1).padStart(2, '0'); m.alt = 'Фото ' + (k + 1); li.append(m); return li; })); const a = c.children[0]; a.after(tour, all); c.querySelectorAll('.mos').forEach(m => m.remove()); c.querySelectorAll('.btn.nj').forEach(k => /^Фото/.test(k.textContent) && k.remove()); }
      c.querySelectorAll('.bk p').forEach(q => { if (/Оберіть лазню/.test(q.textContent)) q.textContent = 'Зателефонуйте або напишіть нам: підкажемо лазню і підтвердимо час.'; });
      x.innerHTML = c.innerHTML; pages.push(x.outerHTML); }
    location.hash = ''; await new Promise(r => setTimeout(r, 100)); document.title = L().title;
    links(document); shelf(document.querySelector('#main'));
    document.querySelectorAll('.bath').forEach((li, i) => li.querySelector('.cost').after(el('div', 'nj two', `у вихідні ${BATHS[i].we} грн/год`)));
    document.querySelector('#way .scr').prepend(Object.assign(el('div', 'nj'), {innerHTML: pic('doroha', 'Дорога від метро до лазень').outerHTML}));
    const dv = el('section', 'dvn nj'); L().dv.t.forEach(([h, t], i) => { const f = el('figure'), c = el('figcaption'); c.append(el('h2', '', h), el('p', '', t)); f.append(pic('zhar-' + (i + 1), ''), c); dv.append(f); }); dv.append(el('p', 'sm', L().dv.n)); document.querySelector('.dive').before(dv);
    document.querySelector('.hero').after(el('p', 'njn nj', 'Це спрощений перегляд файлу. 3D, калькулятор і запис запрацюють, якщо відкрити файл у Chrome на комп’ютері чи Android, а на iPhone за адресою готового сайту.'));
    const nv = document.querySelector('.nav'), x = el('a', 'nj', 'Закрити'); x.href = '#top'; nv.append(x);
    // убираем то, что оживёт заново в браузере
    document.querySelectorAll('.cb,.cf,.reel,.th,#way .cv,.dive .cv,#page').forEach(e => e.replaceChildren()); document.querySelectorAll('canvas').forEach(e => { e.removeAttribute('width'); e.removeAttribute('height'); e.classList.remove('live'); }); document.querySelectorAll('.seen,.solid,.over').forEach(e => e.classList.remove('seen', 'solid', 'over')); document.querySelectorAll('.dive,.sh').forEach(e => e.classList.remove('flat', 'on')); document.querySelectorAll('.sh-wait').forEach(e => e.textContent = ''); document.querySelectorAll('.dt,.dn').forEach(e => e.removeAttribute('style'));
    document.querySelector('#main').insertAdjacentHTML('beforebegin', pages.join('\n')); document.querySelectorAll('body>script,#foto').forEach(e => e.remove()); return {html: document.body.innerHTML.trim(), pages: pages.length}; }, S);
  await b.close();
  const i = src.indexOf('<body>') + 6, j = src.indexOf('<script>', i), css = fs.readFileSync(path.join(__dirname, 'src/nojs.css'), 'utf8');
  const h = src.slice(0, i).replace('</style></head>', () => css + "</style><script>document.documentElement.classList.add('js')</script></head>") + '\n' + out.html + '\n' + src.slice(j);
  fs.writeFileSync(F, h); console.log(out.pages, 'страниц без скриптов,', h.length >> 10, 'КБ, ошибок', bad.length, bad.slice(0, 3)); process.exit(bad.length ? 1 : 0);
})();
