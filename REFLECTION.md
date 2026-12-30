# Рефлексия флота — сводка

Записей: 61; период: 2026-12-26T19:29:05Z … 2026-12-30T18:24:55Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 17 | 0 | 6 | 0.00 | 0.00 | 0 | — | — | — |

## Неудачные круги (код ≠ 0, по сроку, лимит) — последние слова

- 2026-12-26T19:30:18Z lunobot-round-luna-high.sh круг 1776, код 1, лимит:
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has
- 2026-12-27T19:30:17Z lunobot-round-luna-high.sh круг 1780, код 1, лимит:
  > В актуальной очереди первое свободное поручение — `account-371`; нашёл его уже запаркованный отчёт и продолжил именно эту ветку, не дублируя работу. Захват и прогресс уже запушены. Срез GitHub подтвер
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has
- 2026-12-28T19:50:40Z lunobot-round-luna-high.sh круг 1785, код 1, лимит:
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has
- 2026-12-29T19:22:56Z lunobot-round-luna-high.sh круг 1788, код 1, лимит:
  > ▶ shell
  > ▶ shell
  > ▶ read
  > ▶ shell
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has

## Трения (повторы сверху)

- **tool-git-pull** — 8× (1 инст.)
  - 2026-12-28T19:06:44Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The required pull in the persistent accounting clone failed on pre-existing local changes; preserved them and continued from a clean clone. Existing PR #342 addresses this failure mode.
  - 2026-12-29T18:22:59Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Обязательный pull отказал на unstaged changes и clone был ahead 1/behind 287; использован отдельный свежий клон, исходное дерево не очищалось.
  - 2026-12-29T19:22:08Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Persistent accounting clone was dirty and diverged (main +1/-287); required pull --rebase failed. Preserved unknown DISPATCH/reflection changes and used a clean clone. The same root appeared 7 times in the digest; PR #342 still has no indep
- **env-opencode** — 3× (1 инст.)
  - 2026-12-27T18:47:38Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Начальный pull учёта остановился из-за локальных изменений в DISPATCH.md и неотслеживаемого reflection-current-round.json; сохранено без очистки, учётная правка выполнена через чистый клон шага.
  - 2026-12-28T18:28:02Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Постоянный accounting-клон был ahead 1/behind 275 и имел пользовательские незакоммиченные изменения; pull --rebase отказал. Не очищал клон, сделал свежий рабочий clone и завершил публикацию через него.
  - 2026-12-29T18:47:10Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первичный git pull --rebase отказал из-за уже имеющихся правок в основном клоне и расхождения main (+1/-287); сохранил его без очистки и использовал отдельный чистый клон.
- **push-race** — 2× (1 инст.)
  - 2026-12-27T18:47:38Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый push учётного main отклонён из-за продвижения origin; pull --rebase и повторный push прошли.
  - 2026-12-28T19:28:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Публикация TRIAGE столкнулась с параллельным коммитом tick-all; pull --rebase в чистом клоне и повторный push прошли, check_triage остался PASS.
- **read-instruction** — 2× (1 инст.)
  - 2026-12-29T18:22:59Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Read не принял allow_large и выдал ядро частями: диапазоны 1–357, 358–768, 769–839 потребовали три чтения.
  - 2026-12-29T19:22:08Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode Read has no allow_large; complete LUNOBOT.md required three ranges and round.md two ranges, plus three modules in parallel; all were read through the final line before actions.
- **dirty-clone** — 1× (1 инст.)
  - 2026-12-28T19:28:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Учётный клон был на 1 коммит впереди и 285 позади с изменёнными DISPATCH.md и untracked reflection-current-round.json; pull --rebase отказал. Не трогал их, сделал работу в отдельном чистом клоне.
- **env-git-pull** — 1× (1 инст.)
  - 2026-12-27T19:10:22Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Persistent accounting clone had unstaged DISPATCH.md/reflection-current-round.json changes and was 263 commits behind, so pull --rebase refused. Used a separate fresh clone; preserved the dirty clone unchanged.
- **gate-check_triage.py** — 1× (1 инст.)
  - 2026-12-29T18:47:10Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый check_triage обнаружил отставшие комментарии/updatedAt у двух тикетов; синхронизировал и повторный gate прошёл.
- **tool-claims.py** — 1× (1 инст.)
  - 2026-12-27T19:10:22Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): One malformed queue-claim string was rejected by the format gate at 19:05; corrected the required “взял кастомную задачу … по § 8 [urgent: …]” form and acquired queue-account-371.
- **tool-fleet_watch.py** — 1× (1 инст.)
  - 2026-12-29T19:22:08Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial --once invocation returned usage because --node and --number are required; the correctly scoped second call completed at 19:14Z and reported one claim plus free work.
- **tool-status-write** — 1× (1 инст.)
  - 2026-12-27T19:10:22Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A Python update opened status/371.md in write mode but omitted the write call, briefly producing a local deletion. Recovered the exact parent version, appended the checkpoint, checked status times, and pushed the intact file.

## Идеи

- 2026-12-27T18:03:02Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): For account-371, reconcile exact counts and current required-check statuses before publishing; keep the unfinished task visible in OWNER_QUEUE progress.
- 2026-12-27T18:23:38Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Keep the safe fresh-clone fallback available when the persistent accounting clone is dirty; do not reset unknown changes.
- 2026-12-27T19:10:22Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Use a checked append helper / assert expected line-count delta before committing accounting status files.
- 2026-12-28T18:04:47Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Check clone cleanliness before attempting pull; preserve unknown dirty files and use a fresh clone.
- 2026-12-28T18:28:02Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): При грязном/устаревшем постоянном клоне сразу брать свежий клон для круга; не трогать неизвестные изменения.
- 2026-12-28T19:06:44Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Independent review/merge of PR #342 is still the required mechanism-level resolution; avoid a duplicate patch.
- 2026-12-28T19:28:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): В начале круга получать очередь из чистого клона, если постоянный клон грязный; любые параллельные writers учёта должны работать из отдельных клонов и перед push rebase.
- 2026-12-29T18:22:59Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): В круге при обнаружении грязного постоянного учётного клона начинать с безопасного свежего клона и читать OWNER_QUEUE до дальнейших действий.
- 2026-12-29T19:22:08Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Keep the clean per-round clone fallback; avoid another notification for #342 while its existing owner question is unresolved, and continue only after independent review.
- 2026-12-29T19:22:08Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Treat f4#2484 coverage as a separate test-only follow-up; current full matrix is green but patch coverage is 59.55% against the 80% project target.

Захватов снято: 12, медиана удержания 2 мин, дольше 2 ч: 0.
