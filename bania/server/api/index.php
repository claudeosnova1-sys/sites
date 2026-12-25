<?php
// Вход: /api/?a=busy | info | book | status | drop | mono | tg | cron | setup | testpay
declare(strict_types=1);
foreach (['core', 'mono', 'tg', 'booking'] as $f) require __DIR__ . "/lib/$f.php";
header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff');
function out(array $x, int $s = 200): void { http_response_code($s); echo json_encode($x, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); }
function view(array $b): array {
    $o = ['code' => $b['code'], 'state' => $b['state'], 'bath' => (int)$b['bath'], 't0' => (int)$b['t0'], 'hours' => intdiv($b['t1'] - $b['t0'], 3600), 'day' => date('Y-m-d', (int)$b['t0']), 'hour' => (int)date('G', (int)$b['t0']),
        'guests' => (int)$b['guests'], 'from' => isset(json_decode((string)$b['extras'], true)[5]), 'total' => (int)$b['total'], 'prepay' => (int)($b['paid'] ?: $b['prepay']), 'hold' => (int)$b['hold'], 'left' => max(0, $b['hold'] - time()), 'refund' => $b['refund'] === 'done' && !$b['invoice'] ? 'returned' : $b['refund']];
    if (in_array($b['state'], ['hold', 'offer'], true)) $o['pay'] = $b['payurl']; if (!$b['invoice'] && $b['prepay'] && in_array($b['state'], ['hold', 'offer', 'check'], true) && cfg('pay') === 'iban') $o['iban'] = bill($b); if (cfg('tg_name')) $o['tg'] = 'https://t.me/' . cfg('tg_name') . '?start=' . $b['code']; return $o;
}
$a = is_string($_GET['a'] ?? null) ? $_GET['a'] : ''; $post = $_SERVER['REQUEST_METHOD'] === 'POST'; $raw = $post ? (string)file_get_contents('php://input', false, null, 0, 65536) : ''; $ip = $_SERVER['REMOTE_ADDR'] ?? '';
$cron = is_string($_GET['key'] ?? null) && strlen(cfg('cron_key')) >= 16 && hash_equals(cfg('cron_key'), $_GET['key']);
try {
    if ($a === 'busy') { // занятое время на 1–35 дней
        $bath = int_in($_GET['bath'] ?? null, 0, count(BATHS) - 1, 'bath'); $from = at((string)($_GET['from'] ?? ''), 0); $n = int_in($_GET['days'] ?? 1, 1, 35, 'days');
        out(['busy' => busy($bath, $from, $from + $n * 86400 + 90000), 'now' => time(), 'rules' => ['percent' => cfg('prepay_percent'), 'hold' => hold_min(), 'lead' => cfg('lead_hours'), 'ahead' => cfg('days_ahead'), 'night' => cfg('night'), 'nights' => cfg('night_baths'), 'holidays' => cfg('holidays'), 'pay' => cfg('pay')]]);
    } elseif ($a === 'info') { out(['tg' => cfg('tg_name') ? 'https://t.me/' . cfg('tg_name') : '', 'pay' => cfg('pay')]);
    } elseif ($a === 'book' && $post) {
        if (!allow("book$ip", 15, 3600)) throw new Refuse('many'); $in = json_decode($raw, true); if (!is_array($in)) throw new Refuse('form');
        out(view(book($in, tg_user((string)($in['tg'] ?? '')))));
    } elseif ($a === 'status') {
        $b = by('code', (string)($_GET['code'] ?? '')); if (!$b) throw new Refuse('none'); if (in_array($b['state'], ['hold', 'offer'], true)) { sync_pay($b); $b = get((int)$b['id']); } out(view($b));
    } elseif ($a === 'drop' && $post) { // гость передумал до оплаты: время свободно сразу
        $b = by('code', (string)(json_decode($raw, true)['code'] ?? '')); if (!$b) throw new Refuse('none');
        if ($b['state'] === 'hold') { sync_pay($b); $b = get((int)$b['id']); } if ($b['state'] === 'hold') $b = cancel((int)$b['id'], true); out(view($b));
    } elseif ($a === 'mono' && $post) {
        if (!mono_signed($raw, (string)($_SERVER['HTTP_X_SIGN'] ?? ''))) { out(['error' => 'sign'], 403); exit; }
        $r = json_decode($raw, true); if (is_string($r['invoiceId'] ?? null)) pay_event($r['invoiceId'], (string)($r['status'] ?? ''), (string)($r['modifiedDate'] ?? ''), (int)($r['finalAmount'] ?? $r['amount'] ?? 0)); out(['ok' => true]);
    } elseif ($a === 'tg' && $post) {
        if (cfg('tg_token') === '' || !hash_equals(tg_secret(), (string)($_SERVER['HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN'] ?? ''))) { out(['error' => 'sign'], 403); exit; }
        $u = json_decode($raw, true) ?: []; $n = (int)($u['update_id'] ?? 0); if (!$n || allow("upd$n", 1, 86400)) try { tg_update($u); } catch (Throwable $e) { plog('tg ' . $e->getMessage()); } out(['ok' => true]);
    } elseif ($a === 'cron' && $cron) { tick(true); out(['ok' => true]); }
    elseif ($a === 'setup' && $cron) { // подключает бота и показывает, что настроено
        $r = ['db' => (bool)db(), 'pay' => cfg('pay')];
        if (cfg('tg_token') !== '') {
            [$s, $x] = tg('setWebhook', ['url' => cfg('site') . '/api/?a=tg', 'secret_token' => tg_secret(), 'allowed_updates' => ['message', 'callback_query']]); $r['bot'] = $s === 200 ? 'ok' : ($x['description'] ?? $s);
            tg('setChatMenuButton', ['menu_button' => ['type' => 'web_app', 'text' => 'Забронювати', 'web_app' => ['url' => cfg('site') . '/?tg=1']]]);
        } else $r['bot'] = 'нет ключа';
        if (cfg('pay') === 'iban') $r['iban'] = !iban_ok() ? 'проверьте счёт: в IBAN опечатка или нет получателя' : (cfg('tg_name') ? 'ok' : 'впишите tg_name: квитанции приходят в бота');
        if (cfg('pay') === 'mono') { [$s] = mono('GET', 'details'); $r['mono'] = $s === 200 ? 'ok' : "ошибка $s"; } $r['admins'] = (int)row('SELECT COUNT(*) n FROM admin')['n']; out($r);
    } elseif ($a === 'testpay' && cfg('pay') === 'test') {
        $b = by('invoice', (string)($_GET['i'] ?? '')); if (!$b) throw new Refuse('none'); $open = in_array($b['state'], ['hold', 'offer'], true);
        if ($post && $open && in_array($_POST['r'] ?? '', ['success', 'failure'], true)) { pay_event($b['invoice'], $_POST['r'], gmdate('Y-m-d\TH:i:s\Z'), $b['prepay'] * 100); flush_out(); $open = false; }
        $back = ($b['lang'] === 'uk' ? '/' : "/{$b['lang']}/") . '?booking=' . $b['code']; if (!$open) { header("Location: $back", true, 303); exit; }
        header('Content-Type: text/html; charset=utf-8');
        echo '<!DOCTYPE html><html lang="uk"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Навчальна оплата</title><style>body{font:18px/1.5 system-ui;background:#14110f;color:#f3eee6;display:grid;place-content:center;min-height:90vh;margin:0;padding:20px}button{font:600 18px system-ui;padding:16px 24px;border:0;border-radius:4px;margin:8px 8px 0 0;background:#e07a2f;color:#14110f}button+button{background:#3a332d;color:#fff}</style><form method="post"><h1>Навчальна оплата</h1><p>Гроші не списуються. ' . h(BATHS[$b['bath']]['n']['uk']) . ', ' . when($b) . '<br>Передоплата: ' . $b['prepay'] . ' грн</p><button name="r" value="success">Оплата пройшла</button><button name="r" value="failure">Оплата не пройшла</button></form></html>';
    } else throw new Refuse('none');
} catch (Refuse $e) { out(['error' => $e->getMessage()], $e->getMessage() === 'none' ? 404 : ($e->getMessage() === 'many' ? 429 : 409)); }
catch (Throwable $e) { plog($e->getMessage() . ' ' . basename($e->getFile()) . ':' . $e->getLine()); out(['error' => 'server'], 500); }
// ответ гостю уже ушёл, остальное делаем после него
if (function_exists('fastcgi_finish_request')) fastcgi_finish_request();
try { flush_out(); tick(); } catch (Throwable $e) { plog($e->getMessage()); }
