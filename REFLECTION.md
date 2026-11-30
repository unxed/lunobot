# Рефлексия флота — сводка

Записей: 76; период: 2026-11-30T05:37:31Z … 2026-11-30T21:32:39Z.
Генерирует `journal.py digest` (Лунобот-1, § 4 п. 6). Правила разбора — модуль round, «Рефлексия».

## Круги по раннерам и моделям

| раннер | модель | кругов | по сроку | медиана, мин | $ всего | $ медиана | с результатом | вызовов, медиана | контекст макс., тыс., медиана | субагентов |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lunobot-round-luna-high.sh | openai/gpt-6-luna#high | 20 | 1 | 17 | 0.00 | 0.00 | 0 | — | — | — |

## Неудачные круги (код ≠ 0, по сроку, лимит) — последние слова

- 2026-11-30T09:02:03Z lunobot-round-luna-high.sh круг 881, код 124:
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > ▶ shell
  > Error: {"type": "unknown", "message": "Transport: The socket connection was closed unexpectedly. For more information, pass `verbose: true` in the second argument to fetch()"}
- 2026-11-30T15:08:33Z lunobot-round-luna-high.sh круг 892, код 1, лимит:
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has
- 2026-11-30T18:29:15Z lunobot-round-luna-high.sh круг 892, код 1, лимит:
  > Error: {"type": "provider.quota", "message": "The usage limit has been reached", "response": {"body": "{\"type\":\"error\",\"error\":{\"type\":\"usage_limit_reached\",\"message\":\"The usage limit has

## Трения (повторы сверху)

- **push-race** — 4× (1 инст.)
  - 2026-11-30T11:47:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый push учётного коммита отклонён, потому что origin/main продвинулся; pull --rebase и повторный push прошли без конфликта.
  - 2026-11-30T13:50:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The accounting push for bp#218 status was rejected because origin advanced; one pull --rebase and push recovered. No data was lost.
  - 2026-11-30T14:51:41Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Accounting commit push was rejected once because origin/main advanced; pull --rebase and retry succeeded, final commit 10e48b0 pushed before persistence deadline.
- **read-instruction** — 3× (1 инст.)
  - 2026-11-30T05:37:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Полные чтения LUNOBOT.md потребовали 3 диапазона вместо одного, round.md — 2 вместо одного (2 дополнительных чтения сверх первых ответов); то же усечение повторяется и уже покрыто PR unxed/lunobot#330.
  - 2026-11-30T07:43:29Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Read tool truncated LUNOBOT.md and round.md before their ends; needed 3 core-file reads and 2 round-module reads to cover all lines.
  - 2026-11-30T08:15:23Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): OpenCode Read stopped the 839-line core after line 357; two continuation reads were needed to reach the final line before actions.
- **tool-git** — 2× (1 инст.)
  - 2026-11-30T10:48:05Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): One accounting pull failed with `Recv failure: Connection reset by peer`; the next pull succeeded.
  - 2026-11-30T10:48:05Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The persistent f4 clone had over 100 modified/deleted paths; preserved it and used an isolated fresh clone for issue #2393.
- **duplicate-work** — 1× (1 инст.)
  - 2026-11-30T06:31:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A second tick-all was started while the first was still running; process inspection found it and it was terminated after about one minute. The original tick-all completed normally.
- **evidence-mismatch** — 1× (1 инст.)
  - 2026-11-30T09:30:46Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): По f4#2393 приложенные screenshots относятся к настройке Chroma/разным dirty build labels, тогда как оба debug.log показывают Colorer; причина не устанавливается до воспроизведения на едином pinned build.
- **test-input** — 1× (1 инст.)
  - 2026-11-30T07:13:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The probe sent VK_OEM_1 with UnicodeChar=0, which the pinned terminal parser silently rejects before DN can handle the shortcut; reading the parser at the exact submodule revision resolved repeated speculation about VK/scan fields.
- **tool-check_triage** — 1× (1 инст.)
  - 2026-11-30T11:47:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Первый последовательный набор сетевых гейтов f4 превысил лимит shell 120 с после обнаружения расхождения #2393; раздельный повтор check_try/check_prs/close_candidates завершился.
- **tool-check_try** — 1× (1 инст.)
  - 2026-11-30T12:39:27Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The initial f4 check_try call hit the 120-second foreground timeout; a background rerun completed with 0 missing Try comments. Starting this known API-heavy check in background would avoid the timeout.
- **tool-check_try.py** — 1× (1 инст.)
  - 2026-11-30T14:24:36Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): A redundant second f4 check_try invocation exceeded the 120 s shell timeout with no output; the earlier gate in this round had passed.
- **tool-claims** — 1× (1 инст.)
  - 2026-11-30T09:30:46Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Нужно было найти точный ключ claim account-280 из refs, так как он называется queue-account-280, а не custom hash.
- **tool-gh** — 1× (1 инст.)
  - 2026-11-30T07:43:29Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): gh issue view rejects combining --comments and --json; one failed invocation was followed by a full --comments read.
- **tool-gh-download** — 1× (1 инст.)
  - 2026-11-30T08:15:23Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): gh run download 46374564011 exceeded the 120 s foreground limit after unpacking 343 MB; no process remained, and the extracted GUI assertions were sufficient to review.
- **tool-gh-run-download** — 1× (1 инст.)
  - 2026-11-30T06:31:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The initial run download included both artifacts, including a 406,643,794-byte Wine artifact, and hit the 120-second timeout; downloading only the 5,721,054-byte GUI artifact succeeded.
- **tool-gh_issue_view** — 1× (1 инст.)
  - 2026-11-30T11:18:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Полный вывод комментариев unxed/lunobot#280 разросся до 1871 строк; дальнейшие проверки с --json comments и jq последнего элемента дали нужный фрагмент.
- **tool-github-api** — 1× (1 инст.)
  - 2026-11-30T06:31:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The sequential paginated-list/search-count cross-check stopped on HTTP 404 before completing all projects; per-project triage gates did complete.
- **tool-sandbox** — 1× (1 инст.)
  - 2026-11-30T13:11:39Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Initial exact-SHA sandbox run 46419811868 stopped in go vet because editor_view_test.go still used the prior two-argument helper signature; updated the test and relaunched as 46425140773. Local tests are prohibited by f4 PROJECT.md.
- **tool-shell** — 1× (1 инст.)
  - 2026-11-30T11:47:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): grep -c вернул код 1 при нуле CRLF и прервал цепочку до triage_touch; продолжил отдельной командой, комментарий не дублировал.
- **tool-shell-quoting** — 1× (1 инст.)
  - 2026-11-30T07:13:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): The first journal command used an apostrophe-containing JSON value inside shell single quotes and failed; wrote the JSON to a file instead, with no side effects.
- **tool-train.py** — 1× (1 инст.)
  - 2026-11-30T14:24:36Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): First land invocation ran outside the working clone and failed with “not a git repository”; reran once with the clone as workdir, then landed successfully.

## Идеи

- 2026-11-30T05:37:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Продолжить измерять стоимость после независимого review существующей жалобы #330; отдельный дублирующий PR не создавать.
- 2026-11-30T06:31:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Inspect artifact sizes and select the evidence artifact before downloading a run.
- 2026-11-30T06:31:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Check for an active tick-all process before starting another; don't retry a live run.
- 2026-11-30T07:13:18Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): For terminal key probes, verify whether parser accepts the encoded event before diagnosing application dispatch; a product-level fix for zero-character OEM events would require a separate tv3 task per dn PROJECT.md.
- 2026-11-30T07:43:29Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): For full issue comment review in this environment, call gh issue view --comments without --json.
- 2026-11-30T08:15:23Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): For large Actions runs, download only the relevant evidence artifact (or use a no-limit background call) rather than retrieving the 406 MB Wine-stage artifact too.
- 2026-11-30T09:30:46Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): В тикетах о визуальном дефекте просить exact build id и один согласованный сценарий Edit/View; при расхождении настроек не начинать кодовую правку.
- 2026-11-30T10:48:05Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Do not change editor highlighting before #2393 is reproduced on a clean build; the supplied log reports 6c1b3d4-dirty and the author cannot identify local source changes.
- 2026-11-30T11:18:07Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Для чтения последнего комментария сразу использовать gh issue view --json comments --jq .comments[-1], а не --comments.
- 2026-11-30T11:47:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Разносить сетевые read-only гейты по отдельным параллельным вызовам; для grep -c ожидаемый нулевой результат учитывать в логике команды.
- 2026-11-30T12:39:27Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Run project-wide check_try in background from the outset when the foreground timeout is 120 seconds.
- 2026-11-30T13:11:39Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): When changing a helper signature, search and update every call site before dispatching the required remote sandbox.
- 2026-11-30T13:42:40Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Next round: inspect the direct WM_MOUSEHWHEEL/WndProc return path against Windows and isolate thumbnail paint without weakening assertions.
- 2026-11-30T13:50:25Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Next round: inspect the direct WM_MOUSEHWHEEL/WndProc return path against Windows; then resync the now-diverged bp#229 before any merge, and isolate thumbnail paint without weakening assertions.
- 2026-11-30T14:24:36Z Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): Run repository-dependent train.py commands with an explicit working directory; avoid repeating completed read-only gates within one round.

Захватов снято: 15, медиана удержания 3 мин, дольше 2 ч: 0.
