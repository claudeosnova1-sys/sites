// Снимает кадры 3D с макета в img/still/: их видно там, где скрипты не работают (просмотр файла в Telegram, «Файлы» на iPhone).
// Запускать после изменений в 3D: node stills.js, потом build.py и static.js
const {chromium} = require('playwright'), {execFileSync} = require('child_process'), fs = require('fs'), path = require('path');
const O = path.join(__dirname, 'img/still'), T = fs.mkdtempSync(require('os').tmpdir() + '/still-'); fs.mkdirSync(O, {recursive: true});
const BATHS = ['prytulok', 'silver', 'mayachok', 'bilyi'], ROOMS = ['outside', 'steam', 'lounge'], CLEAN = '.js *{outline:0!important}.bar,.head,.toast,.sh-tip,.sh-wait,.dts,.dn,.way .go,.way .cap{display:none!important}', STOPS = [.1, .36, .53, .76, 1];
(async () => {
  const b = await chromium.launch({args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader']});
  const open = async (w, h) => { const c = await b.newContext({viewport: {width: w, height: h}, deviceScaleFactor: 1.5, reducedMotion: 'reduce'}), p = await c.newPage(); await p.goto('file://' + path.join(__dirname, 'index.html')); await p.waitForSelector('.bath'); return p; };
  const save = async (p, sel, name) => { const f = `${T}/${name}.png`; await p.locator(sel).screenshot({path: f, animations: 'disabled'}); execFileSync('python3', ['-c', 'import sys;from PIL import Image;m=Image.open(sys.argv[1]).convert("RGB");m.crop((6,6,m.width-6,m.height-6)).save(sys.argv[2],quality=72,method=6)', f, `${O}/${name}.webp`]); };
  const only = process.argv.slice(2), jobs = {
    shelf: (async () => { const p = await open(480, 760); await p.addStyleTag({content: CLEAN});
      await p.evaluate(() => document.querySelector('.sh-s').scrollIntoView()); await p.waitForSelector('.sh-cv canvas'); await p.waitForTimeout(2500); await save(p, '.sh-s', 'polytsia'); }),
    dive: (async () => { const p = await open(480, 760); await p.addStyleTag({content: CLEAN});
      await p.evaluate(async () => { document.querySelector('#way').closest('details').open = true; document.querySelector('#way .scr').scrollIntoView(); await way(); W3.pause(); W3._set(.45); }); await save(p, '#way .scr', 'doroha');
      for (const [i, k] of STOPS.entries()) { await p.evaluate(k => { const d = document.querySelector('.dive'), r = d.getBoundingClientRect(); scrollTo({top: scrollY + r.top + (r.height - innerHeight) * k, behavior: 'instant'}); }, k); await p.waitForSelector('.dive.on'); await p.waitForTimeout(i ? 1800 : 3000); await save(p, '.dive .ds', 'zhar-' + (i + 1)); } }),
    baths: (async () => { const p = await open(720, 540); await p.addStyleTag({content: '*{outline:0!important}.view3>:not(.cv){display:none!important}.view3{width:720px!important;height:540px!important;max-width:none!important;max-height:none!important;inset:0!important;margin:0!important;padding:0!important}.view3 .cv{position:absolute!important;inset:0!important;height:540px!important}.bar,.head{display:none!important}'});
      for (const [i, n] of BATHS.entries()) for (const r of ROOMS) { await p.evaluate(async ([i, r]) => { const d = document.querySelector('.view3'); if (!d.open || vi !== i) { d.close(); guests = [6, 4, 3, 2][i]; see(i); } document.querySelector(`[name=room][value=${r}]`).click(); }, [i, r]); await p.waitForFunction(() => !document.querySelector('.view3').classList.contains('wait') && !document.querySelector('.vl').textContent, null, {timeout: 60000}); await p.waitForTimeout(1500); await save(p, '.view3 .cv', `${n}-${r}`); } }),
  };
  for (const [k, f] of Object.entries(jobs)) if (!only.length || only.includes(k)) await f(); // по очереди: видеокарты нет, вместе они ждут друг друга
  await b.close(); console.log(fs.readdirSync(O).map(f => f + ' ' + (fs.statSync(O + '/' + f).size >> 10) + ' КБ').join('\n'));
})();
