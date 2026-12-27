# Работа unxed/lunobot: обзор за два месяца

**Период:** 2026-10-26—2026-12-26 UTC. **Первичный срез:** 2026-12-26 18:45 UTC (GitHub API); **перепроверки:** 2026-12-27 18:46 UTC и 19:07 UTC (GitHub API; открытые issues/PR и `statusCheckRollup` всех открытых PR). **Основание:** merged PR list filtered by `merged_at`; open issues and PR lists fetched from GitHub API. Все 30 открытых PR на перепроверке имели только успешные элементы `statusCheckRollup` на показанных `headRefOid`. Это не заменяет проверку branch-protection requirements и независимого review: `reviewDecision` не был установлен для перечисленных PR. Последние комментарии/связанные status-файлы всех issues и точный review-статус каждого PR ещё требуют сверки.

## Краткий итог

- За период обнаружено **32 влитых PR**. Темы по заголовкам группируются вокруг надёжности учётных скриптов и поездов, гейтов/триажа, ведения рефлексии и правил раннеров. Список — в приложении A.
- На срезе осталось **30 открытых PR** и **26 открытых issues** (issues без PR). Из них PR требуют проверки обязательных checks, review/решения по жалобам и сопоставления с issue/status; открытые тикеты требуют отдельной проверки актуального плана, блокеров и последнего комментария.
- На перепроверке 27-12 18:46 UTC число осталось **30 PR / 26 issues**; у всех 30 PR текущий `statusCheckRollup` сообщал `SUCCESS` на соответствующей вершине. SHA проверены для всех 30; у #342 актуальный SHA `9cd281a00aa9b8d2b0b0b12b889bb40499f9fe40`, у остальных состояние соответствует приведённому перечню открытых PR. `reviewDecision` и списки `reviews` пусты в ответе CLI для всех 30, поэтому независимое одобрение не подтверждено. Для PR жалоб зелёные проверки сами по себе не разрешают влитие: требуется независимый review и разрешение по § 12.
- В учёте также есть незавершённые поручения владельца, ожидающие внешнего решения/доступа; их нельзя считать закрытыми только потому, что связанный PR открыт или проверки зелёные.

## Незавершённая работа и следующий проход

1. Проверить branch-protection requirements и review каждого открытого PR по текущему SHA, а также связь с тикетом/status; не сливать жалобы без независимого review и разрешения по §12. На срезе 19:22 UTC GitHub `statusCheckRollup` был успешен у всех 30 перечисленных PR, но это не доказывает наличие требуемого approval.
2. Сначала обработать PR, которые блокируют поручения и исправляют текущие регрессии процесса: #342 (грязный pull), #337 (stale claim refs), #328 (pulse), #339/#358 (поезда), #363/#365 (гейты/sweep); решение по влитию — только после независимого review.
3. Для каждого открытого issue проверить все новые комментарии, фактический статус связанной работы и следующий безопасный шаг; блокеры GUI/Wine, прав доступа и решения владельца оставить явно заблокированными, не подменяя их догадками.
4. Проверить последние комментарии и связанные status-файлы всех 26 issues; открытый список и счётчик повторно сверены 27-12 18:46 UTC. #371 остаётся текущим поручением; #340 обновлён 26-12 и требует разбора недавней переписки/связанных PR.

## Приложение A — влитые PR за период

- 2026-11-15 — [#334](https://github.com/unxed/lunobot/pull/334) — Clarify safe recovery from a dirty shared clone
- 2026-11-06 — [#319](https://github.com/unxed/lunobot/pull/319) — Fix Claude weekly quota detection
- 2026-11-05 — [#307](https://github.com/unxed/lunobot/pull/307) — Цена хода: круг раннера без субагентов, меньше ходов, честные метрики токенов
- 2026-11-05 — [#306](https://github.com/unxed/lunobot/pull/306) — check_try: тикет в описании PR merge-коммита считается названным
- 2026-11-05 — [#301](https://github.com/unxed/lunobot/pull/301) — pulse: assert rounds-failing uses the final attempt
- 2026-11-05 — [#300](https://github.com/unxed/lunobot/pull/300) — Жалоба: check_prs.py — ложный [ждёт ответа] там, где ответить нельзя
- 2026-11-05 — [#299](https://github.com/unxed/lunobot/pull/299) — pulse: count retries once per logical round
- 2026-11-05 — [#297](https://github.com/unxed/lunobot/pull/297) — Жалоба: close_candidates выводит тикеты со status-файлом
- 2026-11-04 — [#296](https://github.com/unxed/lunobot/pull/296) — Жалоба: OpenCode — полный fallback чтения инструкции
- 2026-11-04 — [#295](https://github.com/unxed/lunobot/pull/295) — train.py: eject ставит Staging-Revert, чтобы нарезка ждала quick на откате
- 2026-11-04 — [#294](https://github.com/unxed/lunobot/pull/294) — Жалоба: writing — pr-body отправляет файл целиком, заголовок попадает в тело
- 2026-11-04 — [#292](https://github.com/unxed/lunobot/pull/292) — Жалоба: чтение инструкции первым действием в промптах раннеров
- 2026-11-04 — [#291](https://github.com/unxed/lunobot/pull/291) — train.py: tick называет причину, если поезд теряет проверки из-за нехватки hosted-раннера GitHub
- 2026-11-04 — [#290](https://github.com/unxed/lunobot/pull/290) — Жалоба: починить gate уведомления владельца
- 2026-11-04 — [#289](https://github.com/unxed/lunobot/pull/289) — Жалоба § 12: разнести manager.md и trains.md, чтобы круг раннера не читал лишнее (тревога пульса friction-repeats, трение read-instruction x3)
- 2026-11-04 — [#288](https://github.com/unxed/lunobot/pull/288) — complaint: § 2 --no-upstream до `--`; train.py не выдаёт сбой API за «нет ветки»
- 2026-11-04 — [#287](https://github.com/unxed/lunobot/pull/287) — complaint: раннер сам обновляется из main (read-instruction ×3 после #286)
- 2026-11-04 — [#286](https://github.com/unxed/lunobot/pull/286) — complaint: чтение в начале круга одним сообщением (read-instruction)
- 2026-10-31 — [#285](https://github.com/unxed/lunobot/pull/285) — train.py: don't merge a train into main while main's CI is running (#262)
- 2026-10-27 — [#284](https://github.com/unxed/lunobot/pull/284) — round: грязный общий клон учёта в начале сессии чистится по § 2, а не обходится
- 2026-10-27 — [#283](https://github.com/unxed/lunobot/pull/283) — round: что не писать в трения рефлексии (ci-wait и предписанное поведение)
- 2026-10-27 — [#282](https://github.com/unxed/lunobot/pull/282) — claims.py take --sign: автоматическая метка времени и id в строке захвата
- 2026-10-27 — [#278](https://github.com/unxed/lunobot/pull/278) — Жалоба: разрешить Луноботу-2 завершать digest активной тревоги friction-repeats
- 2026-10-27 — [#276](https://github.com/unxed/lunobot/pull/276) — Require a trains-module preflight before train.py commands
- 2026-10-27 — [#273](https://github.com/unxed/lunobot/pull/273) — journal.py: detect error-only OpenCode JSON logs
- 2026-10-27 — [#268](https://github.com/unxed/lunobot/pull/268) — runner: tell the round coordinator its hard cutoff
- 2026-10-27 — [#264](https://github.com/unxed/lunobot/pull/264) — runner: honor OpenCode quota reset before retrying
- 2026-10-27 — [#261](https://github.com/unxed/lunobot/pull/261) — ## Complaint #260: recognize documented Lunobot agent branches in check_prs
- 2026-10-27 — [#259](https://github.com/unxed/lunobot/pull/259) — OpenCode: launch long-running shell commands in background
- 2026-10-27 — [#256](https://github.com/unxed/lunobot/pull/256) — check_triage: fall back to complete numbered issue pages
- 2026-10-27 — [#251](https://github.com/unxed/lunobot/pull/251) — train.py:eject: диагностика неудачного revert без изменения refs
- 2026-10-27 — [#250](https://github.com/unxed/lunobot/pull/250) — Жалоба по § 12: unxed/vtui#207 отстал от main на 89 коммитов; при sync-конфликте `go.mod` с разными форками gogpu автору задали вопрос о разрешении. Это смешало техническое разрешение конфликта с политикой зависимостей владельца и породило повторное обсуждение: владелец сначала разрешил доступ к форку, затем отдельно запретил вливать произвольные форки и распорядился вести зависимости через собственные репозитории (unxed/lunobot#241: https://github.com/unxed/lunobot/issues/241#issuecomment-6324506094 и https://github.com/unxed/lunobot/issues/241#issuecomment-6327790008).

## Приложение B — открытые PR на срезе

- [#370](https://github.com/unxed/lunobot/pull/370) — sweep.py: preserve work directories with unpublished Git changes (`complaint/sweep-dirty-worktrees`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#368](https://github.com/unxed/lunobot/pull/368) — Complaint: document required fleet_watch arguments (`complaint/fleet-watch-once-node`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#367](https://github.com/unxed/lunobot/pull/367) — train.py: explain when `land` runs outside a project checkout (`complaint/train-land-context`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#365](https://github.com/unxed/lunobot/pull/365) — `sweep.py --number 2` repeatedly classified unxed/bp#234 as stale because it had no live claim and had not changed for 24 hours, even though `projects/bp/status/183.md` explicitly records the PR and forbids merging without independent review. The warning is a false positive that invites duplicate or unsafe work. (`complaint/sweep-respects-status`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#363](https://github.com/unxed/lunobot/pull/363) — The required `check_triage.py mcommander` gate repeatedly flagged upstream issue #494, although the project passport explicitly forbids triaging unrelated upstream tickets. This forced a choice between violating project scope and leaving the mandatory gate red. (`complaint/check-triage-scope-exceptions`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#361](https://github.com/unxed/lunobot/pull/361) — Clarify Search quota pacing for triage gates (`complaint/triage-search-quota`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#359](https://github.com/unxed/lunobot/pull/359) — Clarify resuming stale parked train steps (`complaint/parked-stale-branch`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#358](https://github.com/unxed/lunobot/pull/358) — train.py: dispatch full CI when a train has no run (`lunobot/pr/train-dispatch-fallback`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#355](https://github.com/unxed/lunobot/pull/355) — Clarify cross-repository try-it checks (`complaint/train-cross-project-try`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#354](https://github.com/unxed/lunobot/pull/354) — Make invalid `claims.py take` calls easier to correct (`complaint/claims-take-error-example`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#352](https://github.com/unxed/lunobot/pull/352) — Complaint: journal.py --since rejects ISO timestamps (`complaint/journal-since-iso`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#350](https://github.com/unxed/lunobot/pull/350) — [unxed/lunobot#349] Let tick bisect govulncheck failures (`complaint/bisect-govulncheck`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#348](https://github.com/unxed/lunobot/pull/348) — train.py: Ignore Touch on staging rollback commits (`complaint/transit-warn-staging-revert`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#347](https://github.com/unxed/lunobot/pull/347) — train.py: не отправлять поезд без diff с main (`complaint/train-empty-tree`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#346](https://github.com/unxed/lunobot/pull/346) — Respect shared GitHub search quota in round snapshots (`complaint/round-search-quota`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#344](https://github.com/unxed/lunobot/pull/344) — Document exact train.py health and covered commands (`complaint/train-cli-usage`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#342](https://github.com/unxed/lunobot/pull/342) — Make dirty accounting clone pull safe (`lunobot/pr/accounting-pull-dirty-guard`, updated 2026-12-24, draft=false); next: verify current required checks/review and disposition.
- [#341](https://github.com/unxed/lunobot/pull/341) — Guard the first queue read when the accounting clone is dirty (`complaint/round-dirty-queue-pull`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#339](https://github.com/unxed/lunobot/pull/339) — train.py: удерживать поезд после красной контрольной базы (`complaint/train-red-base-hold`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#337](https://github.com/unxed/lunobot/pull/337) — Жалоба: pruning stale claim refs перед pull (`complaint/claims-stale-tracking-refs`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#335](https://github.com/unxed/lunobot/pull/335) — Исправить пример fleet_watch.py в § 13.1 (`complaint/fleet-watch-once-flags`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#330](https://github.com/unxed/lunobot/pull/330) — Жалоба: сократить стоимость обязательного чтения инструкции — атомарная часть 1 (`complaint/read-instruction-round-snapshot`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#328](https://github.com/unxed/lunobot/pull/328) — pulse: deduplicate mirrored friction incidents (`complaint/pulse-duplicate-friction`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#326](https://github.com/unxed/lunobot/pull/326) — Жалоба: безопасный ввод строк для acct_line.py (`complaint/acct-line-text-file`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#320](https://github.com/unxed/lunobot/pull/320) — Жалоба: учитывать issues вне scope в TRIAGE (`complaint/triage-out-of-scope-issues`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#317](https://github.com/unxed/lunobot/pull/317) — runner: respect Claude weekly quota reset (`complaint/weekly-quota-backoff`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#311](https://github.com/unxed/lunobot/pull/311) — Жалоба: review жалоб в круге раннера — Лунобот-1 делает его сам (три жалобы висят без движения) (`complaint/runner-round-complaint-review`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#310](https://github.com/unxed/lunobot/pull/310) — Жалоба: claims.py take печатает последнюю запись status/<N>.md (тревога пульса friction-repeats) (`complaint/take-status-hint`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#309](https://github.com/unxed/lunobot/pull/309) — Жалоба: tools/acct_push.py — пуш коммита в учёт с повтором при гонке (тревога пульса friction-repeats) (`complaint/acct-push-retry`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.
- [#308](https://github.com/unxed/lunobot/pull/308) — check_try: «Пробуйте!» на коммит, откатанный в main, — преждевременное (`complaint/check-try-reverted-fix`, updated 2026-12-20, draft=false); next: verify current required checks/review and disposition.

## Приложение C — открытые issues на срезе

- [#371](https://github.com/unxed/lunobot/issues/371) — Отчёт о работе за последние два месяца (updated 2026-12-26, 0 comments; labels: none); next: inspect recent comments and linked work/status.
- [#364](https://github.com/unxed/lunobot/issues/364) — sweep.py should honor active status references before reporting stale PRs (updated 2026-12-14, 0 comments; labels: none); next: inspect recent comments and linked work/status.
- [#362](https://github.com/unxed/lunobot/issues/362) — TRIAGE gate should honor explicit project scope exclusions (updated 2026-12-14, 0 comments; labels: none); next: inspect recent comments and linked work/status.
- [#357](https://github.com/unxed/lunobot/issues/357) — train.py: dispatch full CI when a train PR has no run (updated 2026-12-16, 3 comments; labels: none); next: inspect recent comments and linked work/status.
- [#353](https://github.com/unxed/lunobot/issues/353) — Improve the `claims.py take` format rejection hint (updated 2026-12-03, 0 comments; labels: none); next: inspect recent comments and linked work/status.
- [#340](https://github.com/unxed/lunobot/issues/340) — Accounting pull still fails before dirty-clone safety can run (updated 2026-12-22, 20 comments; labels: none); next: inspect recent comments and linked work/status.
- [#338](https://github.com/unxed/lunobot/issues/338) — train.py: do not resend an unchanged train after a red base-control run (updated 2026-12-11, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#336](https://github.com/unxed/lunobot/issues/336) — Устранить повторяющийся отказ `git pull --rebase` при устаревших refs (updated 2026-11-19, 4 comments; labels: bug); next: inspect recent comments and linked work/status.
- [#327](https://github.com/unxed/lunobot/issues/327) — pulse.py: deduplicate mirrored friction records (updated 2026-12-12, 5 comments; labels: bug); next: inspect recent comments and linked work/status.
- [#324](https://github.com/unxed/lunobot/issues/324) — HX: continue with the next UTF-8 support slice after PR #76 (updated 2026-11-07, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#323](https://github.com/unxed/lunobot/issues/323) — fix-it-in-wine: понемногу — showcase на закрытой госпрограмме для Windows без альтернатив (выбор по спросу) (updated 2026-12-18, 28 comments; labels: none); next: inspect recent comments and linked work/status.
- [#322](https://github.com/unxed/lunobot/issues/322) — dllmgr: Far Manager 3 under Wine — Windows parity through tested fixes and a composed recipe (updated 2026-11-07, 2 comments; labels: none); next: inspect recent comments and linked work/status.
- [#321](https://github.com/unxed/lunobot/issues/321) — dllmgr: подхват — довести FastStone 8.5 под Wine 11.0 (PR unxed/dllmgr#12), если интерактивная сессия остановится (updated 2026-11-06, 0 comments; labels: none); next: inspect recent comments and linked work/status.
- [#318](https://github.com/unxed/lunobot/issues/318) — Create a fix-it-in-wine showcase issue for a high-demand government application (non-tax) (updated 2026-11-06, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#314](https://github.com/unxed/lunobot/issues/314) — dllmgr: прогнать ручную проверку И0 (spike/spike0.sh) на FastStone (updated 2026-11-06, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#313](https://github.com/unxed/lunobot/issues/313) — HX#76: доделать PR по замечаниям мейнтейнера (вынести UTF-8 в WC2UTF8.ASM, пометка об ИИ) (updated 2026-11-06, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#312](https://github.com/unxed/lunobot/issues/312) — Marwin, dllmgr, fix-it-in-wine — три отдельных репозитория; dllmgr и fix-it-in-wine начинать сейчас (updated 2026-11-06, 2 comments; labels: none); next: inspect recent comments and linked work/status.
- [#280](https://github.com/unxed/lunobot/issues/280) — faststone: продолжить и завершить работу в unxed/sandbox (updated 2026-12-03, 126 comments; labels: none); next: inspect recent comments and linked work/status.
- [#279](https://github.com/unxed/lunobot/issues/279) — Добавить в unxed/dn функцию resurrect, аналогичную возможностям far2l, f4 и недавно добавленной в blue-panels/mcommander. Определить существующий контракт и ожидаемое поведение по этим реализациям, затем реализовать совместимый вариант с тестами. (updated 2026-10-24, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#271](https://github.com/unxed/lunobot/issues/271) — Проверить красный CI в dosbox-x PR #6715 (updated 2026-10-23, 1 comments; labels: none); next: inspect recent comments and linked work/status.
- [#270](https://github.com/unxed/lunobot/issues/270) — Взять unxed/pureffi на обслуживание (updated 2026-10-24, 5 comments; labels: none); next: inspect recent comments and linked work/status.
- [#240](https://github.com/unxed/lunobot/issues/240) — tv3 — чистое происхождение (updated 2026-12-16, 15 comments; labels: none); next: inspect recent comments and linked work/status.
- [#216](https://github.com/unxed/lunobot/issues/216) — f4: спека far2l compatibility для двухпанельников + аудит dn и mcommander (unxed/f4#2115) (updated 2026-11-21, 19 comments; labels: none); next: inspect recent comments and linked work/status.
- [#214](https://github.com/unxed/lunobot/issues/214) — goWidgets: showcase — GUI для zipper по UX WinRAR (unxed/goWidgets#30), параллельно с pixy (updated 2026-10-23, 8 comments; labels: none); next: inspect recent comments and linked work/status.
- [#213](https://github.com/unxed/lunobot/issues/213) — bp: доработать safe-диалект (unxed/bp#56), затем учесть в переводе dn и fpide на bp (updated 2026-11-04, 4 comments; labels: none); next: inspect recent comments and linked work/status.
- [#29](https://github.com/unxed/lunobot/issues/29) — Вопросы владельцу (updated 2026-12-22, 43 comments; labels: none); next: inspect recent comments and linked work/status.

## Ограничения точности

GitHub list endpoints provide the open/merged inventory but do not establish mergeability or which checks are required. On 2026-12-27 19:07 UTC, all 30 open PRs still had only `SUCCESS` entries in `statusCheckRollup` at their listed head SHAs; `reviewDecision` and `reviews` were empty, and `mergeStateStatus` was `UNKNOWN` for all 30. This confirms neither required-check completeness nor independent approval. Do not infer that any PR is ready to merge. The 26 open issues still need a current last-comment/status review before their blockers or next actions can be called verified.
