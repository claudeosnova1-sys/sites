<?php
// Брони: занятость, создание, оплата, перенос, отмена
// Состояния: hold ждёт оплаты, paid оплачена, request заявка без цены, offer цена названа и ждёт оплаты,
// check квитанция пришла, администратор проверяет перевод, phone записал администратор, block время закрыто, cancelled отменена, expired не оплачена вовремя, failed оплата не прошла
declare(strict_types=1);
const GRACE = 120; // запас, чтобы банк успел сообщить об оплате в последнюю минуту
const TAKEN = "(state IN ('paid','phone','block','check') OR (state IN ('hold','offer') AND hold+" . GRACE . '>?))';

function clash(int $bath, int $t0, int $t1, int $skip = 0): bool {
    $g = cfg('gap_min') * 60;
    return (bool)row('SELECT id FROM booking WHERE bath=? AND t0<? AND t1>? AND id<>? AND ' . TAKEN . ' LIMIT 1', [$bath, $t1 + $g, $t0 - $g, $skip, time()]);
}
function busy(int $bath, int $from, int $to): array {
    $g = cfg('gap_min') * 60; $o = [];
    foreach (q('SELECT t0,t1 FROM booking WHERE bath=? AND t0<? AND t1>? AND ' . TAKEN . ' ORDER BY t0', [$bath, $to, $from, time()]) as $r) $o[] = [$r['t0'] - $g, $r['t1'] + $g];
    return $o;
}
function get(int $id): ?array { return row('SELECT * FROM booking WHERE id=?', [$id]); }
function by(string $f, string $v): ?array { return row("SELECT * FROM booking WHERE $f=?", [$v]); }
function set(int $id, array $a): void { q('UPDATE booking SET ' . implode(',', array_map(fn($k) => "$k=?", array_keys($a))) . ' WHERE id=?', [...array_values($a), $id]); }
function add(array $a): array {
    $a += ['code' => bin2hex(random_bytes(12)), 'created' => time()];
    q('INSERT INTO booking(' . implode(',', array_keys($a)) . ') VALUES(' . implode(',', array_fill(0, count($a), '?')) . ')', array_values($a));
    return get((int)db()->lastInsertId());
}
function phone(string $p): string {
    $d = preg_replace('/\D+/', '', $p);
    if (preg_match('/^0\d{9}$/', $d)) $d = '38' . $d; elseif (preg_match('/^80\d{9}$/', $d)) $d = '3' . $d;
    if (!preg_match('/^380[3-9]\d{8}$/', $d) && (!preg_match('/^[1-9]\d{10,14}$/', $d) || str_starts_with($d, '380'))) throw new Refuse('phone');
    return '+' . $d;
}
function int_in($v, int $a, int $b, string $err): int { if ((!is_int($v) && !(is_string($v) && ctype_digit($v))) || $v < $a || $v > $b) throw new Refuse($err); return (int)$v; }
function extras($x): array {
    $o = []; if (!is_array($x)) return $o;
    foreach ($x as $i => $n) if (isset(PRICES[$i]) && is_int($n) && $n > 0) $o[(int)$i] = min(99, $n);
    ksort($o); return $o;
}
function hold_min(): int { return (int)cfg(cfg('pay') === 'iban' ? 'iban_hold_min' : 'hold_min'); }
/** Бронь с сайта. $tg: чат гостя, если он пришёл из Telegram */
function book(array $in, ?int $tg = null): array {
    $idem = preg_match('/^[\w-]{16,64}$/', (string)($in['key'] ?? '')) ? $in['key'] : throw new Refuse('form');
    if ($b = by('idem', $idem)) return $b; // повторное нажатие кнопки не создаёт вторую бронь
    $bath = int_in($in['bath'] ?? null, 0, count(BATHS) - 1, 'bath'); $hours = int_in($in['hours'] ?? null, 1, 24, 'hours'); $guests = int_in($in['guests'] ?? null, 1, 60, 'guests');
    $t0 = at((string)($in['day'] ?? ''), int_in($in['hour'] ?? null, 0, 23, 'time')); $t1 = $t0 + $hours * 3600; $ex = extras($in['extras'] ?? []);
    if (night($t0, $t1) && !in_array($bath, cfg('night_baths'), true)) throw new Refuse('time');
    if ($t0 < time() + cfg('lead_hours') * 3600) throw new Refuse('late');
    if ($t0 > time() + cfg('days_ahead') * 86400) throw new Refuse('far');
    $name = trim(preg_replace('/\s+/u', ' ', strip_tags((string)($in['name'] ?? '')))); if (mb_strlen($name) < 2 || mb_strlen($name) > 60) throw new Refuse('name');
    $phone = phone((string)($in['phone'] ?? '')); if (($in['agree'] ?? false) !== true) throw new Refuse('agree');
    $lang = in_array($in['lang'] ?? '', ['uk', 'ru', 'en'], true) ? $in['lang'] : 'uk';
    // без администратора в боте бронь никто не увидит: честнее попросить позвонить
    if (cfg('pay') !== 'test' && !row('SELECT chat FROM admin LIMIT 1')) throw new Refuse('closed');
    if (cfg('pay') === 'iban' && (!iban_ok() || !cfg('tg_name'))) { plog('iban: проверьте iban, iban_name и tg_name в настройках'); throw new Refuse('closed'); }
    $ask = $guests > BATHS[$bath]['max'] || night($t0, $t1); $req = $ask || cfg('pay') === 'off'; // $ask: цену называет администратор
    $total = price($bath, $t0, $hours, $ex); $pre = prepay($total);
    // гость видел другую сумму (сменился тариф): просим посмотреть ещё раз
    if (!$ask && isset($in['total']) && (int)$in['total'] !== $total) throw new Refuse('price');
    $b = locked(function () use ($idem, $bath, $t0, $t1, $guests, $ex, $total, $pre, $name, $phone, $lang, $tg, $req, $ask) {
        if ($b = by('idem', $idem)) return $b;
        if (clash($bath, $t0, $t1)) throw new Refuse('busy');
        if (row("SELECT COUNT(*) n FROM booking WHERE phone=? AND ((state='hold' AND hold>?) OR (state IN ('request','check') AND t0>?))", [$phone, time(), time()])['n'] >= 3) throw new Refuse('many');
        return add(['idem' => $idem, 'bath' => $bath, 't0' => $t0, 't1' => $t1, 'guests' => $guests, 'extras' => json_encode((object)$ex), 'total' => $ask ? 0 : $total, 'prepay' => $req ? 0 : $pre,
            'name' => $name, 'phone' => $phone, 'lang' => $lang, 'tg' => $tg, 'state' => $req ? 'request' : 'hold', 'hold' => $req ? 0 : time() + hold_min() * 60]);
    });
    if ($b['state'] === 'request') { tell_admins($b, 'request'); tell_guest($b, 'request'); return $b; }
    if (cfg('pay') === 'iban') { tell_guest($b, 'ask'); return $b; }
    if ($b['invoice']) return $b;
    try { [$i, $u] = invoice($b, cfg('hold_min') * 60); set((int)$b['id'], ['invoice' => $i, 'payurl' => $u]); }
    catch (Throwable $e) { set((int)$b['id'], ['state' => 'failed', 'idem' => null]); throw $e instanceof Refuse ? $e : new Refuse('pay'); }
    return get((int)$b['id']);
}
/** Сообщение об оплате: приходит от банка, иногда дважды и не по порядку */
function pay_event(string $invoice, string $status, string $mod, int $amount = 0): void {
    $say = locked(function () use ($invoice, $status, $mod, $amount) {
        $b = by('invoice', $invoice); if (!$b) return null; $id = (int)$b['id'];
        if ($b['paymod'] && strcmp($mod, $b['paymod']) < 0) return null; set($id, ['paymod' => $mod]); $open = in_array($b['state'], ['hold', 'offer'], true);
        if ($status === 'success') {
            if ($b['paid']) return null; // уже учтено
            $paid = intdiv($amount, 100); set($id, ['paid' => $paid]);
            $ok = $b['state'] !== 'cancelled' && $paid >= $b['prepay'] && !clash((int)$b['bath'], (int)$b['t0'], (int)$b['t1'], $id);
            if ($ok) { set($id, ['state' => 'paid', 'hold' => 0]); return ['paid', $id]; }
            set($id, ['state' => 'cancelled', 'refund' => 'wait']); return ['late', $id];
        }
        if ($status === 'processing' && $open) set($id, ['hold' => max((int)$b['hold'], time() + 300)]);
        if ($status === 'failure' && $open) { set($id, ['state' => 'failed', 'hold' => 0]); return ['failed', $id]; }
        if ($status === 'expired' && $open) set($id, ['state' => 'expired', 'hold' => 0]);
        if ($status === 'reversed' && $b['refund'] !== 'done') { // возврат сделали в кабинете банка: время свободно
            $was = $b['state']; set($id, ['refund' => 'done', 'state' => 'cancelled', 'hold' => 0]); return $was === 'cancelled' ? null : ['reversed', $id];
        }
        return null;
    });
    if (!$say) return; [$what, $id] = $say; $b = get($id);
    if ($what === 'late') { $r = refund($b); set($id, ['refund' => $r]); $b = get($id); }
    if ($what === 'paid') tell_admins($b, 'paid'); if ($what === 'late' || $what === 'reversed') tell_admins($b, $what);
    tell_guest($b, $what === 'reversed' ? 'cancelled' : $what);
}
/** Гость прислал квитанцию: время держится, пока администратор проверяет счёт. Опоздавшую тоже принимаем, если время свободно */
function receipt(int $chat, string $file): ?string {
    $r = locked(function () use ($chat, $file) {
        $b = row("SELECT * FROM booking WHERE tg=? AND prepay>0 AND paid=0 AND invoice IS NULL AND t1>? AND (state IN ('hold','offer','check') OR (state='expired' AND created>?) OR (state='cancelled' AND receipt IS NULL AND created>?)) ORDER BY CASE state WHEN 'check' THEN 1 WHEN 'expired' THEN 2 WHEN 'cancelled' THEN 3 ELSE 0 END, linked DESC, id DESC LIMIT 1", [$chat, time(), time() - 3 * 86400, time() - 3 * 86400]);
        if (!$b) return null; $id = (int)$b['id'];
        if ($b['state'] === 'cancelled') { set($id, ['receipt' => $file, 'refund' => 'hand']); return ['gone', $id]; } // скасував, але гроші вже пішли
        if (clash((int)$b['bath'], (int)$b['t0'], (int)$b['t1'], $id)) { set($id, ['state' => 'cancelled', 'hold' => 0, 'receipt' => $file, 'refund' => 'hand']); return ['late', $id]; }
        set($id, ['state' => 'check', 'hold' => time() + 1800, 'receipt' => $file]); return ['check', $id];
    });
    if (!$r) return null; [$what, $id] = $r; $b = get($id); tell_admins($b, ['late' => 'lateiban', 'gone' => 'gone', 'check' => 'check'][$what]); tell_guest($b, $what); return $what;
}
/** Администратор увидел перевод на счёте. Можно и без квитанции: гость мог позвонить */
function money(int $id, bool $came): array {
    $b = locked(function () use ($id, $came) {
        $b = get($id); if (!$b || $b['invoice'] || !in_array($b['state'], $came ? ['check', 'hold', 'offer', 'expired'] : ['check'], true) || !$b['prepay']) throw new Refuse('state');
        // бронь могла просрочиться, и время уже у другого гостя: деньги пришли, но второй раз час не продаём
        if ($came && clash((int)$b['bath'], (int)$b['t0'], (int)$b['t1'], $id)) { set($id, ['state' => 'cancelled', 'hold' => 0, 'paid' => (int)$b['prepay'], 'refund' => 'hand']); return get($id); }
        set($id, $came ? ['state' => 'paid', 'hold' => 0, 'paid' => (int)$b['prepay']] : ['state' => 'hold', 'hold' => time() + hold_min() * 60]); return get($id);
    });
    tell_guest($b, $b['state'] === 'cancelled' ? 'late' : ($came ? 'paid' : 'nomoney')); return $b;
}
function sync_pay(array $b): void { // если сообщение банка потерялось, спрашиваем сами
    if (!$b['invoice'] || $b['checked'] > time() - 5) return; set((int)$b['id'], ['checked' => time()]);
    $r = mono_status($b['invoice']); if ($r && ($r['status'] ?? '') !== 'created') pay_event($b['invoice'], (string)$r['status'], (string)($r['modifiedDate'] ?? ''), (int)($r['finalAmount'] ?? $r['amount'] ?? 0));
}
function cancel(int $id, bool $back): array {
    $b = locked(function () use ($id, $back) {
        $b = get($id); if (!$b || in_array($b['state'], ['cancelled', 'expired', 'failed'], true)) throw new Refuse('state');
        set($id, ['state' => 'cancelled', 'hold' => 0, 'refund' => $back && ($b['paid'] || $b['state'] === 'check') ? 'wait' : '']); return $b;
    });
    if ($b['invoice'] && !$b['paid']) mono_drop($b['invoice']);
    if ($back && ($b['paid'] || $b['state'] === 'check')) set($id, ['refund' => refund($b)]);
    $n = get($id); if ($b['state'] !== 'block') tell_guest($n, 'cancelled'); return $n;
}
function move(int $id, int $t0): array {
    $b = locked(function () use ($id, $t0) {
        $b = get($id); if (!$b || !in_array($b['state'], ['paid', 'phone', 'request'], true)) throw new Refuse('state'); $t1 = $t0 + $b['t1'] - $b['t0'];
        if ($t0 < time() - 3600 || clash((int)$b['bath'], $t0, $t1, $id)) throw new Refuse('busy');
        $n = ['t0' => $t0, 't1' => $t1, 'remind' => 0];
        // меняется только разница будни/выходные: согласованная вручную цена не слетает
        if ($b['total'] && !night((int)$b['t0'], (int)$b['t1']) && $b['guests'] <= BATHS[$b['bath']]['max']) { $k = BATHS[$b['bath']]; $r = fn($t) => $k[weekend($t) ? 'we' : 'wd']; $n['total'] = $b['total'] + ($r($t0) - $r((int)$b['t0'])) * intdiv($t1 - $t0, 3600); }
        set($id, $n); return get($id);
    });
    tell_guest($b, 'moved'); return $b;
}
/** Администратор назвал цену по заявке: время держится, гость получает ссылку на предоплату */
function offer(int $id, int $total): array {
    $sec = cfg('offer_hours') * 3600;
    $b = locked(function () use ($id, $total, $sec) {
        $b = get($id); if (!$b || $b['state'] !== 'request') throw new Refuse('state'); if (clash((int)$b['bath'], (int)$b['t0'], (int)$b['t1'], $id)) throw new Refuse('busy');
        if (cfg('pay') === 'off') { set($id, ['state' => 'phone', 'total' => $total]); return get($id); }
        set($id, ['state' => 'offer', 'total' => $total, 'prepay' => prepay($total), 'hold' => min((int)$b['t0'], time() + $sec)]); return get($id);
    });
    if ($b['state'] === 'phone') { tell_guest($b, 'paid'); return $b; }
    if (cfg('pay') === 'iban') { set($id, ['payurl' => cfg('site') . ($b['lang'] === 'uk' ? '/' : "/{$b['lang']}/") . '?booking=' . $b['code']]); $b = get($id); tell_guest($b, 'offer'); return $b; }
    try { [$i, $u] = invoice($b, max(300, (int)$b['hold'] - time())); set($id, ['invoice' => $i, 'payurl' => $u]); }
    catch (Throwable $e) { set($id, ['state' => 'request', 'hold' => 0, 'total' => 0, 'prepay' => 0]); throw new Refuse('pay'); }
    $b = get($id); tell_guest($b, 'offer'); return $b;
}
/** Раз в минуту: снять просроченные, напомнить, дослать сообщения, стереть старые данные */
function tick(bool $force = false): void {
    if (!$force && (int)kv('tick') > time() - 60) return; kv('tick', (string)time());
    foreach (q("SELECT * FROM booking WHERE state IN ('hold','offer') AND hold+" . GRACE . '<=?', [time()])->fetchAll() as $b) {
        if ($b['invoice']) { set((int)$b['id'], ['checked' => 0]); $b['checked'] = 0; sync_pay($b); }
        $done = locked(function () use ($b) { $n = get((int)$b['id']); if (!in_array($n['state'], ['hold', 'offer'], true) || $n['hold'] + GRACE > time()) return false; set((int)$n['id'], ['state' => 'expired', 'hold' => 0]); return true; });
        if ($done && $b['invoice']) mono_drop($b['invoice']);
        if ($done && $b['state'] === 'offer') tell_admins($b, 'expired'); if ($done && ($b['state'] === 'offer' || !$b['invoice'])) tell_guest($b, 'expired');
    }
    // квитанция ждёт полчаса: напоминаем администратору, потом раз в час, ночью без звука
    foreach (q("SELECT * FROM booking WHERE state='check' AND hold<=? AND t1>?", [time(), time()])->fetchAll() as $b) if (q("UPDATE booking SET hold=? WHERE id=? AND state='check' AND hold=?", [time() + 3600, $b['id'], $b['hold']])->rowCount()) tell_admins($b, 'nudge');
    $hs = cfg('remind_hours'); rsort($hs);
    foreach (q("SELECT * FROM booking WHERE state IN ('paid','phone') AND tg IS NOT NULL AND t0>? AND t0<?", [time(), time() + ($hs[0] ?? 0) * 3600])->fetchAll() as $b) {
        $due = null; foreach ($hs as $h) { $w = $b['t0'] - $h * 3600; if (time() >= $w && $b['created'] < $w && (!$b['remind'] || $h < $b['remind'])) $due = $h; }
        if ($due && q('UPDATE booking SET remind=? WHERE id=? AND remind=?', [$due, $b['id'], $b['remind']])->rowCount()) tell_guest($b, 'remind');
    }
    q("UPDATE booking SET name=NULL,phone=NULL,tg=NULL,idem=NULL,receipt=NULL WHERE name IS NOT NULL AND t1<?", [time() - cfg('keep_days') * 86400]);
    flush_out();
}
