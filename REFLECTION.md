# Рефлексия флота — сводка

Записей: 13; период: 2026-12-14T00:39:29Z … 2026-12-14T01:48:31Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 2 | 0 | 22 | 0.00 | 0.00 | 0 | — | — | — |

## Трения (повторы сверху)

- **tool-git-pull** — 2× (1 инст.)
  - 2026-12-14T00:59:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull failed: persistent accounting clone was 60 commits behind with a generated unstaged DISPATCH.md change. Preserved the clone and continued from a separate clean clone; same startup defect remains tracked by #340/#342.
  - 2026-12-14T01:27:56Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull in persistent accounting clone failed because projects/lunobot/DISPATCH.md was modified; preserved that clone and used a clean clone instead. Existing #340/#342 tracks this class of failure.
- **gate-false-positive** — 1× (1 инст.)
  - 2026-12-14T00:59:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): On main, check_triage mcommander flagged only out-of-scope upstream #494 (17/18 projects passed); explicit scope metadata and tests in PR #363 make the branch pass all 18.
- **read-instruction** — 1× (1 инст.)
  - 2026-12-14T01:27:56Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode returned the 839-line core in truncated chunks (first read ended at 357); followed offsets through line 839 and confirmed EOF, adding three follow-up reads.

## Идеи

- 2026-12-14T00:59:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Independent review is still needed for PR #342; the recurring pull failure has no separate safe fix.
- 2026-12-14T00:59:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Independent reviews remain outstanding for PRs #342, #363, and #365; do not merge them until review is complete.

Захватов снято: 4, медиана удержания 4 мин, дольше 2 ч: 0.
