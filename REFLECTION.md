# Рефлексия флота — сводка

Записей: 27; период: 2026-12-02T15:16:31Z … 2026-12-02T18:03:54Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 6 | 0 | 12 | 0.00 | 0.00 | 0 | — | — | — |

## Трения (повторы сверху)

- **tool-git** — 3× (1 инст.)
  - 2026-12-02T15:24:13Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull failed because the persistent accounting clone was 31 commits behind and had a pre-existing f4 TRIAGE edit; preserved it and used isolated clean clones. Same failure is tracked by unxed/lunobot#342; this recurrence was added to
  - 2026-12-02T16:25:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый git pull --rebase в учётном клоне остановился из-за unstaged TRIAGE; pull --autostash сохранил изменение в stash, но конфликтовал с актуальным TRIAGE. Перешёл на отдельный чистый клон, не теряя изменение; та же проблема описана в unx
  - 2026-12-02T16:59:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial accounting pull failed on an unmerged projects/f4/TRIAGE.md entry; selecting origin resolved the index, after which pull succeeded.
- **read-instruction** — 2× (1 инст.)
  - 2026-12-02T15:24:13Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode truncated the 839-line core and 545-line round module response; continuation reads were required to reach EOF before acting.
  - 2026-12-02T17:25:21Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode capped the initial kernel read at line 357; completed the 839-line file using additional offset reads and then finished round.md at offset 380.
- **deadline** — 1× (1 инст.)
  - 2026-12-02T17:46:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): No task was started because the available top-priority f4#2393 step required a fresh clone (the persistent f4 clone has extensive unrelated modifications) and could not be safely parked before the persistence deadline.
- **env-dirty-clone** — 1× (1 инст.)
  - 2026-12-02T16:59:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The persistent f4 clone contained over 100 modified files, so a fresh isolated clone was needed before task inspection.
- **env-opencode** — 1× (1 инст.)
  - 2026-12-02T15:51:41Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The persistent accounting clone had an unrelated modified f4/TRIAGE.md and was 31 commits behind, so pull --rebase was blocked; preserved it and used a fresh clone for the round.
- **tool-check_prs.py** — 1× (1 инст.)
  - 2026-12-02T17:46:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): check_prs.py f4 timed out after 120 seconds; no PR result obtained.
- **tool-shell-timeout** — 1× (1 инст.)
  - 2026-12-02T17:25:21Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A sequential f4 gate command hit the 120s foreground timeout after check_triage passed; check_try/check_prs retry command also timed out after partial output. Kept working from the returned partial diagnostics and did not rerun uncertain mu
- **tool-train.py** — 1× (1 инст.)
  - 2026-12-02T15:51:41Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): tick-all exited 1 on vtui because GitHub compare API returned HTTP 500; read-only health later confirmed green staging and main, so no code incident was found.

## Идеи

- 2026-12-02T15:24:13Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Continue using clean isolated clones for the circle when the persistent accounting clone is dirty; #342 awaits independent review.
- 2026-12-02T16:25:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): При грязном постоянном клоне использовать отдельный чистый клон для чтения очереди и круга; существующая правка механизма ожидает независимого review в #342.
- 2026-12-02T16:59:51Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): At circle start, report an existing unmerged index separately from pull/rebase conflicts; keep choosing a fresh project clone when the persistent clone is dirty.
- 2026-12-02T17:25:21Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Run slower read-only f4 gates independently or in background under OpenCode's 120s foreground limit.
- 2026-12-02T17:46:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Run check_prs.py from a safe/isolated clone or increase its execution budget when API latency exceeds 120 seconds.

Захватов снято: 7, медиана удержания 4 мин, дольше 2 ч: 0.
