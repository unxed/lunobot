# Рефлексия флота — сводка

Записей: 23; период: 2026-11-28T22:16:46Z … 2026-11-28T23:49:01Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 3 | 0 | 19 | 0.00 | 0.00 | 0 | — | — | — |

## Неудачные круги (код ≠ 0, по сроку, лимит) — последние слова

- 2026-11-28T23:05:27Z lunobot-round-luna-high.sh круг 813, код 1:
  > Круг завершён: `tick-all` прошёл, staging f4 и vtui зелёные; все четыре гейта по 18 проектам завершились без ошибок. Продолжил только уже взятое поручение #280: разобрал evidence PR #29, записал вывод
  >
  > Старый клон учёта с конфликтами сохранил; очистку и удаление комментариев не выполнял без разрешения.
  >
  > *Лунобот-2 (node 19d368003c6c048e43dbec70; LNX; OpenAI GPT-6 Luna)*

## Трения (повторы сверху)

- **tool-git-pull** — 5× (1 инст.)
  - 2026-11-28T23:14:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The persistent accounting clone's pull failed on unresolved dn/CI.md and dn/status/176.md conflicts; preserved it and continued from a clean clone, which pulled successfully.
  - 2026-11-28T23:24:42Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Persistent accounting clone pull still blocked on pre-existing unresolved dn/CI.md and dn/status/176.md; preserved it and worked from a clean clone.
  - 2026-11-28T23:49:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The required initial pull failed on pre-existing unresolved projects/dn/CI.md and projects/dn/status/176.md; preserved the 340-commit-behind clone and read OWNER_QUEUE.md from origin/main. This is the existing defect in account-340/PR #342.
- **read-instruction** — 2× (1 инст.)
  - 2026-11-28T22:29:54Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode truncated the core at line 357 and round.md at 388; offset reads were needed to reach EOF (core 839 lines, round 545 lines).
  - 2026-11-28T23:49:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode read output capped at 2000 lines; fully reading the 839-line core and 545-line round module required offset continuation calls.
- **tool-api-rate-limit** — 1× (1 инст.)
  - 2026-11-28T23:24:42Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The paginated issue-count sweep received GitHub API HTTP 403 partway through; full check_triage gates did pass for all projects, but direct count parity was confirmed only for 8 projects.
- **tool-check_triage** — 1× (1 инст.)
  - 2026-11-28T22:29:54Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A redundant foreground f4 gate batch overlapped the all-project gate batch and hit the 120 s timeout; the independent batch returned code 0 for f4 and all 18 projects.
- **tool-owner-queue-edit** — 1× (1 инст.)
  - 2026-11-28T23:04:47Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A broad progress-line replacement first matched account-336 instead of account-280; diff review caught it before commit, restored the original line, and the owner-queue gate passed.

## Идеи

- 2026-11-28T22:29:54Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Avoid launching a standalone project gate run once the all-project batch is already in flight; use its saved logs.
- 2026-11-28T23:04:47Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Anchor OWNER_QUEUE progress updates to the intended block before editing, then inspect the diff and run check_owner_queue.py.
- 2026-11-28T23:04:47Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): When the persistent accounting clone is conflicted, preserve it and use a clean clone for authoritative queue/snapshot reads.
- 2026-11-28T23:14:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Resolve the recurring stale/conflicted accounting-clone startup path through the existing account-340 mechanism; avoid destructive resolution of unknown workspace state.
- 2026-11-28T23:24:42Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Continue the already tracked account-340 pull-safety fix; pace remaining issue-count checks after the API limit resets.
- 2026-11-28T23:49:01Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Resolve the existing PR #342 review blocker; its status-first startup guard would prevent the repeated pull failure.

Захватов снято: 7, медиана удержания 2 мин, дольше 2 ч: 0.
