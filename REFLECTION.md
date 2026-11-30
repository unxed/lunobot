# Рефлексия флота — сводка

Записей: 31; период: 2026-11-30T01:58:37Z … 2026-11-30T05:34:48Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 8 | 0 | 8 | 0.00 | 0.00 | 0 | — | — | — |

## Трения (повторы сверху)

- **read-instruction** — 3× (1 инст.)
  - 2026-11-30T02:11:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Read ограничил вывод LUNOBOT.md на строках 357 и 768 несмотря на limit 2000; полное чтение завершил двумя чтениями с offset согласно env-opencode.
  - 2026-11-30T04:40:21Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Missed that the free OWNER_QUEUE account-280 block needs its own queue-account-280 claim and state commit in addition to the project issue claim; corrected after artifact review, costing one extra accounting commit.
  - 2026-11-30T05:14:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode Read truncated LUNOBOT.md at lines 357 and 768 and round.md at line 388; resumed three ranges to reach the actual ends before acting.
- **push-race** — 1× (1 инст.)
  - 2026-11-30T03:19:13Z Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX): Accounting push was rejected once because origin/main advanced; fetched, reviewed the one-commit divergence, rebased only this round's commit, reran gates, and pushed successfully.
- **tool-check_owner_queue** — 1× (1 инст.)
  - 2026-11-30T02:58:14Z Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX): Before push, check_owner_queue.py found three Progress lines in account-340; retained the latest line per the one-progress-line rule, then the gate passed.
- **tool-fleet_watch** — 1× (1 инст.)
  - 2026-11-30T02:11:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый fleet_watch --once вызов без обязательного --node завершился кодом 2; повтор с node и number сработал, побочных изменений не было.
- **tool-gates** — 1× (1 инст.)
  - 2026-11-30T05:14:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Two serial foreground f4 gate batches exceeded the 120-second shell limit; the independent read-only gates for all 18 projects completed when launched in parallel.
- **tool-gh** — 1× (1 инст.)
  - 2026-11-30T04:00:20Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Повторное скачивание артефакта run 46339679049 превысило foreground timeout 120 с; новых данных не получено.

## Идеи

- 2026-11-30T02:58:14Z Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX): Keep one replaceable progress line per OWNER_QUEUE block; put older details in the linked issue comments.
- 2026-11-30T03:19:13Z Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX): Keep CI records explicit about a single observed snapshot when matrix jobs are still running; do not infer overall success from partial green checks.
- 2026-11-30T04:00:20Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Для крупного Actions artifact выбирать адресный artifact/file download вместо полного gh run download.
- 2026-11-30T05:14:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Keep independent read-only project gates parallel; preserve per-project logs to avoid serial shell timeout.

Захватов снято: 5, медиана удержания 4 мин, дольше 2 ч: 0.
