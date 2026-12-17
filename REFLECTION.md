# Рефлексия флота — сводка

Записей: 26; период: 2026-12-17T12:48:28Z … 2026-12-17T15:14:07Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 6 | 0 | 11 | 0.00 | 0.00 | 0 | — | — | — |

## Трения (повторы сверху)

- **tool-git-pull** — 3× (1 инст.)
  - 2026-12-17T13:01:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull of the persistent accounting clone failed on pre-existing TRIAGE.md and round-snapshots changes; preserved both and switched to a fresh clone.
  - 2026-12-17T13:25:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): git pull --rebase в основном accounting-клоне отказал из-за незакоммиченных TRIAGE.md и untracked файлов; сохранил их и использовал отдельный чистый клон.
  - 2026-12-17T14:20:09Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull in persistent accounting clone failed because pre-existing unstaged TRIAGE.md and untracked round-snapshots; preserved both and used an isolated fresh clone.
- **tool-git** — 2× (1 инст.)
  - 2026-12-17T14:45:57Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial accounting pull was blocked by existing unstaged TRIAGE.md and untracked round-snapshots/ in the persistent clone (29 commits behind); preserved it and cloned a clean work copy.
  - 2026-12-17T15:13:24Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial pull --rebase refused because the persistent accounting clone had pre-existing TRIAGE.md edits and untracked files; preserved it and used a separate clean clone. First push raced with concurrent main updates and required pull --reba
- **tool-train.py** — 2× (1 инст.)
  - 2026-12-17T13:25:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): tick-all сообщил красный main для f4, но Actions API на контрольном чтении всё ещё показывал in_progress; лог упавшего job ещё недоступен.
  - 2026-12-17T14:20:09Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): health rejects --sign; reran read-only health without the option.
- **module-missed-§4** — 1× (1 инст.)
  - 2026-12-17T13:01:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): round/trains modules were first read from the stale clone; after discovering the failed pull I did not reread the full required module set from the fresh clone before tick-all. Re-read complete round/trains/OpenCode modules from the fresh c
- **push-race** — 1× (1 инст.)
  - 2026-12-17T14:45:57Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The first tmp branch name already existed remotely; push rejected. Renamed to a timestamped unique branch and pushed successfully.
- **tool-gh_post.py** — 1× (1 инст.)
  - 2026-12-17T13:01:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): gh_post rejected the first PR #330 recurrence comment because its English body used a Cyrillic signature; rewrote it in Russian and posted successfully.
- **tool-shell** — 1× (1 инст.)
  - 2026-12-17T13:01:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A heredoc command had a shell syntax error at the continuation after the heredoc; no change occurred, and the status update was rerun successfully.

## Идеи

- 2026-12-17T13:01:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): When the persistent clone is dirty, use a fresh clone from the outset and read every required module from that same clone before train actions.
- 2026-12-17T13:25:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Для раннера: при повторном красном main фиксировать run URL/failed job в durable status до следующего круга, если диагностический лог пока недоступен.
- 2026-12-17T14:20:09Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Keep persistent accounting worktree untouched when pre-existing modifications block pull; use isolated clone.
- 2026-12-17T14:45:57Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Use a timestamped parking-branch suffix to avoid collisions with prior rounds.
- 2026-12-17T15:13:24Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Keep a clean, separate accounting work clone available when the persistent clone is dirty; never reset unknown state.

Захватов снято: 7, медиана удержания 3 мин, дольше 2 ч: 0.
