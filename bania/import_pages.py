"""Переносит тексты страниц с нынешнего сайта клиента в src/pages.json: python -I import_pages.py <папка с html>
Запускается один раз; дальше тексты правятся прямо в src/pages.json."""
import re, sys, json, html, pathlib
from html.parser import HTMLParser
D = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parent
SLUGS = ['lazni','lazni/prytulok-kontrabandysta','lazni/silver','lazni/mayachok','lazni/bilyi-budynok','tsiny','poslugy','podii','podii/den-narodzhennya','podii/dlya-dvokh','podii/parubochyi','podii/korporatyv','podii/vodokhreshche','blog','blog/shcho-take-laznia','blog/banya-z-opolonkoyu-kyiv','blog/yak-pravylno-parytysya','blog/shcho-vzyaty-v-laznyu','blog/laznia-chy-sauna','blog/yak-zaparyty-vinyk','blog/laznia-vzymku-opolonka','blog/koryst-lazni','blog/den-narodzhennya-v-lazni','foto','faq','kontakty','pravyla']
esc = lambda s: html.escape(s, quote=False)
def link(h, slug):
    h = re.sub(r'^https?://www\.baninadnipri\.kiev\.ua', '', h)
    if re.match(r'(tel:|viber:|https?:)', h): return h
    if '#bron' in h: return '#bron'
    if h.startswith('#'): return ''
    if not h.startswith('/'): h = '/' + slug + '/' + h
    h = re.sub(r'^/(ru|en)/', '/', h).strip('/')
    return '#/' + h if h in SLUGS else '#top' if h == '' else ''
class P(HTMLParser):
    def __init__(s, slug): super().__init__(); s.slug=slug; s.o=[]; s.on=s.skip=0; s.b=None; s.box=None; s.a=[]
    def start(s, k): s.end(); s.b=[k,'']
    def end(s):
        if s.b:
            x=re.sub(r'\s+',' ',s.b[1]).strip(); x=re.sub(r'<b>\s*</b>','',x)
            if x:
                k=s.b[0]
                if s.box is not None and k in('li','td','th','dt','dd'):
                    if k=='li': s.box[1].append(x)
                    elif k in('td','th'): s.box[1] and s.box[1][-1].append(x)
                elif s.box is None: s.o.append([k,x])
            s.b=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='main': s.on=1
        if not s.on: return
        if t in('script','style','svg','form','button'): s.skip+=1
        if s.skip: return
        if t in('ul','ol','table'): s.end(); s.box=[t+('.'+a['class'].split()[0] if a.get('class') else ''),[]]
        elif t=='tr' and s.box: s.end(); s.box[1].append([])
        elif t in('h1','h2','h3','p','li','td','th','summary','time','dt','dd'): s.start(t)
        elif s.b:
            if t=='a': h=link(a.get('href',''),s.slug); s.a.append(bool(h)); s.b[1]+=f'<a href="{html.escape(h)}">' if h else ''
            elif t in('strong','b'): s.b[1]+='<b>'
            elif t=='br': s.b[1]+='<br>'
    def handle_endtag(s,t):
        if not s.on: return
        if t=='main': s.end(); s.on=0; return
        if t in('script','style','svg','form','button'): s.skip-=1; return
        if s.skip: return
        if t in('ul','ol','table'): s.end(); s.box and s.o.append(s.box); s.box=None
        elif t in('h1','h2','h3','p','li','td','th','summary','time','dt','dd'): s.end()
        elif s.b:
            if t=='a' and s.a and s.a.pop(): s.b[1]+='</a>'
            elif t in('strong','b'): s.b[1]+='</b>'
    def handle_data(s,d):
        if s.on and not s.skip and s.b: s.b[1]+=esc(d)
# часы 08:00–24:00 убраны по просьбе заказчика: сайт пишет 24/7
HOURS = [(r'\s*Ціни діють з 08:00 до 24:00\.',''),(r'\s*Цены действуют с 08:00 до 24:00\.',''),(r'\s*Prices apply from 08:00 to 24:00\.',''),
 (r'Ціни з 08:00 до 24:00\. ',''),(r'Цены с 08:00 до 24:00\. ',''),
 (r',? (і|и) (діють|действуют) (з|с) 08:00 до 24:00',''),(r'(,| and)?\s*(and )?(apply|are valid) (from )?08:00\s*(to|–|-|until)\s*24:00',''),
 (r', from 08:00 to 24:00',''),(r'We are open daily from 08:00 to 24:00, so call or message us on Viber during those hours','We are open around the clock, so call or message us on Viber any time'),(r'open daily from 08:00 to 24:00','open around the clock'),(r'(Viber )?можна в цей час','\\1можна будь-коли'),(r'в Viber можно в это время','в Viber можно в любое время'),(r'(Щодня|Ежедневно|Daily) 08:00–24:00','24/7'),(r' \(00:00–08:00\)',''),(r', 0?8:00\s*[–-]\s*24:00',''),(r'(працюємо )?щодня з 0?8:00 до 24:00','працюємо цілодобово'),(r'(работаем )?ежедневно с 0?8:00 до 24:00','работаем круглосуточно')]
def load(lang, slug):
    f = D/('x'+('' if lang=='uk' else lang+'_')+slug.replace('/','_')+'_.html'); s=f.read_text(errors='replace'); p=P(slug); p.feed(s); p.end()
    t=html.unescape(re.search(r'<title>(.*?)</title>',s,re.S)[1]); m=re.search(r'<meta name="?description"? content=(?:"([^"]*)"|([^ >]+))',s); d=html.unescape(m[1] or m[2]) if m else ''
    B=p.o; out={'t':t,'d':d,'b':[]}
    if B and B[0][0].startswith('ol'): B=B[1:]
    skip=False; G='maps.google.com/?cid'
    for b in B:
        k,x=b[0],b[1]
        if k=='h1': out['h']=x; continue
        if k=='time': out['time']=out.get('time') or x; continue
        if k=='h3' and skip: continue
        if k in('h2','h3'):
            plain=re.sub('<[^>]+>','',x)
            skip=bool(re.match(r'(Забронювати лазню|Забронировать баню|Book (a|the|your)|Book |Інші лазні|Другие бани|Other (banyas|bath)|Які лазні підійдуть|Какие бани подойдут|Which (banyas|bath)|Усі лазні$|Все бани$|All (banyas|bath)|Додаткові послуги|Дополнительные услуги|Extra services|Additional services|~~)',plain))
            if slug.startswith('lazni/') and re.match(r'(Вартість|Стоимость|Prices?|Cost)$',plain) and 'cost' not in out: skip=True; out['cost']=1
            if slug=='foto' and k=='h2' and re.search(r'href="#/lazni/',x): skip=True
        if skip: continue
        if isinstance(x,str) and G in x and len(re.sub('<[^>]+>','',x))<90: continue
        if k in('dt','dd'): continue
        if k=='p' and re.match(r'(<b>)?(Хочете перевірити|Хотите проверить|Want to (try|check))',x): break
        if k.startswith('ul.chips'): continue
        out['b'].append([k,x])
    out.pop('cost',0); s=json.dumps(out,ensure_ascii=False)
    for a,b in HOURS: s=re.sub(a,b,s)
    return json.loads(s)
o={l:{s:load(l,s) for s in SLUGS} for l in('uk','ru','en')}
(R/'src/pages.json').write_text(json.dumps(o,ensure_ascii=False,indent=0))
if __name__=='__main__':
    for s in SLUGS: print(s,[len(o[l][s]['b']) for l in o],[o[l][s]['b'][-1][0] for l in o])
    for l in o:
        for m in re.findall(r'[^."]{0,90}(?:0?8:00|24:00|00:00)[^."]{0,60}',json.dumps(o[l],ensure_ascii=False)): print(l,m)
