<?php
// Telegram-бот: гость получает подтверждение и напоминание, администратор ведёт брони
declare(strict_types=1);
const MON = ['', 'січ', 'лют', 'бер', 'кві', 'тра', 'чер', 'лип', 'сер', 'вер', 'жов', 'лис', 'гру'];
const DOW = ['', 'пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'нд'];
const STATES = ['hold' => 'чекає оплати', 'paid' => 'передоплату внесено', 'check' => 'квитанція є, перевірте рахунок', 'request' => 'заявка, треба назвати ціну', 'offer' => 'ціну названо, чекає оплати', 'phone' => 'записав адміністратор', 'block' => 'час закрито', 'cancelled' => 'скасовано', 'expired' => 'не оплачено вчасно', 'failed' => 'оплата не пройшла'];
const SAY = [
    'uk' => ['gone' => 'Квитанцію отримали, але цю бронь уже скасовано. Адміністратор зв’яжеться з вами: перенесе передоплату на нову бронь або поверне її.', 'ask' => 'Щоб закріпити час, перекажіть передоплату за цими реквізитами і надішліть сюди квитанцію: фото, знімок екрана або PDF.', 'check' => 'Квитанцію отримали. Адміністратор перевірить переказ і підтвердить бронь тут. Час поки за вами.', 'nomoney' => 'Переказу поки не бачимо. Перевірте реквізити й надішліть квитанцію ще раз.', 'norec' => 'Не бачу броні, на яку чекаємо квитанцію. Відкрийте бота кнопкою зі сторінки оплати на сайті або подзвоніть: +38 097 232 70 80', 'fmt' => 'Надішліть, будь ласка, фото, знімок екрана або PDF.', 'sent' => 'Якщо ви вже переказали гроші, надішліть сюди квитанцію.', 'returned' => 'Передоплату повернули.', 'to' => 'Одержувач', 'cd' => 'ІПН', 'why' => 'Призначення', 'how' => 'Як сплатити', 'hello' => "Вітаємо в «Банях на Дніпрі»! Оберіть лазню, дату й час, а ми розтопимо піч.", 'open' => 'Забронювати', 'call' => 'Або подзвоніть: +38 097 232 70 80', 'linked' => 'Готово: підтвердження й нагадування прийдуть сюди.',
        'paid' => 'Лазня ваша! Чекаємо на вас.', 'request' => 'Заявку отримали. Адміністратор назве ціну і напише або зателефонує.', 'offer' => 'Ціну погоджено. Внесіть передоплату, щоб закріпити час.', 'moved' => 'Вашу бронь перенесено.', 'cancelled' => 'Бронь скасовано.', 'back' => 'Передоплату повертаємо на вашу картку.', 'known' => 'Заявку отримали. Адміністратор підтвердить час і напише або зателефонує.', 'from' => 'від ', 'fix' => 'Передоплату повернемо вручну: адміністратор зв’яжеться з вами.', 'expired' => 'Час на оплату минув, бронь знято. Можна обрати час знову.',
        'late' => 'Оплата надійшла запізно, цей час уже зайняли. Вибачте!', 'failed' => 'Оплата не пройшла, час знову вільний. Спробуйте ще раз.', 'remind' => 'Нагадуємо: скоро лазня!', 'pay' => 'Внести передоплату', 'route' => 'Маршрут',
        'gate' => 'Осокорський провулок, 18. Територія за воротами: коли під’їдете, подзвоніть +38 097 232 70 80, і ми відчинимо.', 'sum' => 'Разом', 'pre' => 'Передоплата', 'rest' => 'На місці', 'g' => 'гостей', 'h' => 'год', 'cur' => 'грн', 'bad' => 'Не знайшов такої броні.'],
    'ru' => ['gone' => 'Квитанцию получили, но эта бронь уже отменена. Администратор свяжется с вами: перенесёт предоплату на новую бронь или вернёт её.', 'ask' => 'Чтобы закрепить время, переведите предоплату по этим реквизитам и пришлите сюда квитанцию: фото, снимок экрана или PDF.', 'check' => 'Квитанцию получили. Администратор проверит перевод и подтвердит бронь здесь. Время пока за вами.', 'nomoney' => 'Перевода пока не видим. Проверьте реквизиты и пришлите квитанцию ещё раз.', 'norec' => 'Не вижу брони, по которой ждём квитанцию. Откройте бот кнопкой со страницы оплаты на сайте или позвоните: +38 097 232 70 80', 'fmt' => 'Пришлите, пожалуйста, фото, снимок экрана или PDF.', 'sent' => 'Если вы уже перевели деньги, пришлите сюда квитанцию.', 'returned' => 'Предоплату вернули.', 'to' => 'Получатель', 'cd' => 'ИНН', 'why' => 'Назначение', 'how' => 'Как оплатить', 'hello' => "Добро пожаловать в «Бани на Днепре»! Выберите баню, дату и время, а мы растопим печь.", 'open' => 'Забронировать', 'call' => 'Или позвоните: +38 097 232 70 80', 'linked' => 'Готово: подтверждение и напоминание придут сюда.',
        'paid' => 'Баня ваша! Ждём вас.', 'request' => 'Заявку получили. Администратор назовёт цену и напишет или позвонит.', 'offer' => 'Цена согласована. Внесите предоплату, чтобы закрепить время.', 'moved' => 'Вашу бронь перенесли.', 'cancelled' => 'Бронь отменена.', 'back' => 'Предоплату возвращаем на вашу карту.', 'known' => 'Заявку получили. Администратор подтвердит время и напишет или позвонит.', 'from' => 'от ', 'fix' => 'Предоплату вернём вручную: администратор свяжется с вами.', 'expired' => 'Время на оплату вышло, бронь снята. Можно выбрать время снова.',
        'late' => 'Оплата пришла слишком поздно, это время уже заняли. Простите!', 'failed' => 'Оплата не прошла, время снова свободно. Попробуйте ещё раз.', 'remind' => 'Напоминаем: скоро баня!', 'pay' => 'Внести предоплату', 'route' => 'Маршрут',
        'gate' => 'Осокорский переулок, 18. Территория за воротами: подъедете, позвоните +38 097 232 70 80, и мы откроем.', 'sum' => 'Всего', 'pre' => 'Предоплата', 'rest' => 'На месте', 'g' => 'гостей', 'h' => 'час.', 'cur' => 'грн', 'bad' => 'Не нашёл такой брони.'],
    'en' => ['gone' => 'We have your receipt, but this booking is already cancelled. The administrator will contact you to move the deposit to a new booking or return it.', 'ask' => 'To secure your time, transfer the deposit using these details and send the receipt here: a photo, a screenshot or a PDF.', 'check' => 'We have your receipt. The administrator will check the transfer and confirm the booking here. Your time is held meanwhile.', 'nomoney' => 'We do not see the transfer yet. Please check the details and send the receipt again.', 'norec' => 'I cannot find a booking that is waiting for a receipt. Open the bot from the payment page on the site or call: +38 097 232 70 80', 'fmt' => 'Please send a photo, a screenshot or a PDF.', 'sent' => 'If you have already made the transfer, send the receipt here.', 'returned' => 'Your deposit has been returned.', 'to' => 'Recipient', 'cd' => 'Tax ID', 'why' => 'Purpose', 'how' => 'How to pay', 'hello' => "Welcome to Bani na Dnipri! Choose a banya, a date and a time, and we will light the stove.", 'open' => 'Book', 'call' => 'Or call: +38 097 232 70 80', 'linked' => 'Done: your confirmation and reminder will come here.',
        'paid' => 'The banya is yours! See you soon.', 'request' => 'We have your request. The administrator will message or call you to tell you the price.', 'offer' => 'The price is agreed. Pay the deposit to secure your time.', 'moved' => 'Your booking has been moved.', 'cancelled' => 'Your booking is cancelled.', 'back' => 'Your deposit is on its way back to your card.', 'known' => 'We have your request. The administrator will confirm the time and message or call you.', 'from' => 'from ', 'fix' => 'We will return your deposit manually: the administrator will contact you.', 'expired' => 'The time to pay has run out and the booking was released. You can choose a time again.',
        'late' => 'The payment came too late and the time had already been taken. Sorry!', 'failed' => 'The payment did not go through and the time is free again. Please try once more.', 'remind' => 'A reminder: your banya is coming up!', 'pay' => 'Pay the deposit', 'route' => 'Directions',
        'gate' => '18 Osokorskyi Lane. The grounds are gated: when you arrive, call +38 097 232 70 80 and we will open the gate.', 'sum' => 'Total', 'pre' => 'Deposit', 'rest' => 'On site', 'g' => 'guests', 'h' => 'h', 'cur' => 'UAH', 'bad' => 'I could not find that booking.'],
];
const ROUTE = 'https://www.google.com/maps/dir/?api=1&destination=50.3992739,30.6000305';
function h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE); }
function tg(string $m, array $p): array { return cfg('tg_token') === '' ? [0, []] : http('POST', cfg('tg_api') . '/bot' . cfg('tg_token') . '/' . $m, $p, [], 8); }

/** Сообщения идут через очередь: сбой связи не теряет бронь */
function push(int $chat, string $text, array $kb = [], string $file = '', bool $quiet = false): void {
    if (cfg('tg_token') === '') return;
    $m = ['chat_id' => $chat, 'text' => $text, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]]; if ($quiet) $m['disable_notification'] = true; if ($kb) $m['reply_markup'] = ['inline_keyboard' => $kb];
    if ($file !== '') { [$k, $id] = explode(':', $file, 2); unset($m['text'], $m['link_preview_options']); $m += ['_m' => 'send' . ucfirst($k), $k => $id, 'caption' => $text]; } // квитанция едет к администратору той же карточкой
    q('INSERT INTO outbox(chat,body,due) VALUES(?,?,?)', [$chat, json_encode($m, JSON_UNESCAPED_UNICODE), time()]);
}
function flush_out(): void {
    foreach (q('SELECT * FROM outbox WHERE due<=? ORDER BY id LIMIT 30', [time()])->fetchAll() as $m) {
        // помечаем письмо своим, чтобы параллельный запрос не отправил его второй раз
        if (!q('UPDATE outbox SET tries=tries+1, due=? WHERE id=? AND tries=?', [time() + 60 * 2 ** (int)$m['tries'], $m['id'], $m['tries']])->rowCount()) continue;
        $p = json_decode($m['body'], true); $how = $p['_m'] ?? 'sendMessage'; unset($p['_m']); [$s, $r] = tg($how, $p);
        if ($s === 200 || $s === 400 || $s === 403 || $m['tries'] >= 7) { q('DELETE FROM outbox WHERE id=?', [$m['id']]); if ($s !== 200) plog("tg {$m['chat']} $s " . ($r['description'] ?? '')); }
    }
}
function when(array $b, string $l = 'uk'): string {
    $a = (int)$b['t0']; $z = (int)$b['t1'];
    return ($l === 'uk' ? DOW[(int)date('N', $a)] . ', ' : '') . date('d.m.Y, H:i', $a) . '–' . date('H:i', $z);
}
function card(array $b): string {
    $x = json_decode((string)$b['extras'], true) ?: []; $s = '<b>' . h(BATHS[$b['bath']]['n']['uk']) . "</b>" . ($b['state'] === 'block' ? '' : ", бронь №{$b['id']}") . "\n" . when($b) . "\n" . ($b['state'] === 'request' && $b['total'] ? 'заявка, підтвердіть час' : STATES[$b['state']]);
    if ($b['state'] === 'block') return $s;
    if ($b['name']) $s .= "\n\n" . h($b['name']) . ', ' . h($b['phone']); $s .= "\nГостей: " . $b['guests'];
    foreach ($x as $i => $n) $s .= "\n" . SERVICES[$i] . ' × ' . $n;
    if ($b['total']) $s .= "\n\nРазом: " . (isset($x[5]) ? 'від ' : '') . "{$b['total']} грн" . ($b['paid'] ? "\nПередоплата: {$b['paid']} грн\nНа місці: " . max(0, $b['total'] - $b['paid']) . ' грн' : ($b['prepay'] ? "\nПередоплата до сплати: {$b['prepay']} грн" : ''));
    if ($b['guests'] > BATHS[$b['bath']]['max']) $s .= "\nГостей більше, ніж розрахована лазня (" . BATHS[$b['bath']]['max'] . ')';
    if ($b['refund']) $s .= "\nПовернення: " . ['done' => 'зроблено', 'wait' => 'банк обробляє', 'fail' => 'НЕ ВДАЛОСЯ, зробіть вручну в кабінеті mono', 'hand' => 'перевірте рахунок і поверніть переказом вручну'][$b['refund']];
    return $s;
}
function keys(array $b): array {
    $i = $b['id']; $r = [];
    if ($b['state'] === 'request') $r[] = $b['total'] ? [['text' => 'Підтвердити', 'callback_data' => "ok:$i"], ['text' => 'Інша ціна', 'callback_data' => "pr:$i"]] : [['text' => 'Назвати ціну', 'callback_data' => "pr:$i"]];
    if ($b['state'] === 'check') $r[] = [['text' => 'Гроші прийшли', 'callback_data' => "g1:$i"], ['text' => 'Не прийшли', 'callback_data' => "g0:$i"]];
    if (in_array($b['state'], ['hold', 'offer', 'expired'], true) && $b['prepay'] && !$b['invoice']) $r[] = [['text' => 'Гроші прийшли', 'callback_data' => "g1:$i"]];
    if ($b['receipt']) $r[] = [['text' => 'Показати квитанцію', 'callback_data' => "rc:$i"]]; if ($b['refund'] === 'hand') $r[] = [['text' => 'Гроші повернуто', 'callback_data' => "rb:$i"]];
    if ($b['state'] === 'offer') $r[] = [['text' => 'Посилання для гостя', 'callback_data' => "ln:$i"]];
    if (in_array($b['state'], ['paid', 'phone', 'request'], true)) $r[] = [['text' => 'Перенести', 'callback_data' => "w:m$i"], ['text' => 'Скасувати', 'callback_data' => "cx:$i"]];
    elseif (in_array($b['state'], ['hold', 'offer', 'check'], true)) $r[] = [['text' => 'Скасувати', 'callback_data' => "cx:$i"]];
    elseif ($b['state'] === 'block') $r[] = [['text' => 'Відкрити час', 'callback_data' => "c0:$i"]];
    $r[] = [['text' => 'Закрити час', 'callback_data' => 'w:b'], ['text' => 'Меню', 'callback_data' => 'menu']]; return $r;
}
function tell_admins(array $b, string $what): void {
    $t = ['paid' => 'Нова бронь', 'request' => 'Нова заявка', 'check' => 'Квитанція від гостя. Перевірте, чи прийшли гроші на рахунок', 'nudge' => 'Гість досі чекає: чи прийшли гроші?', 'gone' => 'Квитанція за скасованою бронню. Поверніть гроші або запишіть гостя на інший час', 'lateiban' => 'Квитанція прийшла, коли час уже зайняли. Поверніть гроші гостю', 'late' => 'Оплата прийшла, коли час уже зайняли. Повертаємо гроші', 'expired' => 'Гість не вніс передоплату за заявкою', 'reversed' => 'Гроші повернуто в кабінеті банку, бронь знято'][$what];
    foreach (q('SELECT chat FROM admin')->fetchAll() as $a) push((int)$a['chat'], "<b>$t</b>\n\n" . card($b), keys($b), in_array($what, ['check', 'nudge', 'lateiban', 'gone'], true) ? (string)$b['receipt'] : '', $what === 'nudge' && (int)date('G') < 8);
}
/** Реквизиты текстом: сумма, IBAN и назначение копируются касанием */
function bill_text(array $b, array $s): string {
    $p = bill($b); return "\n\n{$s['pre']}: <code>{$p['sum']}</code> {$s['cur']}\nIBAN: <code>{$p['iban']}</code>\n{$s['to']}: <code>" . h($p['name']) . '</code>' . ($p['code'] !== '' ? "\n{$s['cd']}: <code>" . h($p['code']) . '</code>' : '') . "\n{$s['why']}: <code>" . h($p['text']) . '</code>';
}
function tell_guest(array $b, string $what): void {
    if (!$b['tg']) return; $l = $b['lang']; $s = SAY[$l]; $f = isset(json_decode((string)$b['extras'], true)[5]) ? $s['from'] : ''; $t = '<b>' . $s[$what === 'request' && $b['total'] ? 'known' : $what] . "</b>\n\n" . h(BATHS[$b['bath']]['n'][$l]) . "\n" . when($b, $l) . ", {$s['g']}: {$b['guests']}"; $kb = [];
    if ($b['total'] && in_array($what, ['paid', 'offer', 'moved', 'remind', 'request'], true)) {
        $t .= "\n\n{$s['sum']}: $f{$b['total']} {$s['cur']}"; $p = $b['paid'] ?: ($what === 'offer' ? $b['prepay'] : 0); if ($p) $t .= "\n{$s['pre']}: $p {$s['cur']}\n{$s['rest']}: $f" . max(0, $b['total'] - $p) . " {$s['cur']}";
    }
    if (in_array($what, ['paid', 'moved', 'remind'], true) && $b['state'] !== 'request') { $t .= "\n\n" . $s['gate']; $kb[] = [['text' => $s['route'], 'url' => ROUTE]]; }
    if (in_array($what, ['cancelled', 'late'], true) && $b['refund']) $t .= "\n" . $s[in_array($b['refund'], ['fail', 'hand'], true) ? 'fix' : 'back'];
    if (in_array($what, ['ask', 'offer', 'nomoney'], true) && !$b['invoice']) { $t .= bill_text($b, $s) . ($what === 'offer' ? "\n\n" . $s['ask'] : ''); $kb[] = [['text' => $s['how'], 'url' => cfg('site') . ($l === 'uk' ? '/' : "/$l/") . 'oplata/']]; }
    if ($what === 'expired' && !$b['invoice']) $t .= "\n\n" . $s['sent'];
    if ($what === 'offer' && $b['invoice']) $kb[] = [['text' => $s['pay'], 'url' => $b['payurl']]];
    push((int)$b['tg'], $t, $kb);
}
/** Данные гостя из Telegram проверяются подписью бота: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app */
function tg_user(string $init): ?int {
    if ($init === '' || cfg('tg_token') === '') return null; parse_str($init, $d); $hash = $d['hash'] ?? ''; unset($d['hash']); if (!is_string($hash)) return null; ksort($d);
    $s = implode("\n", array_map(fn($k, $v) => "$k=" . (is_string($v) ? $v : ''), array_keys($d), $d)); $k = hash_hmac('sha256', cfg('tg_token'), 'WebAppData', true);
    if (!hash_equals(hash_hmac('sha256', $s, $k), $hash) || (int)($d['auth_date'] ?? 0) < time() - 86400) return null;
    $id = json_decode((string)($d['user'] ?? ''), true)['id'] ?? null; return is_int($id) ? $id : null;
}
function tg_secret(): string { return substr(hash_hmac('sha256', 'tg-hook', cfg('secret')), 0, 48); }

const MENU = [[['text' => 'Сьогодні', 'callback_data' => 'l:0'], ['text' => 'Завтра', 'callback_data' => 'l:1'], ['text' => 'Тиждень', 'callback_data' => 'l:7']], [['text' => 'Усі майбутні', 'callback_data' => 'l:a'], ['text' => 'Заявки й оплати', 'callback_data' => 'l:r']], [['text' => 'Записати гостя', 'callback_data' => 'w:a'], ['text' => 'Закрити час', 'callback_data' => 'w:b']], [['text' => 'Адміністратори', 'callback_data' => 'al']]];
function tg_update(array $u): void {
    $m = $u['message'] ?? null; $c = $u['callback_query'] ?? null; $chat = $m['chat']['id'] ?? $c['message']['chat']['id'] ?? null;
    if (!is_int($chat) || (($m['chat']['type'] ?? $c['message']['chat']['type'] ?? 'private') !== 'private')) return;
    $adm = row('SELECT * FROM admin WHERE chat=?', [$chat]); $lc = substr((string)($m['from']['language_code'] ?? 'uk'), 0, 2); $l = isset(SAY[$lc]) ? $lc : ($lc === 'be' ? 'ru' : 'en');
    if ($c) {
        tg('answerCallbackQuery', ['callback_query_id' => $c['id']]); if (!$adm) return;
        try { [$t, $kb] = act($chat, (string)($c['data'] ?? '')); }
        catch (Refuse $e) { [$t, $kb] = [['busy' => 'Цей час уже зайнятий. Оберіть інший.', 'state' => 'З цією бронню вже щось зробили раніше. Відкрийте її зі списку.', 'pay' => 'Не вдалося створити рахунок у mono. Спробуйте ще раз за хвилину.', 'time' => 'Такого часу не існує.'][$e->getMessage()] ?? 'Не вийшло. Спробуйте ще раз.', MENU]; }
        if (isset($c['message']['photo']) || isset($c['message']['document'])) { // под квитанцией меняем только кнопки, саму её не трогаем
            if (preg_match('/^(g[01]|c[01]):/', (string)($c['data'] ?? ''))) tg('editMessageReplyMarkup', ['chat_id' => $chat, 'message_id' => $c['message']['message_id'], 'reply_markup' => ['inline_keyboard' => []]]);
            if ($t !== '') push($chat, $t, $kb); return;
        }
        if ($t === '') return;
        $p = ['chat_id' => $chat, 'message_id' => $c['message']['message_id'], 'text' => $t, 'parse_mode' => 'HTML', 'reply_markup' => ['inline_keyboard' => $kb]];
        [$s] = tg('editMessageText', $p); if ($s !== 200) push($chat, $t, $kb); return;
    }
    $file = !empty($m['photo']) ? 'photo:' . (end($m['photo'])['file_id'] ?? '') : (isset($m['document']) ? 'document:' . ($m['document']['file_id'] ?? '') : '');
    if ($file !== '') {
        $w = row('SELECT lang FROM booking WHERE tg=? ORDER BY linked DESC, id DESC LIMIT 1', [$chat])['lang'] ?? $l;
        if (isset($m['document']) && !preg_match('~^(image/|application/pdf$)~', (string)($m['document']['mime_type'] ?? ''))) { push($chat, SAY[$w]['fmt']); return; }
        if (strlen($file) > 250 || !allow("rc$chat", 12, 3600) || !receipt($chat, $file)) push($chat, SAY[$w]['norec']); return;
    }
    $t = trim((string)($m['text'] ?? '')); if ($t === '') return;
    if (preg_match('~^/admin\s+(\S+)$~', $t, $x)) {
        if (!allow("adm$chat", 5, 3600)) return; if (strlen(cfg('admin_code')) < 8 || !hash_equals(cfg('admin_code'), $x[1])) { push($chat, 'Пароль не підходить.'); return; }
        if (!$adm) q('INSERT INTO admin(chat,name) VALUES(?,?)', [$chat, mb_substr((string)($m['from']['first_name'] ?? ''), 0, 80)]); tg('deleteMessage', ['chat_id' => $chat, 'message_id' => $m['message_id']]);
        push($chat, 'Ви адміністратор. Нові броні й заявки приходитимуть сюди.', MENU); return;
    }
    if ($adm && $t === '/stop') { q('DELETE FROM admin WHERE chat=?', [$chat]); push($chat, 'Більше не надсилаю вам броні.'); return; }
    if (preg_match('~^/start\s+([0-9a-f]{24})$~', $t, $x)) {
        $b = by('code', $x[1]); if (!$b) { push($chat, SAY[$l]['bad']); return; }
        if ($b['tg'] && (int)$b['tg'] !== $chat) { push($chat, SAY[$l]['bad']); return; } set((int)$b['id'], ['tg' => $chat, 'linked' => time()]); $b['tg'] = $chat;
        if ($b['state'] === 'hold' && !$b['invoice']) { tell_guest($b, 'ask'); return; } if ($b['state'] === 'check') { tell_guest($b, 'check'); return; }
        push($chat, SAY[$b['lang']]['linked']); if ($b['state'] === 'expired' && !$b['invoice']) { tell_guest($b, 'expired'); return; }
        if (in_array($b['state'], ['paid', 'phone'], true)) tell_guest($b, 'paid'); elseif ($b['state'] === 'request') tell_guest($b, 'request'); elseif ($b['state'] === 'offer') tell_guest($b, 'offer'); return;
    }
    if ($adm && $adm['wait'] && $t[0] !== '/') { answer($chat, (string)$adm['wait'], $t); return; }
    if ($adm && $t !== '/site') { waitfor($chat, null); push($chat, 'Що робимо?', MENU); return; }
    push($chat, SAY[$l]['hello'] . "\n\n" . SAY[$l]['call'], [[['text' => SAY[$l]['open'], 'web_app' => ['url' => cfg('site') . ($l === 'uk' ? '/' : "/$l/") . '?tg=1']]]]);
}
function waitfor(int $chat, ?string $w): void { q('UPDATE admin SET wait=? WHERE chat=?', [$w, $chat]); }
/** Кнопки администратора; возвращает новый текст и кнопки */
function act(int $chat, string $d): array {
    waitfor($chat, null); [$k, $v] = explode(':', $d . ':', 2); $v = rtrim($v, ':'); $id = (int)$v;
    if ($k === 'l') return listing($v);
    if ($k === 'ar') { q('DELETE FROM admin WHERE chat=?', [$id]); $k = 'al'; }
    if ($k === 'al') {
        $r = array_map(fn($a) => [['text' => 'Прибрати: ' . ($a['name'] ?: $a['chat']) . ((int)$a['chat'] === $chat ? ' (це ви)' : ''), 'callback_data' => 'ar:' . $a['chat']]], q('SELECT * FROM admin ORDER BY name')->fetchAll());
        return ["Хто отримує броні. Коли прибираєте людину, змініть і пароль admin_code у налаштуваннях: інакше вона під’єднається знову.", [...$r, [['text' => 'Меню', 'callback_data' => 'menu']]]];
    }
    if ($k === 'o') { $b = get($id); return $b ? [card($b), keys($b)] : ['Не знайшов.', MENU]; }
    if ($k === 'ln') { $b = get($id); return $b && $b['payurl'] && $b['state'] === 'offer' ? ["Перешліть гостю:\n" . h($b['payurl']), [[['text' => 'Назад', 'callback_data' => "o:$id"]]]] : ['Посилання вже не діє.', MENU]; }
    if ($k === 'cx') {
        $b = get($id); if (!$b) return ['Не знайшов.', MENU]; $r = [];
        if ($b['paid']) { $r[] = [['text' => 'Скасувати і повернути ' . $b['paid'] . ' грн', 'callback_data' => "c1:$id"]]; $r[] = [['text' => 'Скасувати без повернення', 'callback_data' => "c0:$id"]]; } elseif ($b['state'] === 'check') { $r[] = [['text' => 'Гроші прийшли: скасувати й повернути', 'callback_data' => "c1:$id"]]; $r[] = [['text' => 'Грошей не було: скасувати', 'callback_data' => "c0:$id"]]; } else $r[] = [['text' => 'Так, скасувати', 'callback_data' => "c0:$id"]];
        $r[] = [['text' => 'Не скасовувати', 'callback_data' => "o:$id"]]; return ["Скасувати бронь?\n\n" . card($b), $r];
    }
    if ($k === 'c0' || $k === 'c1') { $b = cancel($id, $k === 'c1'); return [$b['state'] === 'cancelled' && !$b['name'] ? "Час знову відкрито.\n\n" . card($b) : card($b), $b['refund'] === 'hand' ? keys($b) : MENU]; }
    if ($k === 'ok') { $b = get($id); if (!$b || $b['state'] !== 'request' || !$b['total']) throw new Refuse('state'); $b = offer($id, (int)$b['total']); return ['<b>Підтверджено.</b> ' . ($b['tg'] ? 'Гість отримав повідомлення.' : 'Зателефонуйте гостю.') . "\n\n" . card($b), keys($b)]; }
    if ($k === 'g1') { $b = money($id, true); if ($b['state'] === 'cancelled') return ["<b>Цей час уже зайняли інші гості.</b> Поверніть гроші або запишіть гостя на інший час.\n\n" . card($b), keys($b)]; return ['<b>Бронь підтверджено.</b> ' . ($b['tg'] ? 'Гість отримав повідомлення.' : 'Зателефонуйте гостю.') . "\n\n" . card($b), keys($b)]; }
    if ($k === 'g0') { $b = money($id, false); return ['<b>Гроші не прийшли.</b> ' . ($b['tg'] ? 'Попросили гостя перевірити переказ.' : 'Зателефонуйте гостю.') . ' Час тримаємо ще ' . hold_min() . " хв.\n\n" . card($b), keys($b)]; }
    if ($k === 'rc') { $b = get($id); if (!$b || !$b['receipt']) throw new Refuse('state'); push($chat, card($b), keys(['receipt' => null] + $b), $b['receipt']); return ['', []]; }
    if ($k === 'rb') { $b = get($id); if (!$b || $b['refund'] !== 'hand') throw new Refuse('state'); set($id, ['refund' => 'done']); $b = get($id); tell_guest($b, 'returned'); return [card($b), MENU]; }
    if ($k === 'pr') { $b = get($id); if (!$b || $b['state'] !== 'request') throw new Refuse('state'); waitfor($chat, "pr:$id"); return [card($b) . "\n\n<b>Напишіть ціну за все числом, у гривнях.</b>", [[['text' => 'Назад', 'callback_data' => "o:$id"]]]]; }
    if ($k === 'w') return wizard($chat, $v === '' ? [] : explode('.', $v));
    return ['Що робимо?', MENU];
}
function listing(string $v): array {
    if ($v === 'r') $r = q("SELECT * FROM booking WHERE t1>? AND (state IN ('request','offer','check') OR (state IN ('hold','expired') AND prepay>0 AND invoice IS NULL AND created>?)) ORDER BY id DESC LIMIT 40", [time(), time() - 3 * 86400])->fetchAll();
    elseif ($v === 'a') $r = q("SELECT * FROM booking WHERE state IN ('paid','phone','block','hold','offer','check') AND t1>? ORDER BY t0,bath LIMIT 90", [time()])->fetchAll();
    else { $a = strtotime('today' . ($v === '1' ? ' +1 day' : '')); $z = strtotime(date('Y-m-d', $a) . ($v === '7' ? ' +7 days' : ' +1 day'));
        $r = q("SELECT * FROM booking WHERE state IN ('paid','phone','block','hold','offer','check') AND t0<? AND t1>? ORDER BY t0,bath LIMIT 60", [$z, $a])->fetchAll(); }
    $kb = array_map(fn($b) => [['text' => date('d.m H:i', (int)$b['t0']) . '–' . date('H:i', (int)$b['t1']) . ' ' . BATHS[$b['bath']]['n']['uk'] . ', ' . ($b['name'] ? $b['name'] . ' №' . $b['id'] : 'закрито'), 'callback_data' => 'o:' . $b['id']]], $r);
    return [['0' => 'Сьогодні', '1' => 'Завтра', '7' => 'Найближчі 7 днів', 'r' => 'Заявки й оплати', 'a' => 'Усі майбутні' . (count($r) === 90 ? ', показано перші' : '')][$v] . ': ' . (count($r) ?: 'нічого немає'), [...$kb, [['text' => 'Меню', 'callback_data' => 'menu']]]];
}
/** Пошаговый выбор: что.баня.день.час.часов. Шаг хранится прямо в кнопке. a записать гостя, b закрыть время, mID перенести */
function wizard(int $chat, array $w): array {
    $do = $w[0] ?? ''; $mv = null; if (!preg_match('/^(a|b|m\d+)$/', $do)) return ['Що робимо?', MENU];
    if ($do[0] === 'm') { $mv = get((int)substr($do, 1)); if (!$mv) return ['Не знайшов.', MENU]; $w = [$do, (string)$mv['bath'], ...array_slice($w, 1)]; }
    $go = fn(...$x) => 'w:' . implode('.', $mv ? [$do, ...array_slice($x, 1)] : [$do, ...$x]); $grid = fn($a, $n) => array_chunk($a, $n); $end = [[['text' => 'Меню', 'callback_data' => 'menu']]];
    $head = ['a' => 'Записати гостя', 'b' => 'Закрити час', 'm' => 'Перенести бронь'][$do[0]];
    if (!isset($w[1])) return ["$head. Яка лазня?", [...$grid(array_map(fn($i) => ['text' => BATHS[$i]['n']['uk'], 'callback_data' => $go($i)], array_keys(BATHS)), 2), ...$end]];
    $bath = int_in($w[1], 0, count(BATHS) - 1, 'bath'); $head .= ': ' . BATHS[$bath]['n']['uk'];
    $off = isset($w[2]) && preg_match('/^p(\d{1,3})$/', $w[2], $pg) ? (int)$pg[1] : null; $max = max(28, cfg('days_ahead') + 1);
    if (!isset($w[2]) || $off !== null) { $off = min((int)$off, $max - 1); $r = []; for ($i = $off; $i < min($off + 28, $max); $i++) { $t = strtotime("today +$i day"); $r[] = ['text' => DOW[(int)date('N', $t)] . ' ' . date('j', $t) . ' ' . MON[(int)date('n', $t)], 'callback_data' => $go($bath, date('ymd', $t))]; } $nav = []; if ($off) $nav[] = ['text' => '‹ Раніше', 'callback_data' => $go($bath, 'p' . max(0, $off - 28))]; if ($off + 28 < $max) $nav[] = ['text' => 'Пізніше ›', 'callback_data' => $go($bath, 'p' . ($off + 28))]; return ["$head. Який день?", [...$grid($r, 4), ...($nav ? [$nav] : []), ...$end]]; }
    if (!preg_match('/^\d{6}$/', $w[2])) throw new Refuse('time'); $day = '20' . substr($w[2], 0, 2) . '-' . substr($w[2], 2, 2) . '-' . substr($w[2], 4, 2); $head .= ', ' . date('d.m', at($day, 12)); $len = $mv ? $mv['t1'] - $mv['t0'] : 3600; $skip = $mv ? (int)$mv['id'] : 0;
    if (!isset($w[3])) { $r = []; for ($i = 0; $i < 24; $i++) { try { $t = at($day, $i); } catch (Refuse $e) { continue; } if ($t < time() - 3600 || clash($bath, $t, $t + $len, $skip)) continue; $r[] = ['text' => sprintf('%02d:00', $i), 'callback_data' => $go($bath, $w[2], $i)]; }
        return [$r ? "$head. З котрої години?" : "$head. Цього дня вільного часу немає.", [...$grid($r, 6), [['text' => 'Інший день', 'callback_data' => $go($bath)]], ...$end]]; }
    $t0 = at($day, int_in($w[3], 0, 23, 'time'));
    if ($mv) { $o = (int)$mv['total']; $b = move((int)$mv['id'], $t0); return ['<b>Перенесено.</b> ' . ($b['tg'] ? 'Гостю написали.' : 'Зателефонуйте гостю.') . ($o !== (int)$b['total'] ? " Ціна змінилася: було $o грн." : '') . "\n\n" . card($b), keys($b)]; }
    if (!isset($w[4])) { $r = []; for ($i = 1; $i <= 24 && !clash($bath, $t0, $t0 + $i * 3600); $i++) $r[] = ['text' => "$i год", 'callback_data' => $go($bath, $w[2], $w[3], $i)]; if (!$r) throw new Refuse('busy'); return ["$head з " . date('H:i', $t0) . '. На скільки годин?', [...$grid($r, 6), ...$end]]; }
    $n = int_in($w[4], 1, 24, 'hours');
    if ($do === 'b') return ["<b>Час закрито.</b>\n\n" . card($b = manual('block', $bath, $t0, $n)), keys($b)];
    waitfor($chat, "ad:$bath.$t0.$n"); return ["$head, " . date('H:i', $t0) . ", $n год.\n\n<b>Напишіть ім’я, телефон і кількість гостей одним повідомленням.</b>\nНаприклад: Олена 0971234567 4", $end];
}
function manual(string $state, int $bath, int $t0, int $n, array $a = []): array {
    return locked(function () use ($state, $bath, $t0, $n, $a) { if (clash($bath, $t0, $t0 + $n * 3600)) throw new Refuse('busy'); return add($a + ['bath' => $bath, 't0' => $t0, 't1' => $t0 + $n * 3600, 'state' => $state]); });
}
/** Ответ администратора текстом: цена заявки или данные гостя */
function answer(int $chat, string $w, string $t): void {
    try {
        [$k, $v] = explode(':', $w, 2);
        if ($k === 'pr') {
            $n = (int)preg_replace('/\D+/', '', $t); if ($n < 100 || $n > 500000) { push($chat, 'Напишіть лише число, наприклад 9000.'); return; }
            $b = offer((int)$v, $n); waitfor($chat, null); push($chat, '<b>Ціну названо.</b> ' . ($b['tg'] ? 'Гість отримав повідомлення.' : ($b['payurl'] ? "Перешліть гостю посилання на передоплату:\n" . h($b['payurl']) : 'Зателефонуйте гостю.')) . "\n\n" . card($b), keys($b)); return;
        }
        [$bath, $t0, $n] = array_map('intval', explode('.', $v));
        if (!preg_match('/^(.*?)[,;]?\s*(\+?\d[\d\s()\-]{8,17}\d)\s*[,;]?\s*(\d{1,2})?\D*$/u', $t, $x)) { push($chat, 'Не бачу телефону. Напишіть так: Олена 0971234567 4'); return; }
        // «0971234567 4»: последняя цифра через пробел это гости, а не часть номера
        $num = $x[2]; $g = $x[3] ?? ''; if ($g === '' && preg_match('/^(.*\d)\s+(\d{1,2})$/', $num, $y)) { $p = preg_replace('/\D/', '', $num); $f = preg_replace('/\D/', '', $y[1]); if (in_array(strlen($f), [10, 12], true) && strlen($p) > strlen($f)) { $num = $y[1]; $g = $y[2]; } }
        $b = manual('phone', $bath, $t0, $n, ['name' => mb_substr(trim($x[1], " ,;") ?: 'Гість', 0, 60), 'phone' => phone($num), 'guests' => max(1, (int)$g), 'total' => night($t0, $t0 + $n * 3600) ? 0 : price($bath, $t0, $n, [])]);
        waitfor($chat, null); push($chat, "<b>Записано.</b>\n\n" . card($b), keys($b));
    } catch (Refuse $e) { push($chat, ['phone' => 'Телефон не схожий на справжній. Напишіть так: Олена 0971234567 4', 'busy' => 'Цей час щойно зайняли. Оберіть інший.', 'pay' => 'Не вдалося створити рахунок у mono. Напишіть ціну ще раз за хвилину.'][$e->getMessage()] ?? 'З цією заявкою вже щось зробили раніше.', $e->getMessage() === 'phone' ? [] : MENU); }
}
