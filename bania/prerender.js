// Открывает каждую страницу dist/ в браузере и сохраняет её с готовым текстом
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const D = path.join(__dirname, 'dist'), T = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', webp: 'image/webp', woff2: 'font/woff2', json: 'application/json', svg: 'image/svg+xml', jpg: 'image/jpeg'};
const pages = []; (function walk(d) { for (const f of fs.readdirSync(d, {withFileTypes: true})) { const p = path.join(d, f.name); if (f.isDirectory()) { if (!['assets', 'api', 'img', 'fonts'].includes(f.name)) walk(p); } else if (f.name.endsWith('.html')) pages.push(p); } })(D);
const orig = Object.fromEntries(pages.map(p => [p, fs.readFileSync(p, 'utf8')]));
const srv = http.createServer((q, r) => { let p = path.join(D, decodeURIComponent(q.url.split('?')[0])); if (p.endsWith('/')) p += 'index.html'; const b = orig[p] ?? (fs.existsSync(p) ? fs.readFileSync(p) : null); r.writeHead(b ? 200 : 404, {'Content-Type': T[p.split('.').pop()] || 'text/plain'}); r.end(b || ''); });
srv.listen(0, async () => {
  const base = 'http://127.0.0.1:' + srv.address().port, b = await chromium.launch(), c = await b.newContext({viewport: {width: 1280, height: 800}, reducedMotion: 'reduce'}); let bad = 0, n = 0;
  await c.route(u => !u.href.startsWith(base) || /\/api\/|\.webp|view3d|\/m[0-9a-f]{8}\//.test(u.href), r => r.abort());
  const work = async () => { const g = await c.newPage(); let cur = ''; g.on('pageerror', e => { bad++; console.log('ОШИБКА', cur, e.message); });
    for (let p; p = pages[n++];) { cur = path.relative(D, p); await g.goto(base + '/' + cur.replace(/index\.html$/, ''), {waitUntil: 'load'});
      const x = await g.evaluate(() => { // убираем то, что оживёт заново у гостя
        document.querySelectorAll('.cb,.cf,.reel,.th,#way .cv,.dive .cv,[data-guide]').forEach(e => e.replaceChildren()); document.querySelectorAll('canvas').forEach(e => { e.removeAttribute('width'); e.removeAttribute('height'); e.classList.remove('live'); }); document.querySelectorAll('.seen').forEach(e => e.classList.remove('seen')); document.querySelectorAll('.head').forEach(e => e.classList.remove('over')); document.querySelectorAll('.dive').forEach(e => e.classList.remove('flat', 'on'));
        document.querySelectorAll('.sh.flat').forEach(e => e.classList.remove('flat')); document.querySelectorAll('.sh-wait').forEach(e => e.textContent = '');
        document.querySelectorAll('.dt,.dn').forEach(e => e.removeAttribute('style')); return document.body.innerHTML; });
      const h = orig[p], i = h.indexOf('<body>'); fs.writeFileSync(p, h.slice(0, i) + '<body>' + x.trim() + '</body></html>'); }
    await g.close(); };
  await Promise.all([1, 2, 3, 4].map(work)); await b.close(); srv.close(); console.log(pages.length, 'страниц готово, ошибок', bad); process.exit(bad ? 1 : 0);
});
