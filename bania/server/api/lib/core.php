<?php
// Настройки, база, время и расчёт цены
declare(strict_types=1);
date_default_timezone_set('Europe/Kyiv');
ini_set('display_errors', '0');

class Refuse extends Exception {} // понятный отказ гостю: текст исключения это код ошибки

function cfg(?string $k = null) {
    static $c;
    if (!$c) {
        $f = getenv('BANIA_CONFIG') ?: ($_SERVER['BANIA_CONFIG'] ?? $_SERVER['REDIRECT_BANIA_CONFIG'] ?? '') ?: dirname($_SERVER['DOCUMENT_ROOT'] ?: dirname(__DIR__, 2)) . '/bania-config.php';
        if (!is_file($f)) { http_response_code(503); exit('{"error":"config"}'); }
        $c = (require $f) + ['mono_api' => 'https://api.monobank.ua', 'tg_api' => 'https://api.telegram.org', 'iban' => '', 'iban_name' => '', 'iban_code' => '', 'iban_text' => 'Передоплата за лазню, бронь {n}', 'iban_hold_min' => 30, 'night_baths' => [0]];
        if (strlen($c['secret']) < 32) { http_response_code(503); exit('{"error":"secret"}'); }
    }
    return $k === null ? $c : $c[$k];
}

const BATHS = [
    ['id' => 'prytulok', 'max' => 12, 'wd' => 1600, 'we' => 1750, 'n' => ['uk' => 'Притулок контрабандиста', 'ru' => 'Приют контрабандиста', 'en' => 'Smuggler’s Hideout']],
    ['id' => 'silver', 'max' => 8, 'wd' => 1300, 'we' => 1450, 'n' => ['uk' => 'Сільвер', 'ru' => 'Сильвер', 'en' => 'Silver']],
    ['id' => 'mayachok', 'max' => 6, 'wd' => 1200, 'we' => 1350, 'n' => ['uk' => 'Маячок', 'ru' => 'Маячок', 'en' => 'Little Lighthouse']],
    ['id' => 'bilyi', 'max' => 4, 'wd' => 1100, 'we' => 1250, 'n' => ['uk' => 'Білий Будинок', 'ru' => 'Белый Домик', 'en' => 'White House']],
];
const PRICES = [700, 1000, 300, 300, 400, 500, 100, 100, 100, 100];
const SERVICES = ['Пропарка стандартна', 'Пропарювання з охолодженням', 'Віник', 'Оренда мангала', 'Вугілля 3 кг', 'Послуги мангальщика (від)', 'Махровий рушник', 'Простирадло', 'Тапочки', 'Шапочка'];

function db(): PDO {
    static $d;
    if ($d) return $d;
    $c = cfg();
    if (!is_dir($c['data'])) mkdir($c['data'], 0700, true);
    if (!is_file($c['data'] . '/.htaccess')) copy(__DIR__ . '/.htaccess', $c['data'] . '/.htaccess'); // на случай, если папка окажется видна из сети
    $my = $c['db'] !== '';
    $d = new PDO($my ? $c['db'] : 'sqlite:' . $c['data'] . '/bania.sqlite', $c['db_user'] ?: null, $c['db_pass'] ?: null,
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    if (!$my) $d->exec('PRAGMA busy_timeout=8000');
    $mark = $c['data'] . '/schema-2-' . ($my ? 'mysql' : 'sqlite');
    if (!is_file($mark)) {
        $id = $my ? 'INT AUTO_INCREMENT PRIMARY KEY' : 'INTEGER PRIMARY KEY AUTOINCREMENT';
        $d->exec("CREATE TABLE IF NOT EXISTS booking(id $id, code VARCHAR(32) NOT NULL UNIQUE, idem VARCHAR(64) UNIQUE, bath INT NOT NULL, t0 BIGINT NOT NULL, t1 BIGINT NOT NULL,
            guests INT NOT NULL DEFAULT 0, extras TEXT, total INT NOT NULL DEFAULT 0, prepay INT NOT NULL DEFAULT 0, paid INT NOT NULL DEFAULT 0, refund VARCHAR(12) NOT NULL DEFAULT '',
            name VARCHAR(80), phone VARCHAR(24), lang VARCHAR(2) NOT NULL DEFAULT 'uk', tg BIGINT, state VARCHAR(12) NOT NULL, hold BIGINT NOT NULL DEFAULT 0,
            invoice VARCHAR(64), payurl VARCHAR(255), paymod VARCHAR(40), checked BIGINT NOT NULL DEFAULT 0, remind INT NOT NULL DEFAULT 0, receipt VARCHAR(255), linked BIGINT NOT NULL DEFAULT 0, created BIGINT NOT NULL)");
        $d->exec('CREATE TABLE IF NOT EXISTS admin(chat BIGINT PRIMARY KEY, name VARCHAR(80), wait VARCHAR(80))');
        $d->exec("CREATE TABLE IF NOT EXISTS outbox(id $id, chat BIGINT NOT NULL, body TEXT NOT NULL, tries INT NOT NULL DEFAULT 0, due BIGINT NOT NULL)");
        $d->exec('CREATE TABLE IF NOT EXISTS hit(k VARCHAR(64) NOT NULL, ts BIGINT NOT NULL)');
        $d->exec('CREATE TABLE IF NOT EXISTS kv(k VARCHAR(32) PRIMARY KEY, v TEXT)');
        try { $d->exec('CREATE INDEX b_time ON booking(bath, t0)'); $d->exec('CREATE INDEX b_inv ON booking(invoice)'); $d->exec('CREATE INDEX h_k ON hit(k, ts)'); } catch (PDOException $e) {}
        foreach (['receipt VARCHAR(255)', 'linked BIGINT NOT NULL DEFAULT 0'] as $x) try { $d->exec("ALTER TABLE booking ADD COLUMN $x"); } catch (PDOException $e) {} // база от прошлой версии
        touch($mark);
    }
    return $d;
}
function q(string $sql, array $p = []): PDOStatement {
    $s = db()->prepare($sql); // числа привязываем как числа: SQLite иначе сравнит их как текст
    foreach (array_values($p) as $i => $v) $s->bindValue($i + 1, $v, $v === null ? PDO::PARAM_NULL : (is_int($v) ? PDO::PARAM_INT : PDO::PARAM_STR));
    $s->execute(); return $s;
}
function row(string $sql, array $p = []): ?array { return q($sql, $p)->fetch() ?: null; }
function kv(string $k, ?string $v = null): ?string {
    if ($v === null) return row('SELECT v FROM kv WHERE k=?', [$k])['v'] ?? null;
    q('DELETE FROM kv WHERE k=?', [$k]); q('INSERT INTO kv(k,v) VALUES(?,?)', [$k, $v]); return $v;
}
/** Всё, что занимает или освобождает время, идёт строго по одному: двое не займут один час */
function locked(callable $f) {
    static $depth = 0;
    if ($depth) return $f();
    db();
    $h = fopen(cfg('data') . '/lock', 'c');
    if (!flock($h, LOCK_EX)) throw new RuntimeException('lock');
    $depth++;
    try { return $f(); } finally { $depth--; flock($h, LOCK_UN); fclose($h); }
}
/** true, если действие $k повторяли не чаще $max раз за $sec секунд */
function allow(string $k, int $max, int $sec): bool {
    $k = substr(hash_hmac('sha256', $k, cfg('secret')), 0, 40);
    q('DELETE FROM hit WHERE ts<?', [time() - 86400]);
    if (row('SELECT COUNT(*) n FROM hit WHERE k=? AND ts>?', [$k, time() - $sec])['n'] >= $max) return false;
    q('INSERT INTO hit(k,ts) VALUES(?,?)', [$k, time()]); return true;
}
function plog(string $m): void { @file_put_contents(cfg('data') . '/log.txt', date('Y-m-d H:i:s ') . $m . "\n", FILE_APPEND | LOCK_EX); }

/** Начало брони в секундах; невозможное время (переход на летнее) отклоняем */
function at(string $day, int $h): int {
    $d = DateTime::createFromFormat('!Y-m-d H', $day . ' ' . sprintf('%02d', $h));
    if (!$d || $d->format('Y-m-d G') !== "$day $h") throw new Refuse('time');
    return $d->getTimestamp();
}
function weekend(int $t): bool { return date('N', $t) >= 6 || in_array(date('m-d', $t), cfg('holidays'), true); }
function night(int $t0, int $t1): bool {
    [$a, $b] = cfg('night');
    for ($t = $t0; $t < $t1; $t += 1800) { $h = (int)date('G', $t); if ($h >= $a && $h < $b) return true; }
    return false;
}
function price(int $bath, int $t0, int $hours, array $extras): int {
    $s = BATHS[$bath][weekend($t0) ? 'we' : 'wd'] * $hours;
    foreach ($extras as $i => $n) $s += PRICES[$i] * $n;
    return $s;
}
function prepay(int $total): int { return (int)min($total, max(1, ceil($total * cfg('prepay_percent') / 100 / 10) * 10)); }

/** Счёт ФОП: контрольная сумма IBAN ловит опечатку в настройках */
function iban(): string { return strtoupper(preg_replace('/\s+/', '', (string)cfg('iban'))); }
function iban_ok(): bool {
    $i = iban(); if (!preg_match('/^UA\d{27}$/', $i) || trim(cfg('iban_name')) === '') return false;
    $r = 0; foreach (str_split(substr($i, 4) . '3010' . substr($i, 2, 2)) as $c) $r = ($r * 10 + (int)$c) % 97; return $r === 1; // U=30, A=10
}
/** Реквизиты для перевода по этой брони */
function bill(array $b): array { return ['iban' => iban(), 'name' => cfg('iban_name'), 'code' => (string)cfg('iban_code'), 'text' => str_replace('{n}', (string)$b['id'], cfg('iban_text')), 'sum' => (int)$b['prepay']]; }

function http(string $method, string $url, ?array $json, array $head = [], int $timeout = 12): array {
    $c = curl_init($url);
    curl_setopt_array($c, [CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => $timeout, CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_HTTPHEADER => array_merge(['Content-Type: application/json'], $head)]);
    if ($json !== null) curl_setopt($c, CURLOPT_POSTFIELDS, json_encode($json, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
    $b = curl_exec($c); $s = (int)curl_getinfo($c, CURLINFO_RESPONSE_CODE); $c = null;
    return [$s, is_string($b) ? (json_decode($b, true) ?? []) : []];
}
