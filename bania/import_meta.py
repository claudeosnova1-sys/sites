"""Забирает с нынешнего сайта клиента заголовки, описания и разметку для Google в src/meta.json:
python -I import_meta.py <папка с html>. Запускается один раз, дальше правится src/meta.json."""
import html, json, pathlib, re, sys
D = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parent
P = json.loads((R / 'src/pages.json').read_text()); o = {}
for lang in ('uk', 'ru', 'en'):
    o[lang] = {}
    for slug in ['', *P[lang]]:
        pre = '' if lang == 'uk' else lang + '_'
        f = D / ('x' + pre + slug.replace('/', '_') + ('_' if slug else '') + '.html')
        if not f.exists(): print('нет', f.name); continue
        s = f.read_text(errors='replace')
        d = re.search(r'<meta name="?description"? content=(?:"([^"]*)"|([^ >]+))', s)
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)]
        o[lang][slug] = {'t': html.unescape(re.search(r'<title>(.*?)</title>', s, re.S)[1]), 'd': html.unescape(d[1] or d[2]), 'ld': ld}
(R / 'src/meta.json').write_text(json.dumps(o, ensure_ascii=False, indent=0))
print({l: len(v) for l, v in o.items()}, {json.dumps(x.get('@type')) for v in o.values() for m in v.values() for x in m['ld']})
