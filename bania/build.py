"""Собирает макет главной: index.html (файл самодостаточный)."""
import base64, pathlib, re
R = pathlib.Path(__file__).parent; s = R/'src'
def data(m):
    p = R/m; kind = {'woff2':'font/woff2','webp':'image/webp'}[p.suffix[1:]]
    return f'data:{kind};base64,' + base64.b64encode(p.read_bytes()).decode()
b = (s/'page.html').read_text()
for tag, f in (('<!--HEAD-->','head.html'), ('<!--BAR-->','bar.html'), ('/*TEXT*/','text.js'), ('/*COMMON*/','common.js')): b = b.replace(tag, (s/f).read_text())
h = ('<!DOCTYPE html>\n<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
     '<title>Бані на Дніпрі: лазні на дровах у Києві</title><meta name="description" content="Макет головної сторінки «Бані на Дніпрі»: чотири приватні лазні на дровах на Осокорках у Києві."><meta name="robots" content="noindex"><meta name="theme-color" content="#14110f"><link rel="icon" href="data:,">'
     f'<style>{(s/"common.css").read_text()}</style></head><body>\n{b}</body></html>')
h = re.sub(r'(?:img|fonts)/[\w-]+\.(?:webp|woff2)', lambda m: data(m[0]), h)
(R/'index.html').write_text(h); print(len(h)//1024, 'KB')
