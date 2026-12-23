#!/usr/bin/env node
// Автоматическая проверка сайта для агента site-checker.
// node check.cjs <папка | файл .html | http-адрес> [--out папка] [--pages /,/about.html]
const fs = require('fs');
const path = require('path');
const http = require('http');
const { chromium } = require('playwright');

const SCREENS = [
  { name: 'phone', width: 390, height: 844, mobile: true },
  { name: 'small-phone', width: 320, height: 640, mobile: true },
  { name: 'tablet', width: 820, height: 1180, mobile: true },
  { name: 'desktop', width: 1440, height: 900, mobile: false },
];
const MAX_SHOTS = 10;
const HEAVY_BYTES = 5 * 1024 * 1024;
const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.webm': 'video/webm', '.wasm': 'application/wasm',
  '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json',
};

function parseArgs(argv) {
  const args = { target: null, out: '/tmp/site-check', pages: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--out') args.out = argv[++i];
    else if (argv[i] === '--pages') args.pages = argv[++i].split(',').map((p) => p.trim()).filter(Boolean);
    else args.target = argv[i];
  }
  if (!args.target || !args.out) {
    console.error('Использование: node check.cjs <папка | файл | адрес> [--out папка] [--pages /,/about.html]');
    process.exit(2);
  }
  return args;
}

function serve(root) {
  const server = http.createServer((req, res) => {
    let file;
    try {
      file = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    } catch {
      return res.writeHead(400).end();
    }
    if (file !== root && !file.startsWith(root.endsWith(path.sep) ? root : root + path.sep)) return res.writeHead(403).end();
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    if (!fs.existsSync(file) && fs.existsSync(`${file}.html`)) file += '.html';
    if (!fs.existsSync(file)) return res.writeHead(404).end('not found');
    res.writeHead(200, { 'content-type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

// Выполняется внутри страницы.
function inspect(mobile) {
  const found = [];
  const add = (kind, text) => found.push({ kind, text });
  const label = (el) => {
    const id = el.id ? `#${el.id}` : '';
    const cls = typeof el.className === 'string' && el.className.trim() ? `.${el.className.trim().split(/\s+/)[0]}` : '';
    const text = (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    return `<${el.tagName.toLowerCase()}${id}${cls}>${text ? ` «${text}»` : ''}`;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const list = (items) => items.slice(0, 8).join('; ') + (items.length > 8 ? `; и ещё ${items.length - 8}` : '');
  const all = [...document.body.querySelectorAll('*')].filter(visible);
  const width = document.documentElement.clientWidth;

  const wide = all.filter((el) => el.getBoundingClientRect().right > width + 1);
  if (document.documentElement.scrollWidth > width + 1) {
    const outer = wide.filter((el) => !wide.includes(el.parentElement));
    add('ошибка', `горизонтальная прокрутка: страница ${document.documentElement.scrollWidth}px при экране ${width}px. Выходят за край: ${list(outer.map(label))}`);
  } else {
    const cut = wide.filter((el) => {
      const r = el.getBoundingClientRect();
      return el.children.length === 0 && el.innerText?.trim() && r.left < width;
    });
    if (cut.length) add('внимание', `текст выходит за правый край и может быть обрезан: ${list(cut.map(label))}`);
  }

  const ownText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
  const tiny = all.filter((el) => ownText(el) && parseFloat(getComputedStyle(el).fontSize) < 12);
  if (tiny.length) add('внимание', `текст мельче 12px: ${list(tiny.map(label))}`);

  if (mobile) {
    const small = all.filter((el) => {
      if (!el.matches('a[href], button, input:not([type=hidden]), select, textarea, [role=button]')) return false;
      if (el.matches('a') && getComputedStyle(el).display === 'inline' && el.closest('p, li p')) return false;
      const target = el.matches('input') && el.closest('label') ? el.closest('label') : el;
      const r = target.getBoundingClientRect();
      return r.width < 40 || r.height < 40;
    });
    if (small.length) {
      add('внимание', `мелко для пальца (меньше 40px): ${list(small.map((el) => {
        const r = el.getBoundingClientRect();
        return `${label(el)} ${Math.round(r.width)}×${Math.round(r.height)}`;
      }))}`);
    }
  }

  const images = [...document.images];
  const broken = images.filter((i) => i.complete && i.naturalWidth === 0 && i.getAttribute('src'));
  if (broken.length) add('ошибка', `картинки не показываются: ${list(broken.map((i) => i.getAttribute('src')))}`);
  const noAlt = images.filter((i) => !i.hasAttribute('alt'));
  if (noAlt.length) add('внимание', `картинки без alt: ${list(noAlt.map((i) => i.getAttribute('src') || '?'))}`);

  const named = (el) => (el.innerText || '').trim() || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') ||
    el.title || el.querySelector('img[alt]:not([alt=""]), svg title');
  const unnamed = all.filter((el) => el.matches('a[href], button') && !named(el));
  if (unnamed.length) add('внимание', `кнопки и ссылки без названия: ${list(unnamed.map((el) => el.outerHTML.slice(0, 80)))}`);
  const fields = all.filter((el) => el.matches('input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea') &&
    !el.labels?.length && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby'));
  if (fields.length) add('внимание', `поля без подписи: ${list(fields.map((el) => el.outerHTML.slice(0, 80)))}`);

  if (!document.title.trim()) add('ошибка', 'нет заголовка вкладки <title>');
  if (!document.documentElement.lang) add('внимание', 'у <html> не указан язык lang');
  if (!document.querySelector('meta[name=viewport]')) add('ошибка', 'нет meta viewport: на телефоне сайт будет мелким');
  if (!document.querySelector('meta[name=description]')?.content.trim()) add('внимание', 'нет описания страницы (meta description)');
  if (!document.querySelector('link[rel~=icon]')) add('внимание', 'нет иконки вкладки (favicon)');
  const h1 = document.querySelectorAll('h1').length;
  if (h1 !== 1) add('внимание', `заголовков h1: ${h1}, нужен один`);

  const links = [...document.querySelectorAll('a[href]')];
  const dead = links.filter((a) => {
    const href = a.getAttribute('href').trim();
    if (href === '' || href === '#' || href.startsWith('javascript:')) return true;
    if (!href.startsWith('#') || href === '#top') return false;
    let id = href.slice(1);
    try { id = decodeURIComponent(id); } catch { /* оставляем как есть */ }
    return !document.getElementById(id) && !document.getElementsByName(id).length;
  });
  if (dead.length) add('ошибка', `ссылки никуда не ведут: ${list(dead.map((a) => `${label(a)} → "${a.getAttribute('href')}"`))}`);

  const text = document.body.innerText;
  const stub = text.match(/lorem ipsum|\bTODO\b|\bundefined\b|\bNaN\b|\[object Object\]|example\.com|\{\{.*?\}\}|текст здесь|ваш текст/gi);
  if (stub) add('ошибка', `заглушки в тексте: ${[...new Set(stub)].join(', ')}`);

  return { found, text, title: document.title, hrefs: links.map((a) => a.href) };
}

async function checkScreen(browser, url, screen, out, pageId) {
  const context = await browser.newContext({
    viewport: { width: screen.width, height: screen.height },
    isMobile: screen.mobile,
    hasTouch: screen.mobile,
  });
  const page = await context.newPage();
  const found = [];
  const add = (kind, text) => found.push({ kind, text });
  let bytes = 0;
  const sizes = [];

  page.on('pageerror', (e) => add('ошибка', `ошибка JavaScript: ${e.message.split('\n')[0]}`));
  page.on('console', (m) => {
    // Незагруженные файлы уже ловит обработчик ответов, там есть адрес.
    if (m.type() === 'error' && !m.text().startsWith('Failed to load resource')) add('ошибка', `консоль: ${m.text().slice(0, 300)}`);
  });
  page.on('requestfailed', (r) => {
    if (r.failure()?.errorText !== 'net::ERR_ABORTED') add('ошибка', `не загрузилось: ${r.url()} (${r.failure()?.errorText})`);
  });
  page.on('response', (r) => {
    if (r.status() >= 400 && !r.url().endsWith('/favicon.ico')) add('ошибка', `ответ ${r.status()}: ${r.url()}`);
  });
  page.on('requestfinished', async (r) => {
    const size = await r.sizes().then((s) => s.responseBodySize).catch(() => 0);
    bytes += size;
    sizes.push({ url: r.url(), size });
  });
  page.on('dialog', (d) => d.dismiss().catch(() => {}));

  let result = { found: [], text: '', title: '', hrefs: [] };
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(2500);

    // Снимаем по экранам с прокруткой: так срабатывают анимации появления.
    let shots = 0;
    let bottom = false;
    for (let y = 0; shots < MAX_SHOTS && !bottom; y += Math.round(screen.height * 0.9)) {
      await page.evaluate((top) => window.scrollTo({ top, behavior: 'instant' }), y);
      await page.waitForTimeout(900);
      const file = path.join(out, `${pageId}-${screen.name}-${String(++shots).padStart(2, '0')}.jpg`);
      await page.screenshot({ path: file, type: 'jpeg', quality: 75, timeout: 60000 });
      bottom = await page.evaluate(() => window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2);
    }
    if (!bottom) add('внимание', `страница длинная, снято только ${MAX_SHOTS} экранов`);

    result = await page.evaluate(inspect, screen.mobile);
  } catch (e) {
    add('ошибка', `проверка прервана: ${e.message.split('\n')[0]}`);
  }
  if (bytes > HEAVY_BYTES) {
    const top = sizes.sort((a, b) => b.size - a.size).slice(0, 3).map((s) => `${s.url} ${(s.size / 1048576).toFixed(1)} МБ`);
    add('внимание', `страница весит ${(bytes / 1048576).toFixed(1)} МБ, самое тяжёлое: ${top.join('; ')}`);
  }
  await context.close();
  return { ...result, found: [...found, ...result.found], bytes };
}

// Те же страницы без WebGL и с отключёнными анимациями: контент должен остаться.
async function checkFallback(url, normalText) {
  const browser = await chromium.launch({ args: ['--disable-gpu', '--disable-3d-apis'] });
  const found = [];
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
    page.on('pageerror', (e) => found.push({ kind: 'внимание', text: `ошибка без WebGL: ${e.message.split('\n')[0]}` }));
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(2000);
    const length = await page.evaluate(() => document.body.innerText.trim().length);
    if (length < normalText.trim().length * 0.7) {
      found.push({ kind: 'внимание', text: `без WebGL и анимаций видно меньше текста: ${length} знаков вместо ${normalText.trim().length}` });
    }
  } catch (e) {
    found.push({ kind: 'внимание', text: `проверка без WebGL прервана: ${e.message.split('\n')[0]}` });
  }
  await browser.close();
  return found;
}

async function checkLinks(browser, pageUrl, hrefs) {
  const own = [...new Set(hrefs.map((h) => h.split('#')[0]))]
    .filter((h) => h.startsWith('http') && new URL(h).origin === new URL(pageUrl).origin && h !== pageUrl);
  const context = await browser.newContext();
  const found = [];
  for (const href of own.slice(0, 50)) {
    const status = await context.request.get(href, { timeout: 15000 }).then((r) => r.status()).catch(() => 0);
    if (status === 0 || status >= 400) found.push({ kind: 'ошибка', text: `битая ссылка: ${href} (${status || 'нет ответа'})` });
  }
  await context.close();
  return found;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const out = path.resolve(args.out);
  fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(out)) if (/^page\d+-.*\.(jpg|txt)$/.test(f) || f === 'report.json') fs.unlinkSync(path.join(out, f));

  let server;
  let base = args.target;
  let pages = args.pages || [''];
  if (!/^https?:\/\//.test(base)) {
    const target = path.resolve(base);
    if (!fs.existsSync(target)) throw new Error(`нет такой папки или файла: ${target}`);
    const isFile = fs.statSync(target).isFile();
    if (isFile && !args.pages) pages = [`/${encodeURIComponent(path.basename(target))}`];
    server = await serve(isFile ? path.dirname(target) : target);
    base = `http://127.0.0.1:${server.address().port}/`;
  }

  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const report = [];
  for (const [i, p] of pages.entries()) {
    const url = new URL(p, base).href;
    const pageId = `page${i + 1}`;
    const merged = new Map();
    const collect = (where, found) => {
      for (const f of found) {
        const key = `${f.kind}|${f.text}`;
        if (!merged.has(key)) merged.set(key, { ...f, where: new Set() });
        merged.get(key).where.add(where);
      }
    };
    // По два экрана сразу: 3D без видеокарты считает процессор, больше он не потянет.
    const results = [];
    for (let s = 0; s < SCREENS.length; s += 2) {
      results.push(...await Promise.all(SCREENS.slice(s, s + 2).map((screen) => checkScreen(browser, url, screen, out, pageId))));
    }
    results.forEach((r, s) => collect(SCREENS[s].name, r.found));
    const last = results.at(-1);
    const [links, fallback] = await Promise.all([checkLinks(browser, url, last.hrefs), checkFallback(url, last.text)]);
    collect('ссылки', links);
    collect('без 3D', fallback);
    fs.writeFileSync(path.join(out, `${pageId}-text.txt`), last.text);
    const findings = [...merged.values()]
      .map((f) => ({ ...f, where: [...f.where] }))
      .sort((a, b) => (a.kind === b.kind ? 0 : a.kind === 'ошибка' ? -1 : 1));
    report.push({ page: pageId, url, title: last.title, megabytes: +(last.bytes / 1048576).toFixed(2), findings });
  }
  await browser.close();
  server?.close();

  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 2));
  for (const r of report) {
    console.log(`\n${r.page}: ${r.url}\n«${r.title}», ${r.megabytes} МБ`);
    if (!r.findings.length) console.log('  автоматических находок нет');
    for (const f of r.findings) console.log(`  [${f.kind}] (${f.where.length === SCREENS.length ? 'все экраны' : f.where.join(', ')}) ${f.text}`);
  }
  console.log(`\nСнимки, тексты и report.json: ${out}`);
}

main().catch((e) => {
  console.error(`Проверка не выполнена: ${e.message}`);
  process.exit(2);
});
