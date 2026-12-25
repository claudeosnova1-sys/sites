"""Собирает папку dist/ для хостинга: у каждой страницы свой адрес, как на нынешнем сайте.
Запуск: python3 build.py && python3 site.py && node prerender.js
prerender.js открывает каждую страницу в браузере и сохраняет готовый текст, чтобы его видели Google и гости без JavaScript."""
import base64, gzip, hashlib, html, json, pathlib, re, shutil, subprocess
from datetime import date
from PIL import Image
import sitepages
R = pathlib.Path(__file__).resolve().parent; S = R / 'src'; O = R / 'dist'; HOST = 'https://www.baninadnipri.kiev.ua'; LANGS = ('uk', 'ru', 'en')
ESB = next((p for p in (R / 'node_modules/.bin/esbuild', pathlib.Path('/tmp/three/node_modules/.bin/esbuild')) if p.exists()), 'esbuild')
if O.exists(): shutil.rmtree(O)
(O / 'assets').mkdir(parents=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
url = lambda l, s='': ('/' if l == 'uk' else f'/{l}/') + (s + '/' if s else '')
def mini(code, kind):
    return subprocess.run([str(ESB), '--minify', f'--loader={kind}', '--target=es2022,safari15,chrome100', '--charset=utf8'], input=code.encode(), capture_output=True, check=True).stdout
def asset(name, data):
    a, e = name.rsplit('.', 1); n = f'{a}.{hashlib.sha256(data).hexdigest()[:8]}.{e}'; (O / 'assets' / n).write_bytes(data); return '/assets/' + n

# общие файлы
page = (S / 'page.html').read_text(); hero = re.search(r'<style>(.*?)</style>', page, re.S)[1]; js = re.search(r'<script>(.*?)</script>', page, re.S)[1]
for tag, f in (('/*TEXT*/', 'text.js'), ('/*SV*/', 'services.js'), ('/*COMMON*/', 'common.js'), ('/*SHOP*/', 'shop.js'), ('/*SERV*/', 'serv.js'), ('/*GUIDE*/', 'guide.js'), ('/*ROUTER*/', 'router.js'), ('/*BOOK*/', 'book.js')): js = js.replace(tag, (S / f).read_text())
css = re.sub(r'url\((fonts|img)/', r'url(/\1/', (S / 'common.css').read_text() + hero)
JS = asset('site.js', mini(js, 'js')); CSS = asset('site.css', mini(css, 'css')); LIB = asset('view3d.js', (R / 'lib/view3d.min.js').read_bytes())
shutil.copytree(R / 'fonts', O / 'fonts'); shutil.copytree(R / 'img', O / 'img', ignore=shutil.ignore_patterns('still.webp'))
d3 = R / '3d'; packs = {'tex': {p.stem: b64(p) for p in sorted((d3 / 't').glob('*.webp'))}, 'people': None}; gz = lambda x: base64.b64encode(gzip.compress(x, 9, mtime=0)).decode()
q = json.loads((d3 / 'people.json').read_text()); packs['people'] = {'list': [{'j': i['j'], 'bin': gz(base64.b64decode(i['bin']))} for i in q['list']]}
for p in sorted(d3.glob('*_*.bin')): packs[p.stem] = {'j': json.loads((d3 / f'{p.stem}.json').read_text()), 'bin': gz(p.read_bytes()), 'lm': b64(d3 / f'{p.stem}_lm.webp'), 'env': b64(d3 / f'{p.stem}_env.webp')}
raw = {n: json.dumps(v, separators=(',', ':')).encode() for n, v in packs.items()}; PK = 'm' + hashlib.sha256(b''.join(raw.values())).hexdigest()[:8]; (O / 'assets' / PK).mkdir()
for n, v in raw.items(): (O / 'assets' / PK / f'{n}.json').write_bytes(v)

# картинки для ссылок в мессенджерах
def og(src, name):
    m = Image.open(src).convert('RGB'); w, h = m.size; k = min(w / 1200, h / 630); a, b = 1200 * k, 630 * k; m.crop((int((w - a) / 2), int((h - b) / 2), int((w + a) / 2), int((h + b) / 2))).resize((1200, 630), Image.LANCZOS).save(O / 'img' / name, quality=84)
og(R / 'img/hot-wide.webp', 'og.jpg')
OG = {}
for s, (i, *_) in sitepages.BATH.items(): og(R / f'img/foto/{i}-01.webp', f'og-{i}.jpg'); OG['lazni/' + s] = f'og-{i}.jpg'

meta = json.loads((S / 'meta.json').read_text()); inner = sitepages.render(); src = json.loads((S / 'pages.json').read_text())
body = re.sub(r'<style>.*?</style>\s*', '', page, flags=re.S); body = re.sub(r'<script>.*?</script>\s*', '', body, flags=re.S).replace('<!--PACKS-->', ''); body = re.sub(r'<i id="i-[^\n]*</i>\n', '', body)
body = body.replace('<!--HEAD-->', (S / 'head.html').read_text()).replace('<!--BAR-->', (S / 'bar.html').read_text()).replace('data-t="mock"', 'data-t="c.a"').replace(' data-soon ', ' data-soon hidden ')
body = re.sub(r'(src|srcset)="img/', r'\1="/img/', body)
a, z = body.index('<main id="main">'), body.index('<main id="page"'); HOMEB = body[:a] + body[a:z] + body[body.index('</main>', z) + 7:]; INNER = (body[:a], body[body.index('</main>', z) + 7:])
LOC = {'uk': 'uk_UA', 'ru': 'ru_UA', 'en': 'en_GB'}; NAME = {'uk': 'Бані на Дніпрі', 'ru': 'Бани на Днепре', 'en': 'Bani na Dnipri'}; NAMES = {'uk': 'Українська', 'ru': 'Русский', 'en': 'English'}
GA = """(()=>{const id='G-9TW6JMKCW2',ads='AW-16962924582',lead='togZCIrMqLEaEKbgxpg_';window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date);gtag('config',id);gtag('config',ads);
const l=m=>{gtag('event','generate_lead',{method:m});gtag('event','conversion',{send_to:ads+'/'+lead})};window.trackLead=l;
addEventListener('load',()=>setTimeout(()=>{const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.append(s)},3000));
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href^="tel:"],a[href^="viber:"]');if(!a)return;const t=a.href.startsWith('tel:');gtag('event',t?'click_phone':'click_messenger',{link_url:a.href});l(t?'phone':'viber')})})()"""
def ld(l, slug):
    o = json.loads(json.dumps(meta[l].get(slug, {}).get('ld', [])))
    for x in o:
        for h in x.get('openingHoursSpecification', []): h['opens'], h['closes'] = '00:00', '23:59'
        if 'image' in x: x['image'] = f'{HOST}/img/' + OG.get(slug, 'og.jpg')
        if x.get('@type') == 'FAQPage': # ответы берём с новой страницы, иначе разметка разойдётся с текстом
            b = src[l]['faq']['b']; x['mainEntity'] = [{'@type': 'Question', 'name': q[1], 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', b[i + 1][1])}} for i, q in enumerate(b) if q[0] == 'summary']
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in o)
def head(l, slug, t, d, robots=''):
    go = "try{const l=localStorage.getItem('bania-lang');if((l==='ru'||l==='en')&&!document.referrer.startsWith(location.origin)&&!location.search)location.replace('/'+l+'/'+location.hash)}catch{}" if l == 'uk' and not slug and not robots else ''
    e = html.escape; u = HOST + url(l, slug); im = f'{HOST}/img/' + OG.get(slug, 'og.jpg')
    alt = ''.join(f'<link rel="alternate" hreflang="{k}" href="{HOST}{url(k, slug)}">' for k in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{HOST}{url("uk", slug)}">' if not robots else ''
    pre = '' if slug or robots else '<link rel="preload" as="image" href="/img/hot-wide.webp" media="(min-width:761px) and (orientation:landscape),(min-width:1101px)"><link rel="preload" as="image" href="/img/hot-tall.webp" media="(max-width:760px),(orientation:portrait) and (max-width:1100px)">'
    cfg = json.dumps({'api': '/api/', 'slug': slug, 'lib': LIB, 'packs': f'/assets/{PK}/'})
    return (f'<!DOCTYPE html>\n<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(t)}</title><meta name="description" content="{e(d)}">{robots}'
        f'<link rel="canonical" href="{u}">{alt}<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME[l]}"><meta property="og:locale" content="{LOC[l]}"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{im}"><meta name="twitter:card" content="summary_large_image">'
        f'<meta name="theme-color" content="#14110f"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/fonts/zrub.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/onest-{"latin" if l == "en" else "cyrillic"}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>{pre}'
        f'<link rel="stylesheet" href="{CSS}">{ld(l, slug)}<script>{go}window.BANIA={cfg};{GA}</script><script src="{JS}" defer></script></head>\n')
def finish(x, l, home):
    x = re.sub(r'href="#/([\w/-]+)"', lambda m: f'href="{url(l, m[1])}"', x)
    if not home: x = re.sub(r'href="#(top|lazni|posluhy|kontakty|vidguky)"', lambda m: f'href="{url(l)}' + ('' if m[1] == 'top' else '#' + m[1]) + '"', x).replace('href="#main"', 'href="#page"')
    return x
SIZE = {}
def pics(x):
    def f(m):
        n = m[1]
        if n not in SIZE: SIZE[n] = Image.open(R / f'img/foto/{n}.webp').size
        return f'src="/img/foto/{n}.webp" width="{SIZE[n][0]}" height="{SIZE[n][1]}"'
    return re.sub(r'data-p="([\w-]+)"', f, x)
def langs(x, l, slug):
    li = ''.join(f'<li><a href="{url(k, slug)}" hreflang="{k}" lang="{k}"{" aria-current=true" if k == l else ""}>{NAMES[k]}</a></li>' for k in LANGS)
    return x.replace('<ul hidden></ul>', f'<ul hidden>{li}</ul>', 1)
def write(l, slug, h): p = O / url(l, slug).strip('/') / 'index.html'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(h)
for l in LANGS:
    m = meta[l]['']; write(l, '', head(l, '', m['t'], m['d']) + '<body>' + finish(langs(HOMEB, l, ''), l, True) + '</body></html>')
    for slug, p in inner[l].items():
        x = INNER[0] + '<main id="page" tabindex="-1">' + pics(p['h']) + '</main>' + INNER[1]; x = x.replace('loading="lazy"', 'fetchpriority="high"', 1) if 'pp3' in p['h'] else x
        write(l, slug, head(l, slug, p['t'], p['d']) + '<body>' + finish(langs(x, l, slug), l, False) + '</body></html>')
nf = '<div class="ptop nf"><div><h1>Сюди пара не дійшла</h1><p class="lead">Такої сторінки немає. Можливо, її перенесли.</p><p lang="ru">Такой страницы нет. <a href="/ru/">На главную</a></p><p lang="en">This page does not exist. <a href="/en/">Go to the home page</a></p><div class="acts"><a class="btn hot" href="/">На головну</a><a class="btn ghost" href="/lazni/">Усі лазні</a></div></div></div>'
(O / '404.html').write_text(head('uk', '404', 'Сторінку не знайдено | Бані на Дніпрі', 'Сторінку не знайдено.', '<meta name="robots" content="noindex">') + '<body>' + finish(langs(INNER[0] + f'<main id="page" tabindex="-1">{nf}</main>' + INNER[1], 'uk', ''), 'uk', False) + '</body></html>')

today = date.today().isoformat(); it = ''
for slug in ['', *inner['uk']]:
    al = ''.join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{HOST}{url(k, slug)}"/>' for k in LANGS); it += ''.join(f'<url><loc>{HOST}{url(l, slug)}</loc><lastmod>{today}</lastmod>{al}</url>' for l in LANGS)
(O / 'sitemap-0.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{it}</urlset>')
(O / 'sitemap-index.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>{HOST}/sitemap-0.xml</loc><lastmod>{today}</lastmod></sitemap></sitemapindex>')
(O / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {HOST}/sitemap-index.xml\n')
shutil.copy(S / 'favicon.svg', O / 'favicon.svg'); shutil.copy(S / 'htaccess', O / '.htaccess'); (O / 'assets/.htaccess').write_text('<IfModule mod_headers.c>\nHeader set Cache-Control "public, max-age=31536000, immutable"\n</IfModule>\n'); shutil.copytree(R / 'server/api', O / 'api')
print(len(list(O.rglob('index.html'))), 'страниц;', {p.name: f'{p.stat().st_size // 1024} КБ' for p in (O / 'assets').glob('*.*')}, sum(p.stat().st_size for p in O.rglob('*') if p.is_file()) // 1048576, 'МБ')
