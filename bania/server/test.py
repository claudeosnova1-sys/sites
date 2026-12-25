"""Проверка сервера брони на поддельных mono и Telegram: python3 test.py. Нужны php, openssl. Настоящие ключи и сеть не нужны."""
import base64, concurrent.futures as cf, datetime as dt, hashlib, hmac, http.server, json, os, pathlib, re, sqlite3, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
H = pathlib.Path(__file__).resolve().parent; D = pathlib.Path(tempfile.mkdtemp()); (D/'www').mkdir(); os.symlink(H/'api', D/'www/api')
P, F = 8931, 8932; TG = 'TEST:token'; SEC = 's' * 40; bad = 0; sent = []; inv = {}; fail = set()
subprocess.run(['openssl', 'ecparam', '-genkey', '-name', 'prime256v1', '-noout', '-out', D/'k.pem'], check=True, capture_output=True)
PUB = base64.b64encode(subprocess.run(['openssl', 'ec', '-in', D/'k.pem', '-pubout'], capture_output=True).stdout).decode()
def sign(b): return base64.b64encode(subprocess.run(['openssl', 'dgst', '-sha256', '-sign', D/'k.pem'], input=b, capture_output=True).stdout).decode()
class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def go(s):
        b = json.loads(s.rfile.read(int(s.headers.get('Content-Length') or 0)) or b'{}'); p = s.path; code, r = 200, {}
        if '/invoice/create' in p:
            if 'create' in fail: code, r = 500, {}
            else: i = f'inv{len(inv)}'; inv[i] = {**b, 'status': 'created', 'at': 0}; r = {'invoiceId': i, 'pageUrl': 'https://pay.test/' + i}
        elif '/invoice/status' in p: i = p.split('=')[1]; r = {'invoiceId': i, 'status': inv[i]['status'], 'amount': inv[i]['amount'], 'finalAmount': inv[i]['amount'], 'modifiedDate': stamp()}
        elif '/invoice/cancel' in p and 'cancel' in fail: code = 500
        elif '/invoice/cancel' in p: inv[b['invoiceId']]['cancelled'] = 1; r = {'status': 'success'}
        elif '/invoice/remove' in p: inv[b['invoiceId']]['removed'] = 1
        elif '/pubkey' in p: r = {'key': PUB}
        elif p.startswith('/bot'):
            if 'tg' in fail: code = 502
            else: sent.append((p.split('/')[-1], b)); r = {'ok': True, 'result': {}}
        s.send_response(code); s.end_headers(); s.wfile.write(json.dumps(r).encode())
    do_GET = do_POST = go
def stamp(d=0): return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=d)).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
def req(a, data=None, head={}, raw=None, **q):
    body = raw if raw is not None else json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(f'http://127.0.0.1:{P}/api/index.php?' + urllib.parse.urlencode({'a': a, **q}), body, {'Content-Type': 'application/json', **head})
    try:
        with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read())
    except urllib.error.HTTPError as e: return {**json.loads(e.read() or '{}'), 'http': e.code}
def ok(n, c, x=''):
    global bad; bad += not c; print('✓' if c else '✗ ПРОВАЛ', n, '' if c else x)
nk = 0
def order(day=5, hour=12, bath=1, hours=3, guests=4, **k):
    global nk; nk += 1; d = (dt.date.today() + dt.timedelta(day)).isoformat()
    return {'key': f'key-{nk:016}', 'bath': bath, 'day': d, 'hour': hour, 'hours': hours, 'guests': guests, 'extras': {}, 'name': 'Тест', 'phone': f'097{nk:07}', 'agree': True, 'lang': 'uk', **k}
def hook(i, status, d=0, amount=None):
    if i in inv: inv[i]['status'] = status
    b = json.dumps({'invoiceId': i, 'status': status, 'amount': amount or inv[i]['amount'], 'finalAmount': amount or inv[i]['amount'], 'modifiedDate': stamp(d)}).encode(); return req('mono', raw=b, head={'X-Sign': sign(b)})
def last(): return f'inv{len(inv) - 1}'
upd = 0
def bot(x, chat=77, first='Адмін', cb=False):
    global upd; upd += 1; n = len(sent); c = {'id': chat, 'type': 'private'}; m = {'message_id': 1, 'chat': c, 'from': {'id': chat, 'first_name': first, 'language_code': 'uk'}}
    u = {'update_id': upd, **({'callback_query': {'id': '1', 'message': m, 'data': x, 'from': m['from']}} if cb else {'message': {**m, 'text': x}})}
    req('tg', u, {'X-Telegram-Bot-Api-Secret-Token': hmac.new(SEC.encode(), b'tg-hook', hashlib.sha256).hexdigest()[:48]}); time.sleep(.25); return [b for k, b in sent[n:] if k not in ('answerCallbackQuery', 'editMessageReplyMarkup') and b.get('chat_id') == chat]
def tap(d, chat=77): return bot(d, chat, cb=True)
def sendfile(chat, **f):
    global upd; upd += 1; n = len(sent); req('tg', {'update_id': upd, 'message': {'message_id': 2, 'chat': {'id': chat, 'type': 'private'}, 'from': {'id': chat, 'first_name': 'Гість', 'language_code': 'uk'}, **f}}, {'X-Telegram-Bot-Api-Secret-Token': hmac.new(SEC.encode(), b'tg-hook', hashlib.sha256).hexdigest()[:48]}); time.sleep(.25); return sent[n:]
PHOTO = {'photo': [{'file_id': 'small'}, {'file_id': 'BIG'}]}
def data(m): return [k.get('callback_data') for r in m['reply_markup']['inline_keyboard'] for k in r]
def sql(s, *a):
    c = sqlite3.connect(D/'data/bania.sqlite', timeout=9); r = c.execute(s, a).fetchall(); c.commit(); c.close(); return r

def conf(pay): (D/'bania-config.php').write_text(re.sub(r"'secret'     => ''", f"'secret' => '{SEC}'", (H/'config.example.php').read_text()).replace("__DIR__ . '/bania-data'", f"'{D}/data'").replace("'pay'        => 'off'", f"'pay' => '{pay}'").replace("'tg_token'   => ''", f"'tg_token' => '{TG}'").replace("'tg_name'    => ''", "'tg_name' => 'bania_bot'").replace("'cron_key'   => ''", "'cron_key' => 'cron-key-for-tests'").replace("'admin_code' => ''", "'admin_code' => 'very-long-code'").replace('return [', f"return [ 'mono_api'=>'http://127.0.0.1:{F}', 'tg_api'=>'http://127.0.0.1:{F}',"))
conf('mono')
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', F), Fake).serve_forever, daemon=True).start()
srv = subprocess.Popen(['php', '-d', 'opcache.enable=0', '-S', f'127.0.0.1:{P}', '-t', D/'www'], env={**os.environ, 'PHP_CLI_SERVER_WORKERS': '10', 'BANIA_CONFIG': str(D/'bania-config.php'), 'no_proxy': '*', 'HTTP_PROXY': '', 'http_proxy': ''}, stdout=subprocess.DEVNULL, stderr=open(D/'err', 'w'))
CRON = 'cron-key-for-tests'
def later(code, sec): sql('UPDATE booking SET hold=hold-? WHERE code=?', sec, code); req('cron', key=CRON)
def calls(): sql('DELETE FROM hit')
try:
    for _ in range(50):
        try: req('busy', bath=0, **{'from': '2027-01-01'}); break
        except Exception: time.sleep(.1)
    r = bot('/admin wrong'); ok('чужой пароль администратора не проходит', 'не підходить' in r[0]['text'], r)
    r = bot('/admin very-long-code'); ok('администратор подключился', any('Ви адміністратор' in x.get('text', '') for x in r), r)
    r = tap('l:0', 555); ok('чужой чат не видит броней', r == [], r)
    # цена и бронь
    o = order(extras={'0': 1, '2': 2}); b = req('book', o); wd = dt.date.fromisoformat(o['day']).weekday() < 5; t = (1300 if wd else 1450) * 3 + 700 + 600
    ok('цена считается на сервере', b.get('total') == t and b['state'] == 'hold', b); ok('предоплата 30%, вверх до 10 грн', b['prepay'] == -(-t * 3 // 100) * 10, b); ok('счёт в mono в копейках и на 15 минут', inv['inv0']['amount'] == b['prepay'] * 100 and inv['inv0']['validity'] == 900, inv)
    ok('повторное нажатие не создаёт вторую бронь', req('book', o)['code'] == b['code'] and len(inv) == 1)
    ok('время занято, пока идёт оплата', req('book', order(hour=14)).get('error') == 'busy'); z = req('busy', bath=1, days=1, **{'from': o['day']}); ok('занятое время видно на сайте', len(z['busy']) == 1, z)
    ok('впритык после гостя можно', req('book', order(hour=15)).get('state') == 'hold')
    i = 'inv0'; body = b'{"invoiceId":"inv0","status":"success"}'; ok('поддельное сообщение об оплате отклонено', req('mono', raw=body, head={'X-Sign': base64.b64encode(b'x' * 70).decode()}).get('http') == 403)
    n = len(sent); hook(i, 'success'); time.sleep(.3); s = req('status', code=b['code']); ok('оплата подтверждает бронь', s['state'] == 'paid', s); ok('администратор получил новую бронь', any('Нова бронь' in x['text'] and 'Перенести' in json.dumps(x, ensure_ascii=False) for k, x in sent[n:] if 'text' in x))
    n = len(sent); hook(i, 'success', 1); hook(i, 'processing', -60); time.sleep(.2); ok('повтор и опоздавшее сообщение банка ничего не ломают', req('status', code=b['code'])['state'] == 'paid' and len(sent) == n)
    # Telegram гостя
    bid = sql('SELECT id FROM booking WHERE code=?', b['code'])[0][0]; r = bot('/start ' + b['code'], 900, 'Гість'); ok('гость получает бронь в Telegram с адресом и воротами', any('воротами' in x['text'] for x in r), r)
    r = bot('/start ' + b['code'], 901, 'Чужий'); ok('чужой не привяжет чужую бронь', 'Не знайшов' in r[0]['text'], r); r = bot('/start', 902); ok('гость открывает форму внутри Telegram', 'web_app' in json.dumps(r), r)
    # перенос и отмена с возвратом
    r = tap(f'o:{bid}'); ok('карточка брони с кнопками', f'cx:{bid}' in data(r[0]) and f'w:m{bid}' in data(r[0]), r)
    r = tap(f'w:m{bid}'); days = [d for d in data(r[0]) if d.startswith('w:') and '.p' not in d]; ok('перенос: выбор дня', len(days) == 28, r); r = tap(days[5]); hrs = [d.split('.')[-1] for d in data(r[0]) if d.count('.') == 2]; ok('перенос: занятые часы скрыты, свои нет', '12' in hrs and '15' not in hrs and '13' not in hrs, hrs)
    r = tap(days[9] + '.18'); ok('перенос сохранён, гость узнал', 'Перенесено' in r[0]['text'] and any(x.get('chat_id') == 900 and 'перенесено' in x['text'] for _, x in sent[-4:]), r); m = req('status', code=b['code']); ok('после переноса цена по новому дню', m['hour'] == 18 and m['total'] == (1300 if (dt.date.today() + dt.timedelta(9)).weekday() < 5 else 1450) * 3 + 1300, m)
    r = tap(f'cx:{bid}'); ok('отмена спрашивает о возврате', f'c1:{bid}' in data(r[0]) and f'c0:{bid}' in data(r[0])); r = tap(f'c1:{bid}'); ok('отмена с возвратом денег', inv['inv0'].get('cancelled') == 1 and 'зроблено' in r[0]['text'], r); r = tap(f'c1:{bid}'); ok('второй раз не отменить', 'вже щось' in r[0]['text'], r)
    # отказ, просрочка, поздняя оплата
    calls(); x = req('book', order(day=6)); hook(last(), 'failure'); ok('оплата не прошла: время свободно', req('status', code=x['code'])['state'] == 'failed' and req('book', order(day=6)).get('state') == 'hold')
    x = req('book', order(day=7)); xi = last(); later(x['code'], 2000); ok('не оплатил за 15 минут: время свободно', req('status', code=x['code'])['state'] == 'expired' and inv[xi].get('removed') == 1)
    y = req('book', order(day=7)); yi = last(); hook(yi, 'success'); n = len(sent); hook(xi, 'success'); time.sleep(.3); s = req('status', code=x['code']); ok('поздняя оплата занятого времени возвращается сама', s['state'] == 'cancelled' and s['refund'] == 'done' and inv[xi].get('cancelled') == 1, s); ok('и администратор знает', any('Повертаємо' in v.get('text', '') for _, v in sent[n:])); ok('бронь второго гостя цела', req('status', code=y['code'])['state'] == 'paid')
    x = req('book', order(day=8)); xi = last(); inv[xi]['status'] = 'success'; ok('сообщение банка потерялось: сайт спросил сам', req('status', code=x['code'])['state'] == 'paid')
    x = req('book', order(day=8, hour=18)); ok('гость передумал: время свободно сразу', req('drop', {'code': x['code']})['state'] == 'cancelled' and req('book', order(day=8, hour=18)).get('state') == 'hold')
    x = req('book', order(day=9, hour=9)); hook(last(), 'success', amount=100); ok('недоплату не принимаем', req('status', code=x['code'])['state'] == 'cancelled')
    fail.add('create'); x = req('book', order(day=10)); fail.clear(); ok('банк не отвечает: понятная ошибка, время не висит', x.get('error') == 'pay' and req('book', order(day=10)).get('state') == 'hold', x)
    # 20 гостей жмут одновременно
    calls(); 
    os_ = [order(day=12, hour=17 + k % 3) for k in range(14)]
    with cf.ThreadPoolExecutor(14) as e: r = list(e.map(lambda q: req('book', q), os_))
    ok('14 гостей одновременно: время досталось одному', sum('code' in q for q in r) == 1 and all(q.get('error') == 'busy' for q in r if 'code' not in q), r)
    # заявки
    calls(); ok('ночь только в «Притулку»', [req('book', order(day=13, hour=22, hours=4, bath=b)).get('error') for b in (1, 2, 3)] == ['time'] * 3)
    calls(); n = len(sent); x = req('book', order(day=13, hour=22, hours=4, bath=0)); time.sleep(.2); ok('ночь идёт заявкой', x['state'] == 'request' and x['total'] == 0 and any('Нова заявка' in v.get('text', '') for _, v in sent[n:]), x); g = req('book', order(day=13, hour=10, guests=9)); ok('компания больше нормы идёт заявкой', g['state'] == 'request', g)
    rid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; tap(f'pr:{rid}'); r = bot('багато'); ok('цена словами не принимается', 'лише число' in r[0]['text'], r); r = bot('9000 грн'); s = req('status', code=x['code']); ok('администратор назвал цену: есть ссылка на предоплату', s['state'] == 'offer' and s['total'] == 9000 and s['prepay'] == 2700 and 'pay.test' in r[0]['text'], (s, r)); hook(last(), 'success'); ok('заявка оплачена', req('status', code=x['code'])['state'] == 'paid')
    # администратор записывает и закрывает
    d = (dt.date.today() + dt.timedelta(14)).strftime('%y%m%d'); tap(f'w:a.2.{d}.15.3'); r = bot('Олена 097 123 45 67 4'); ok('бронь по телефону записана', 'Записано' in r[0]['text'] and '+380971234567' in r[0]['text'] and 'Гостей: 4' in r[0]['text'], r); ok('сайт не продаст это время', req('book', order(day=14, hour=16, bath=2)).get('error') == 'busy')
    r = tap(f'w:b.2.{d}.19.2'); ok('время закрыто', 'Час закрито' in r[0]['text'] and req('book', order(day=14, hour=19, bath=2)).get('error') == 'busy', r); k = [q for q in data(r[0]) if q.startswith('c0')][0]; tap(k); ok('время открыто снова', req('book', order(day=14, hour=19, bath=2)).get('state') == 'hold'); r = tap(f'w:b.2.{d}.15.1'); ok('закрыть занятое нельзя', 'зайнятий' in r[0]['text'], r); r = tap('l:7'); ok('список на неделю', len(data(r[0])) > 2, r)
    # проверка полей
    calls(); e = lambda **k: req('book', order(day=15, **k)).get('error'); ok('плохие данные отклонены', [e(phone='123'), e(name='A'), e(agree=False), e(bath=9), e(hours=0), e(hour=25), e(day=-1) if 0 else req('book', order(day=-1)).get('error'), req('book', order(day=90)).get('error'), e(total=5)] == ['phone', 'name', 'agree', 'bath', 'hours', 'time', 'late', 'far', 'price'])
    calls(); r = [req('book', order(day=16 + k, phone='0975555555')).get('error') for k in range(4)]; ok('один телефон держит не больше трёх броней', r == [None] * 3 + ['many'], r); r = [req('book', order(day=-1)).get('error') for k in range(20)]; ok('перебор запросов остановлен', r[-1] == 'many'); calls()
    # форма внутри Telegram
    u = {'auth_date': str(int(time.time())), 'query_id': 'q', 'user': json.dumps({'id': 903, 'first_name': 'Я'})}; k = hmac.new(b'WebAppData', TG.encode(), hashlib.sha256).digest(); u['hash'] = hmac.new(k, '\n'.join(f'{a}={u[a]}' for a in sorted(u)).encode(), hashlib.sha256).hexdigest()
    x = req('book', order(day=20, tg=urllib.parse.urlencode(u))); hook(last(), 'success'); time.sleep(.3); ok('бронь из Telegram: подтверждение пришло гостю', any(v.get('chat_id') == 903 and 'Лазня ваша' in v.get('text', '') for _, v in sent)); u['user'] = json.dumps({'id': 77}); x = req('book', order(day=21, tg=urllib.parse.urlencode(u))); ok('подделанные данные Telegram не принимаются', sql('SELECT tg FROM booking WHERE code=?', x['code'])[0][0] is None)
    # напоминание, очередь, стирание данных
    c = sql("SELECT code FROM booking WHERE tg=903")[0][0]; now = int(time.time()); sql('UPDATE booking SET t0=?,t1=?,created=? WHERE code=?', now + 7200, now + 14400, now - 9e5, c); n = len(sent); req('cron', key=CRON); req('cron', key=CRON); r = [v for _, v in sent[n:] if v.get('chat_id') == 903]; ok('напоминание приходит один раз', len(r) == 1 and 'Нагадуємо' in r[0]['text'], r)
    fail.add('tg'); x = req('book', order(day=22, hour=2, bath=0)); time.sleep(.2); fail.clear(); n = len(sent); sql('UPDATE outbox SET due=0'); req('cron', key=CRON); ok('Telegram лежал: сообщение дошло позже', any('Нова заявка' in v.get('text', '') for _, v in sent[n:]))
    sql('UPDATE booking SET t0=1,t1=2 WHERE code=?', c); req('cron', key=CRON); ok('старые имя и телефон стёрты', sql('SELECT name,phone,tg FROM booking WHERE code=?', c)[0] == (None, None, None)); ok('чужой не запустит настройку', req('setup', key='x').get('http') == 404 and req('cron').get('http') == 404); r = req('setup', key=CRON); ok('настройка подключает бота', r.get('bot') == 'ok' and r['admins'] == 1, r)
    calls(); x = req('book', order(day=24)); hook(last(), 'success'); n = len(sent); hook(last(), 'reversed', 5); time.sleep(.2); ok('возврат в кабинете банка снимает бронь', req('status', code=x['code'])['state'] == 'cancelled' and any('в кабінеті банку' in v.get('text', '') for _, v in sent[n:]))
    x = req('book', order(day=45, tg='')); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; hook(last(), 'success'); bot('/start ' + x['code'], 910, 'Гість'); r = tap('l:a'); ok('список всех будущих броней', f'o:{bid}' in data(r[0]), r); r = tap('w:b.1'); ok('бот листает дни дальше 28', 'w:b.1.p28' in data(r[0])); r = tap('w:b.1.p28'); far = (dt.date.today() + dt.timedelta(45)).strftime('%y%m%d'); ok('и доходит до даты через полтора месяца', f'w:b.1.{far}' in data(r[0]) and 'w:b.1.p56' in data(r[0]), data(r[0]))
    fail.add('cancel'); r = tap(f'c1:{bid}'); fail.clear(); time.sleep(.2); g = [v['text'] for _, v in sent if v.get('chat_id') == 910]; ok('банк не вернул деньги: гостю не обещают, администратора предупреждают', 'НЕ ВДАЛОСЯ' in r[0]['text'] and 'вручну' in g[-1] and 'на вашу картку' not in g[-1], g[-1:])
    calls(); ok('нелепые телефоны отклонены', [req('book', order(day=26, phone=p)).get('error') for p in ('0000000000', '1234567890', '380000000000')] == ['phone'] * 3); x = req('book', order(day=26, phone='80971234567')); ok('номер через 8 исправлен', sql('SELECT phone FROM booking WHERE code=?', x['code'])[0][0] == '+380971234567'); x = req('book', order(day=27, extras={'5': 1})); ok('«від» виден, когда цена не окончательная', x['from'] is True)
    r = tap('al'); ok('администратора можно убрать', 'ar:77' in data(r[0])); tap('ar:77'); calls(); ok('без администратора сайт не обещает бронь', req('book', order(day=28)).get('error') == 'closed'); bot('/admin very-long-code')
    conf('off'); calls(); x = req('book', order(day=29)); ok('без оплаты: заявка с известной суммой', x['state'] == 'request' and x['total'] > 0 and x['prepay'] == 0, x); time.sleep(.2); r = [v for _, v in sent if v.get('chat_id') == 77][-1]; k = [d for d in data(r) if d and d.startswith('ok:')]; ok('и кнопкой «Підтвердити»', 'підтвердіть час' in r['text'] and len(k) == 1, r); tap(k[0]); ok('подтверждённая заявка занимает время', req('status', code=x['code'])['state'] == 'phone' and req('book', order(day=29)).get('error') == 'busy'); conf('mono')
    # перевод на IBAN ФОП
    IB = 'UA' + next(f'{k:02}' for k in range(98) if int('305299' + '0' * 11 + '12345678' + '3010' + f'{k:02}') % 97 == 1) + '305299' + '0' * 11 + '12345678'
    conf('iban'); time.sleep(.1); calls(); ok('IBAN не вписан: сайт просит позвонить', req('book', order(day=30)).get('error') == 'closed')
    f = D/'bania-config.php'; f.write_text(f.read_text().replace("'iban'       => ''", f"'iban' => '{IB[:-1]}9'").replace("'iban_name'  => ''", "'iban_name' => 'ФОП Тест'").replace("'iban_code'  => ''", "'iban_code' => '1234567890'")); time.sleep(.1); calls()
    ok('опечатка в IBAN найдена', 'опечатка' in str(req('setup', key=CRON).get('iban')) and req('book', order(day=30)).get('error') == 'closed'); f.write_text(f.read_text().replace(IB[:-1] + '9', IB)); time.sleep(.1); calls(); r = req('setup', key=CRON); ok('настройка IBAN в порядке', r.get('iban') == 'ok', r)
    n = len(inv); x = req('book', order(day=30)); i = x.get('iban') or {}; bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]
    ok('IBAN: сайт получает реквизиты и полчаса на перевод', x['state'] == 'hold' and i.get('iban') == IB and i['sum'] == x['prepay'] and str(bid) in i['text'] and 1700 < x['left'] <= 1800 and len(inv) == n and not x.get('pay'), x)
    r = sendfile(920, **PHOTO); ok('квитанция без брони: бот объясняет', 'Не бачу броні' in r[0][1]['text'], r)
    r = bot('/start ' + x['code'], 920, 'Гість'); ok('бот шлёт реквизиты', IB in r[0]['text'] and 'ФОП Тест' in r[0]['text'] and 'квитанцію' in r[0]['text'], r)
    r = sendfile(920, document={'file_id': 'D', 'mime_type': 'application/zip'}); ok('чужой формат не принимаем', 'PDF' in r[0][1]['text'] and req('status', code=x['code'])['state'] == 'hold', r)
    r = sendfile(920, **PHOTO); a = [b for k, b in r if k == 'sendPhoto' and b['chat_id'] == 77]; ok('фото квитанции пришло администратору с кнопками', bool(a) and a[0]['photo'] == 'BIG' and '_m' not in a[0] and {f'g1:{bid}', f'g0:{bid}'} <= set(data(a[0])) and any('отримали' in b.get('text', '') for _, b in r), r)
    sql('UPDATE booking SET hold=1 WHERE id=?', bid); n = len(sent); req('cron', key=CRON); req('cron', key=CRON); ok('время держится до проверки, администратору напомнили', req('status', code=x['code'])['state'] == 'check' and req('book', order(day=30)).get('error') == 'busy' and sum('досі чекає' in b.get('caption', '') for _, b in sent[n:]) == 1, sent[n:])
    r = tap(f'rc:{bid}'); ok('квитанцию можно открыть ещё раз', r[0].get('photo') == 'BIG', r); r = tap(f'g0:{bid}'); s = req('status', code=x['code']); ok('деньги не пришли: гостя просят проверить', s['state'] == 'hold' and s['left'] > 1700 and any(b.get('chat_id') == 920 and 'не бачимо' in b.get('text', '') for _, b in sent[-3:]), r)
    r = sendfile(920, document={'file_id': 'PDF1', 'mime_type': 'application/pdf'}); ok('PDF тоже подходит', any(k == 'sendDocument' and b['document'] == 'PDF1' for k, b in r), r); ok('чужой не подтвердит деньги', tap(f'g1:{bid}', 555) == [] and req('status', code=x['code'])['state'] == 'check')
    r = tap(f'g1:{bid}'); s = req('status', code=x['code']); ok('деньги пришли: бронь подтверждена, гость узнал', s['state'] == 'paid' and s['prepay'] == x['prepay'] and any(b.get('chat_id') == 920 and 'Лазня ваша' in b.get('text', '') for _, b in sent[-3:]), r); r = tap(f'g1:{bid}'); ok('второе нажатие ничего не меняет', 'раніше' in r[0]['text'], r)
    r = tap(f'c1:{bid}'); ok('отмена: деньги возвращает администратор вручную', 'вручну' in r[0]['text'] and req('status', code=x['code'])['refund'] == 'hand', r); r = tap(f'o:{bid}'); ok('есть кнопка «Гроші повернуто»', f'rb:{bid}' in data(r[0]), r); tap(f'rb:{bid}'); ok('возврат отмечен, гость узнал', any(b.get('chat_id') == 920 and 'повернули' in b.get('text', '') for _, b in sent[-3:]))
    x = req('book', order(day=31)); bot('/start ' + x['code'], 921, 'Гість'); later(x['code'], 4000); time.sleep(.2); ok('время вышло: бот просит квитанцию, если перевод уже был', any(b.get('chat_id') == 921 and 'вже переказали' in b.get('text', '') for _, b in sent[-3:])); sendfile(921, **PHOTO); ok('опоздавшая квитанция возвращает свободное время', req('status', code=x['code'])['state'] == 'check')
    x = req('book', order(day=32)); bot('/start ' + x['code'], 922, 'Гість'); later(x['code'], 4000); req('book', order(day=32)); r = sendfile(922, **PHOTO); s = req('status', code=x['code']); ok('опоздал, а время заняли: администратор вернёт деньги', s['state'] == 'cancelled' and s['refund'] == 'hand' and any('Поверніть гроші' in b.get('caption', '') for _, b in r), r)
    calls(); x = req('book', order(day=33, hour=22, hours=4, bath=0)); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; bot('/start ' + x['code'], 923, 'Гість'); tap(f'pr:{bid}'); r = bot('9000'); s = req('status', code=x['code']); ok('заявка: цена названа, гость получил реквизиты и ссылку', s['state'] == 'offer' and s['iban']['sum'] == 2700 and 'booking=' + x['code'] in s['pay'] and any(b.get('chat_id') == 923 and IB in b.get('text', '') for _, b in sent[-3:]), s); r = tap(f'g1:{bid}'); ok('деньги можно отметить и без квитанции', req('status', code=x['code'])['state'] == 'paid', r)
    calls(); x = req('book', order(day=34)); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; sql('UPDATE booking SET hold=1 WHERE id=?', bid); y = req('book', order(day=34)); r = tap(f'g1:{bid}'); ok('старая кнопка не продаёт время второй раз', y.get('state') == 'hold' and 'вже зайняли' in r[0]['text'].replace('уже', 'вже') and req('status', code=x['code'])['refund'] == 'hand', r)
    x = req('book', order(day=35)); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; later(x['code'], 4000); r = tap('l:r'); ok('просроченная бронь видна по номеру', any(f'№{bid}' in k['text'] for v in r[0]['reply_markup']['inline_keyboard'] for k in v), r); tap(f'g1:{bid}'); ok('перевод по звонку подтверждает просроченную бронь', req('status', code=x['code'])['state'] == 'paid')
    x = req('book', order(day=36)); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; bot('/start ' + x['code'], 924, 'Гість'); req('drop', {'code': x['code']}); r = sendfile(924, **PHOTO); ok('квитанция после отмены доходит до администратора', any('скасованою бронню' in b.get('caption', '') for _, b in r) and any('скасовано' in b.get('text', '') for _, b in r), r)
    x = req('book', order(day=37)); bid = sql('SELECT id FROM booking WHERE code=?', x['code'])[0][0]; bot('/start ' + x['code'], 925, 'Гість'); sendfile(925, **PHOTO); r = tap(f'cx:{bid}'); ok('отмена на проверке спрашивает о деньгах', {f'c1:{bid}', f'c0:{bid}'} <= set(data(r[0])), r); r = tap(f'c1:{bid}'); ok('после отмены есть кнопка возврата', f'rb:{bid}' in data(r[0]), r); tap(f'rb:{bid}'); ok('сайт пишет, что предоплату вернули', req('status', code=x['code'])['refund'] == 'returned')
    calls(); r = []
    for k in range(4):
        z = req('book', order(day=38 + k, phone='0976666666')); r.append(z.get('error'))
        if 'code' in z: bot('/start ' + z['code'], 926, 'Гість'); sendfile(926, **PHOTO)
    ok('квитанциями нельзя занять больше трёх слотов', r == [None] * 3 + ['many'], r)
    # учебная оплата
    conf('test'); time.sleep(.1); calls(); x = req('book', order(day=23)); ok('учебный режим: своя страница оплаты', '?a=testpay' in x.get('pay', ''), x); page = lambda d=None: urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{P}/api/index.php?' + x['pay'].split('?')[1], d), timeout=9)
    ok('страница учебной оплаты открывается', 'Гроші не списуються' in page().read().decode())
    try: page(b'r=success')
    except urllib.error.HTTPError: pass
    ok('учебная оплата подтверждает бронь', req('status', code=x['code'])['state'] == 'paid'); conf('mono'); time.sleep(.1); ok('в боевом режиме учебной оплаты нет', req('testpay', i='test-1').get('http') == 404)
    L = D/'data/log.txt'; print('журнал:', [l for l in L.read_text().splitlines() if 'mono create' not in l and 'tg 77' not in l][:5] if L.exists() else 'пусто'); W = [l for l in (D/'err').read_text().splitlines() if re.search('PHP (Warn|Notice|Depr|Fatal|Parse)', l)]; ok('PHP без предупреждений', not W, W[:4])
finally: srv.terminate()
print('ИТОГ:', 'всё прошло' if not bad else f'{bad} провалов'); sys.exit(bool(bad))
