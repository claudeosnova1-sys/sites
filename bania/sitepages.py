"""Внутренние страницы: тексты из src/pages.json, вёрстка здесь. render() отдаёт {язык: {адрес: {t, d, h}}}."""
import json, pathlib, re, html
R = pathlib.Path(__file__).parent
BATH = {'prytulok-kontrabandysta': ('prytulok', 0, 12, 1600, 1750, 10), 'silver': ('silver', 1, 8, 1300, 1450, 12), 'mayachok': ('mayachok', 2, 6, 1200, 1350, 8), 'bilyi-budynok': ('bilyi', 3, 4, 1100, 1250, 8)}
MOSAIC = {'prytulok': (4, 3, 6), 'silver': (2, 7, 12), 'mayachok': (4, 6, 8), 'bilyi': (4, 6, 8)}
PIC = {'podii/den-narodzhennya': 'prytulok-04', 'podii/dlya-dvokh': 'bilyi-06', 'podii/parubochyi': 'silver-02', 'podii/korporatyv': 'prytulok-03', 'podii/vodokhreshche': 'prytulok-02',
  'blog/shcho-take-laznia': 'mayachok-06', 'blog/banya-z-opolonkoyu-kyiv': 'silver-12', 'blog/yak-pravylno-parytysya': 'prytulok-05', 'blog/shcho-vzyaty-v-laznyu': 'silver-05', 'blog/laznia-chy-sauna': 'silver-08', 'blog/yak-zaparyty-vinyk': 'bilyi-06', 'blog/laznia-vzymku-opolonka': 'silver-01', 'blog/koryst-lazni': 'mayachok-08', 'blog/den-narodzhennya-v-lazni': 'silver-03'}
U = {'uk': dict(home='Головна', map='Показати карту', wd='Будні', we='Вихідні', hr='грн/год', upto='до {} гостей', take='Обрати цю лазню', foto='Фото', see='Прогулянка в 3D', ph='Усі фото, {}', other='Інші лазні', more='Читати', free='Перевірити час і замовити', book='Кошик і бронювання', call='Подзвонити', viber='Написати в чат', gm='Відкрити в Google Maps', bh='Коли вас чекати?', bp='Оберіть лазню, додайте послуги і одразу побачите суму на кожного.', serv='Додаткові послуги', sp='Банщик, віники, мангал і рушники', go='Прокласти маршрут', night='Ніч і доба за домовленістю', phw='фото'),
 'ru': dict(home='Главная', map='Показать карту', wd='Будни', we='Выходные', hr='грн/час', upto='до {} гостей', take='Выбрать эту баню', foto='Фото', see='Прогулка в 3D', ph='Все фото, {}', other='Другие бани', more='Читать', free='', book='Корзина и бронирование', call='Позвонить', viber='Написать в чат', gm='Открыть в Google Maps', bh='Когда вас ждать?', bp='Выберите баню, добавьте услуги и сразу увидите сумму на каждого.', serv='Дополнительные услуги', sp='Банщик, веники, мангал и полотенца', go='Проложить маршрут', night='Ночь и сутки по договорённости', phw='фото'),
 'en': dict(home='Home', map='Show the map', wd='Weekdays', we='Weekend', hr='UAH/hour', upto='up to {} guests', take='Choose this banya', foto='Photos', see='3D walk', ph='All photos, {}', other='Other banyas', more='Read', free='', book='Basket and booking', call='Call', viber='Send us a message', gm='Open in Google Maps', bh='When should we expect you?', bp='Choose a banya, add services and see the amount per person right away.', serv='Extra services', sp='Banya master, veniks, grill and towels', go='Get directions', night='Night and full day by arrangement', phw='photo')}
CAM = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M3.500 7.500h4L9 5h6l1.500 2.500h4v11.500h-17z"/><circle cx="12" cy="13" r="3.600"/></svg>'
def looks(u, n, nm): return f'<button type="button" class="btn ghost" data-foto="{n}" aria-label="{u["foto"]}: {nm}">{CAM}{u["foto"]}</button><button type="button" class="btn ghost" data-see="{n}" aria-label="{u["see"]}: {nm}">{CUBE}{u["see"]}</button>'
CUBE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.800 20 7.300v9.400l-8 4.500-8-4.500V7.300zM4 7.300l8 4.600 8-4.600M12 11.900v9.300"/></svg>'
MSGS = '''<div class="msgs" role="group"><span>%s</span><a class="btn ghost" data-m="viber" href="viber://chat?number=%2B380972327080"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M12 3c5.200 0 8.500 2.600 8.500 7.700 0 5-3.300 7.600-8.500 7.600-.6 0-1.200 0-1.700-.1L7 21.200v-3.700c-2.300-1.200-3.500-3.500-3.500-6.800C3.500 5.600 6.800 3 12 3Z"/><path d="M8.700 7.600c.5-.5 1.100-.4 1.500.2l.7 1.200c.3.6-.6 1-.5 1.600.3 1.200 1.400 2.300 2.600 2.700.6.1 1-.8 1.600-.5l1.200.8c.6.4.6 1 .1 1.500-2.500 2.200-9.300-4.400-7.200-7.500Z"/><path d="M12.800 6.700c2 .2 3.300 1.500 3.500 3.500"/></svg>Viber</a><a class="btn ghost" data-m="telegram" href="https://t.me/+380972327080" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M21 4 2.800 11.200l5.700 2L19 6.500l-8.200 8.400 6.400 4.900L21 4ZM8.500 13.200 9.800 20l2.900-3.600"/></svg>Telegram</a><a class="btn ghost" data-m="whatsapp" href="https://wa.me/380972327080" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M3.500 20.500l1.300-4.300A8.500 8.500 0 1 1 8 19.300l-4.500 1.200Z"/><path d="M8.900 8c.4-.4.9-.3 1.200.2l.6 1.200c.2.5-.6.9-.5 1.400.4 1.100 1.300 2 2.400 2.400.5.1.9-.7 1.400-.5l1.200.6c.5.3.6.8.2 1.200-2 1.900-8.300-4.400-6.500-6.500Z"/></svg>WhatsApp</a></div>'''
def msgs(u): return MSGS.replace('%s', u['viber'])
GMAP = 'https://www.google.com/maps/dir/?api=1&amp;destination=50.3992739,30.6000305'
plain = lambda x: re.sub('<[^>]+>', '', x)
def img(n, alt=''): return f'<img data-p="{n}" alt="{html.escape(alt)}" loading="lazy">'
def lst(k, x):
    t = k.split('.')[0]; c = ' class="check"' if 'check' in k else ''
    return f'<{t}{c}>' + ''.join(f'<li>{i}</li>' for i in x) + f'</{t}>'
def table(x):
    h, rows = x[0], x[1:]
    if rows and len(h) < len(rows[0]): h = [''] * (len(rows[0]) - len(h)) + h
    return '<div class="tw" tabindex="0"><table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in h) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td data-h="{html.escape(plain(h[i])) if i < len(h) else ""}">{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table></div>'
def block(b):
    k, x = b
    if k.startswith('table'): return table(x)
    if k[:2] in ('ul', 'ol'): return lst(k, x)
    return f'<{k}>{x}</{k}>'
def qa(x): # вопросы, набранные жирным в начале абзаца
    m = re.match(r'<b>([^<]+\?)</b>\s*(.+)', x, re.S); return f'<details><summary>{m[1]}</summary><p>{m[2]}</p></details>' if m else f'<p>{x}</p>'
def sections(bs, cls='light'):
    """заголовок слева, текст справа"""
    out, cur = [], None
    for b in bs:
        if b[0] == 'h2': cur = [b[1], []]; out.append(cur)
        else:
            if cur is None: cur = ['', []]; out.append(cur)
            cur[1].append(qa(b[1]) if b[0] == 'p' else block(b))
    return f'<section class="txt {cls}">' + ''.join(f'<div class="sec">{f"<h2>{h}</h2>" if h else ""}<div class="bd">{"".join(x)}</div></div>' for h, x in out if x) + '</section>'
def crumbs(lang, slug, P, h):
    c = [('#top', U[lang]['home'])]
    if '/' in slug: p = slug.split('/')[0]; c.append(('#/' + p, NAME[lang][p]))
    return '<nav class="crumbs">' + ''.join(f'<a href="{a}">{n}</a>' for a, n in c) + '</nav>'
NAME = {'uk': {'lazni': 'Лазні', 'podii': 'Свята', 'blog': 'Блог'}, 'ru': {'lazni': 'Бани', 'podii': 'Праздники', 'blog': 'Блог'}, 'en': {'lazni': 'Banyas', 'podii': 'Celebrations', 'blog': 'Blog'}}
def booking(u, take=None):
    b = f'<button type="button" class="btn hot" data-take="{take}">{u["take"]}</button>' if take is not None else f'<button type="button" class="btn hot" data-cart>{u["book"]}</button>'
    return f'<section class="bk"><div><h2>{u["bh"]}</h2><p class="lead">{u["bp"]}</p></div><div class="bks">{b}<a class="btn ghost" href="tel:+380972327080">+38 097 232 70 80</a>{msgs(u)}</div></section>'
def top(lang, slug, P, h, lead='', pic='', extra=''):
    return f'<div class="ptop{" wp" if pic else ""}"><div>{crumbs(lang, slug, P, h)}<h1>{h}</h1>{f"<p class=lead>{lead}</p>" if lead else ""}{extra}</div>{f"<div class=pp3>{pic}</div>" if pic else ""}</div>'
def bathcards(lang, P, skip=None):
    u = U[lang]; o = ''
    for s, (i, n, g, a, b, c) in BATH.items():
        if s == skip: continue
        nm = P['lazni/' + s]['h'].split(':')[0]; o += f'<li><a href="#/lazni/{s}">{img(i + "-01")}<span class="z">{nm}</span></a><span>{u["upto"].format(g)}, {a} {u["hr"]}</span></li>'
    return f'<ul class="mini">{o}</ul>'
def page(lang, slug, P):
    u, p = U[lang], P[slug]; h, bs = p['h'], p['b']; lead = ''
    if bs and bs[0][0] == 'p': lead, bs = bs[0][1], bs[1:]
    if slug.startswith('lazni/'):
        i, n, g, a, b, c = BATH[slug[6:]]; nm, _, sub = h.partition(':'); sub = sub.strip(); sub = sub[:1].upper() + sub[1:]
        cut = next(k for k, x in enumerate(bs) if x[0] == 'h2'); intro, rest = bs[:cut], bs[cut:]
        chk = next(x for x in rest if 'check' in x[0]); k = rest.index(chk); inc = rest[k - 1][1]; rest = rest[:k - 1] + rest[k + 1:]
        fit = plain(rest[1][1]); fith = rest[0][1]; rest = rest[2:]
        pr = f'<dl class="rate"><div><dt>{u["wd"]}</dt><dd>{a} <small>{u["hr"]}</small></dd></div><div><dt>{u["we"]}</dt><dd>{b} <small>{u["hr"]}</small></dd></div></dl>' + (f'<p class="nt">{u["night"]}</p>' if n == 0 else '')
        act = f'<div class="acts trio"><button type="button" class="btn hot" data-take="{n}">{u["take"]}</button>{looks(u, n, nm)}</div>'
        t = top(lang, slug, P, nm, sub, f'<button type="button" data-foto="{n}" aria-label="{nm}, {u["phw"]}">{img(i + "-01", nm)}</button>', pr + act)
        m = ''.join(f'<button type="button" data-foto="{n}" data-at="{q - 1}" aria-label="{nm}, {u["phw"]} {q}">{img(f"{i}-{q:02}")}</button>' for q in MOSAIC[i])
        return t + f'<div class="mos">{m}<button type="button" class="btn ghost" data-foto="{n}">{u["ph"].format(c)}</button></div><section class="txt light two"><div class="bd big1">' + ''.join(block(x) for x in intro) + f'<p><b>{fith}</b><br>{fit}</p></div><div class="bd"><h2>{inc}</h2>{block(chk)}</div></section>' + sections(rest, 'dark') + booking(u, n) + f'<section class="oth"><h2>{u["other"]}</h2>{bathcards(lang, P, slug[6:])}</section>'
    if slug == 'lazni':
        k = next(q for q, x in enumerate(bs) if x[0].startswith('table')); rows = ''
        for s, (i, n, g, a, b, c) in BATH.items():
            q = P['lazni/' + s]; t = q['b'][0][1]; t = re.split(' — ', t, maxsplit=1)[-1] if ' — ' in t else t
            rows += f'<li><a class="rp" href="#/lazni/{s}">{img(i + "-01", q["h"].split(":")[0])}</a><div><h2><a href="#/lazni/{s}">{q["h"].split(":")[0]}</a></h2><p>{t[:1].upper() + t[1:]}</p><p class="cost">{a} <small>{u["hr"]}</small></p><p>{u["upto"].format(g)}</p><div class="acts trio"><button type="button" class="btn hot" data-take="{n}">{u["take"]}</button>{looks(u, n, q["h"].split(":")[0])}</div></div></li>'
        return top(lang, slug, P, h, lead) + f'<section class="rows"><ul>{rows}</ul></section>' + sections(bs[k - 1:]) + booking(u)
    if slug == 'podii':
        ev = [s for s in P if s.startswith('podii/')]; it = ''
        for s in ev: it += f'<li><a href="#/{s}">{img(PIC[s])}<span class="z">{P[s]["h"]}</span></a><p>{plain(P[s]["b"][0][1])}</p></li>'
        k = [q for q, x in enumerate(bs) if x[0] == 'h2'][5]; return top(lang, slug, P, h, lead) + f'<section class="evs"><ul>{it}</ul></section>' + sections(bs[k:]) + booking(u)
    if slug == 'blog':
        it = ''; d = {re.search(r'#/([^"]+)', b[1])[1]: bs[q + 1][1] for q, b in enumerate(bs) if b[0] == 'h3' and '#/' in b[1]}
        for s in [s for s in P if s.startswith('blog/')]: it += f'<li><a href="#/{s}">{img(PIC[s])}</a><div><time>{P[s].get("time", "")}</time><h2><a href="#/{s}">{P[s]["h"]}</a></h2><p>{plain(d.get(s, ""))}</p></div></li>'
        return top(lang, slug, P, h, re.sub(r'\s*<a .*', '', lead)) + f'<section class="posts light"><ul>{it}</ul></section>'
    if slug == 'foto':
        g = ''
        for s, (i, n, mx, a, b, c) in BATH.items():
            nm = P['lazni/' + s]['h'].split(':')[0]; g += f'<div class="fg"><h2><a href="#/lazni/{s}">{nm}</a></h2><div>' + ''.join(f'<button type="button" data-foto="{n}" data-at="{q}" aria-label="{nm}, {u["phw"]} {q + 1}">{img(f"{i}-{q + 1:02}")}</button>' for q in range(c)) + '</div></div>'
        return top(lang, slug, P, h, lead) + f'<section class="fgs">{g}</section>' + sections(bs) + booking(u)
    if slug == 'faq':
        it = ''; q = None
        for k, x in bs:
            if k == 'summary': q = x
            elif q: it += f'<details><summary>{q}</summary><p>{x}</p></details>'; q = None
        return top(lang, slug, P, h, lead) + f'<section class="light faq1">{it}</section>' + booking(u)
    if slug == 'tsiny':
        sv = f'<section class="svl"><h2>{u["serv"]}</h2><p class="lead">{u["sp"]}</p><ul data-prices></ul></section>'
        return top(lang, slug, P, h, lead) + f'<section class="light txt">{table(bs[0][1])}</section>' + sv + sections(bs[1:]) + booking(u)
    if slug == 'poslugy':
        k = next(q for q, x in enumerate(bs) if x[0].startswith('table'))
        rest = [x for x in bs[k + 1:] if not (x[0] == 'p' and re.fullmatch(r'<a href="#bron">[^<]+</a>', x[1]))]
        return f'<section class="serv" data-serv><div class="sh-h">{crumbs(lang, slug, P, h)}<h1>{h}</h1><p class="lead">{lead}</p></div></section>' + sections(rest) + booking(u)
    if slug == 'kontakty':
        e = f'<div class="acts"><a class="btn hot" href="{GMAP}">{u["go"]}</a><a class="btn ghost" href="tel:+380972327080">{u["call"]}</a>{msgs(u)}</div>'
        m = f'<div class="map cmap"><button type="button" class="btn ghost" data-map>{u["map"]}</button><a class="gmap" href="https://maps.google.com/?cid=12659498005558091542" target="_blank" rel="noopener">{u["gm"]}</a></div>'
        return top(lang, slug, P, h, lead, '', e) + m + sections(bs) + booking(u)
    if slug == 'oplata': return top(lang, slug, P, h, lead) + '<section class="light gsec"><div data-guide></div></section>' + sections(bs) + booking(u)
    if slug in ('pravyla', 'pryvatnist'): return top(lang, slug, P, h, lead) + sections(bs)
    if slug.startswith('podii/'):
        ex = ''
        if 'check' in bs[0][0]: ex, bs = block(bs[0]), bs[1:]
        return top(lang, slug, P, h, lead, img(PIC[slug], h), ex) + sections(bs) + booking(u) + f'<section class="oth"><h2>{NAME[lang]["lazni"]}</h2>{bathcards(lang, P)}</section>'
    art = ''.join(qa(x) if k == 'p' else block([k, x]) for k, x in bs)
    nx = [s for s in P if s.startswith('blog/') and s != slug]; j = sorted(P).index(slug) % len(nx); nx = (nx + nx)[j:j + 3]
    return top(lang, slug, P, h, '', img(PIC[slug], h), f'<time>{p.get("time", "")}</time>') + f'<article class="light art"><p class="in1">{lead}</p>{art}</article>' + booking(u) + '<section class="oth"><ul class="mini">' + ''.join(f'<li><a href="#/{s}">{img(PIC[s])}<span class="z">{P[s]["h"]}</span></a></li>' for s in nx) + '</ul></section>'
def render():
    o = json.loads((R / 'src/pages.json').read_text())
    def fin(x):
        x = re.sub(r'>([^<]*)', lambda m: '>' + re.sub(r'\+38 (\d{3}) (\d{3}) (\d\d) (\d\d)', '+38\u00a0\\1\u00a0\\2\u00a0\\3\u00a0\\4', m[1]), x)
        return x.replace('href="#bron"', 'href="#bron" data-cart').replace('href="https://', 'target="_blank" rel="noopener" href="https://')
    return {l: {s: {'t': P[s]['t'], 'd': P[s]['d'], 'h': fin(page(l, s, P))} for s in P} for l, P in o.items()}
if __name__ == '__main__':
    r = render(); print({l: len(json.dumps(v)) // 1024 for l, v in r.items()})
