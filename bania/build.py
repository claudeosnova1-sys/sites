"""Собирает макет главной: index.html (файл самодостаточный).
lib/view3d.min.js собирается из src/entry3d.js: esbuild --bundle --minify --format=iife --global-name=Bania3D (нужен пакет three)."""
import sitepages
import base64, gzip, json, pathlib, re
R = pathlib.Path(__file__).parent; s = R/'src'
def data(m):
    p = R/m; kind = {'woff2':'font/woff2','webp':'image/webp'}[p.suffix[1:]]
    return f'data:{kind};base64,' + base64.b64encode(p.read_bytes()).decode()
b = (s/'page.html').read_text()
for tag, f in (('<!--HEAD-->','head.html'), ('<!--BAR-->','bar.html'), ('/*TEXT*/','text.js'), ('/*SV*/','services.js'), ('/*COMMON*/','common.js'), ('/*SHOP*/','shop.js'), ('/*SERV*/','serv.js'), ('/*GUIDE*/','guide.js'), ('/*ROUTER*/','router.js'), ('/*BOOK*/','book.js')): b = b.replace(tag, (s/f).read_text())
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
gz = lambda x: base64.b64encode(gzip.compress(x, 9, mtime=0)).decode()
def packs():
    d = R/'3d'; o = {'tex': {p.stem: b64(p) for p in sorted((d/'t').glob('*.webp'))}}
    q = json.loads((d/'people.json').read_text()); o['people'] = {'list': [{'j': i['j'], 'bin': gz(base64.b64decode(i['bin']))} for i in q['list']]}
    for p in sorted(d.glob('*_*.bin')):
        n = p.stem; o[n] = {'j': json.loads((d/f'{n}.json').read_text()), 'bin': gz(p.read_bytes()), 'lm': b64(d/f'{n}_lm.webp'), 'env': b64(d/f'{n}_env.webp')}
    o['foto'] = {b: [b64(p) for p in sorted((R/'img/foto').glob(b+'-*.webp'))] for b in ('prytulok','silver','mayachok','bilyi')}
    o['pages'] = sitepages.render()
    lib = (R/'lib/view3d.min.js').read_text().replace('</script', '<\\/script')
    return f'<script type="text/plain" id="lib3d">{lib}</script>\n' + '\n'.join(f'<script type="application/json" id="p-{n}">{json.dumps(v, separators=(",", ":"))}</script>' for n, v in o.items())
h = ('<!DOCTYPE html>\n<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
     '<title>Бані на Дніпрі: лазні на дровах у Києві</title><meta name="description" content="Макет головної сторінки «Бані на Дніпрі»: чотири приватні лазні на дровах на Осокорках у Києві."><meta name="robots" content="noindex"><meta name="theme-color" content="#14110f"><link rel="icon" href="data:,">'
     f'<style>{(s/"common.css").read_text()}</style></head><body>\n{b}</body></html>')
h = re.sub(r'(?:img|fonts)/(?:foto/)?[\w-]+\.(?:webp|woff2)', lambda m: data(m[0]), h)
h = h.replace('<!--PACKS-->', packs())
(R/'index.html').write_text(h); print(len(h)//1024, 'KB')
