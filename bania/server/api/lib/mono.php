<?php
// plata by mono: счёт, статус, возврат, подпись. Описание: https://monobank.ua/api-docs/acquiring
declare(strict_types=1);
function mono(string $m, string $path, ?array $body = null): array { return http($m, cfg('mono_api') . '/api/merchant/' . $path, $body, ['X-Token: ' . cfg('mono_token')]); }

/** Создаёт счёт и возвращает [номер, адрес страницы оплаты] */
function invoice(array $b, int $sec): array {
    $site = cfg('site');
    if (cfg('pay') === 'test') { $id = 'test-' . bin2hex(random_bytes(10)); return [$id, "$site/api/?a=testpay&i=$id"]; }
    [$s, $r] = mono('POST', 'invoice/create', ['amount' => $b['prepay'] * 100, 'ccy' => 980, 'validity' => $sec, 'paymentType' => 'debit',
        'redirectUrl' => $site . ($b['lang'] === 'uk' ? '/' : "/{$b['lang']}/") . '?booking=' . $b['code'], 'webHookUrl' => "$site/api/?a=mono",
        'merchantPaymInfo' => ['reference' => $b['code'], 'destination' => 'Передоплата: ' . BATHS[$b['bath']]['n']['uk'] . ', ' . date('d.m.Y H:i', (int)$b['t0'])]]);
    if ($s !== 200 || empty($r['invoiceId']) || empty($r['pageUrl'])) { plog("mono create $s " . ($r['errText'] ?? $r['errCode'] ?? '')); throw new Refuse('pay'); }
    return [$r['invoiceId'], $r['pageUrl']];
}
function mono_status(string $id): ?array {
    if (cfg('pay') !== 'mono' || str_starts_with($id, 'test-')) return null;
    [$s, $r] = mono('GET', 'invoice/status?invoiceId=' . rawurlencode($id)); return $s === 200 ? $r : null;
}
function mono_drop(string $id): void { if (cfg('pay') === 'mono' && !str_starts_with($id, 'test-')) mono('POST', 'invoice/remove', ['invoiceId' => $id]); }
/** Возврат всей предоплаты; ответ: done, wait или fail */
function refund(array $b): string {
    if (!$b['invoice']) return 'hand'; // перевод на IBAN возвращает сам администратор
    if (str_starts_with((string)$b['invoice'], 'test-')) return 'done';
    [$s, $r] = mono('POST', 'invoice/cancel', ['invoiceId' => $b['invoice'], 'extRef' => 'refund-' . $b['code']]);
    $st = $r['status'] ?? ''; if ($s !== 200 || $st === 'failure') { plog("mono cancel {$b['id']} $s $st"); return 'fail'; }
    return $st === 'success' ? 'done' : 'wait';
}
function mono_signed(string $body, string $sign): bool {
    $sig = base64_decode($sign, true); if (!$sig) return false;
    for ($i = 0; $i < 2; $i++) { // ключ банка хранится у нас и обновляется, если подпись не сошлась
        $k = $i ? null : kv('mono_key');
        if (!$k) {
            if ($i && !allow('monokey', 6, 3600)) return false;
            [$s, $r] = mono('GET', 'pubkey'); if ($s !== 200 || empty($r['key'])) return false; $k = kv('mono_key', $r['key']);
        }
        $p = openssl_pkey_get_public(base64_decode($k)); if ($p && openssl_verify($body, $sig, $p, OPENSSL_ALGO_SHA256) === 1) return true;
    }
    return false;
}
