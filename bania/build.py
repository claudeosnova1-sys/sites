"""Собирает макет главной: index.html (файл самодостаточный).
lib/view3d.min.js собирается из src/entry3d.js: esbuild --bundle --minify --format=iife --global-name=Bania3D (нужен пакет three)."""
import sitepages
import base64, json, pathlib, re, shutil, sys
import packs as p3
R = pathlib.Path(__file__).parent; s = R/'src'
def data(m):
    p = R/m; kind = {'woff2':'font/woff2','webp':'image/webp'}[p.suffix[1:]]
    return f'data:{kind};base64,' + base64.b64encode(p.read_bytes()).decode()
b = (s/'page.html').read_text()
for tag, f in (('<!--HEAD-->','head.html'), ('<!--BAR-->','bar.html'), ('/*TEXT*/','text.js'), ('/*SV*/','services.js'), ('/*COMMON*/','common.js'), ('/*SHOP*/','shop.js'), ('/*SERV*/','serv.js'), ('/*GUIDE*/','guide.js'), ('/*ROUTER*/','router.js'), ('/*BOOK*/','book.js')): b = b.replace(tag, (s/f).read_text())
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
def packs():
    o = p3.models()
    foto = ''.join(f'img[data-p="{p.stem}"]{{content:url(data:image/webp;base64,{b64(p)})}}' for p in sorted((R/'img/foto').glob('*.webp')))
    o['pages'] = sitepages.render()
    lib = (R/'lib/view3d.min.js').read_text().replace('</script', '<\\/script')
    return f'<style id="foto">{foto}</style>\n<script type="text/plain" id="lib3d">{lib}</script>\n' + '\n'.join(f'<script type="application/json" id="p-{n}">{json.dumps(v, separators=(",", ":"))}</script>' for n, v in o.items())
h = ('<!DOCTYPE html>\n<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
     '<title>Бані на Дніпрі: лазні на дровах у Києві</title><meta name="description" content="Макет головної сторінки «Бані на Дніпрі»: чотири приватні лазні на дровах на Осокорках у Києві."><meta name="robots" content="noindex"><meta name="theme-color" content="#14110f"><link rel="icon" href="data:,">'
     f'<style>{(s/"common.css").read_text()}</style></head><body>\n{b}</body></html>')
# макет для ссылки: python3 build.py папка. Фото и 3D лежат рядом и грузятся, когда до них дошли
if len(sys.argv) > 1:
    O = pathlib.Path(sys.argv[1]); (O/'3d').mkdir(parents=True)
    for d in ('img', 'fonts'): shutil.copytree(R/d, O/d, ignore=shutil.ignore_patterns('still*'))
    shutil.copy(R/'lib/view3d.min.js', O/'3d/view3d.js')
    for n, v in {**p3.models(), **{f'pages-{l}': x for l, x in sitepages.render().items()}}.items(): (O/f'3d/{n}.json').write_text(json.dumps(v, separators=(',', ':'), ensure_ascii=False))
    w = h.replace('<!--PACKS-->', '').replace('</head>', "<script>window.MAKET='3d/'</script></head>", 1).replace(',viewport-fit=cover', '').replace('</title>', '</title><meta name="claude:search" content="Макет сайта приватных лазней на дровах в Киеве: главная, страницы лазней, цены, 3D-просмотр, полка с услугами и учебная запись. Тёмный фон, дерево и огонь.">', 1)
    (O/'index.html').write_text(w); print(len(w)//1024, 'KB'); sys.exit()
h = re.sub(r'(?:img|fonts)/(?:foto/)?[\w-]+\.(?:webp|woff2)', lambda m: data(m[0]), h)
h = h.replace('<!--PACKS-->', packs())
(R/'index.html').write_text(h); print(len(h)//1024, 'KB')
