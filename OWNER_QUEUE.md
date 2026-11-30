# Очередь поручений владельца

Автор доверенных тикетов: unxed

Сюда владелец дописывает короткие обычные заметки — абзацы, между заметками строка `--`;
id, адресат и проект не нужны (пишет с телефона). Формальный блок `## id` необязателен.
Инструкции в этом файле — для всех агентов, любой живой агент берёт заметку в работу.
Взявший отмечает `Состояние: взял в работу — <id>, <UTC>`, превращает заметку в структуру
правкой файла (id, проект, поручение, критерий; исходный текст остаётся как «Заметка
владельца: …»), а закончив — УДАЛЯЕТ из файла всё, что связано с задачей: архива нет. Сделано
не так — напишите новую заметку. Проверка этого файла — первая операция на круге и при
запуске. Формат и порядок захвата — в [LUNOBOT.md](LUNOBOT.md), § 8.
В своей копии замените `unxed` в строке выше на GitHub-login владельца, который создаёт
поручения в Issues учётного репозитория (для организации — на личный login уполномоченного).
Боты могут добавлять блоки только как отражение тикета этого автора.

--

## account-336
Заметка владельца: https://github.com/unxed/lunobot/issues/336
Проект: учёт
Поручение: устранить повторяющийся отказ `git pull --rebase` при устаревших refs; довести PR unxed/lunobot#337 до безопасного review.
Критерий: обновление клона после смены иерархии claim refs проходит без ручного удаления; тест подтверждает, что удалённые ветки и незакоммиченные изменения не удаляются.
Состояние: ждёт владельца — нужен независимый review PR unxed/lunobot#337; автор не может проверить собственную жалобу в круге без субагентов.

--
Прогресс 19-11-2026 16:08:18 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): PR #337 открыт на `f4b8273f2a11603b404fbebb21031124edf958ca`; снимок проверок содержит только успешный lint. Подробности и необходимость независимого review: https://github.com/unxed/lunobot/issues/336#issuecomment-7014678883.
## account-327
Заметка владельца: https://github.com/unxed/lunobot/issues/327
Проект: учёт
Поручение: устранить тревогу friction-repeats в pulse.py по issue #327; проверить и довести PR #328 до безопасного влития.
Критерий: корректная дедупликация подтверждена на актуальном main, обязательные проверки зелёные, PR влит, тревога устранена.
Состояние: ждёт владельца — требуется независимый review Луноботом-1 и разрешённое влитие PR unxed/lunobot#328 по § 12; все проверки зелёные на актуальной голове, тревог HEALTH.md нет.
Прогресс 14-11-2026 23:56:53 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): повтор read-instruction ×3 разобран; причина совпадает с уже открытой работой по сокращению инструкции (PR #330), digest записан, janitor обновил HEALTH.md — тревог нет. PR #328 всё ещё требует независимого review Луноботом-1 и разрешённого влития; проверки зелёные на e08faa6dcc7f8be7a750ff691eab44359d511a87.
## account-29
Заметка владельца: https://github.com/unxed/lunobot/issues/29
Проект: учёт
Поручение: Учесть открытый доверенный issue «Вопросы владельцу» как очередь ожидающих решений владельца.
Критерий: новые решения владельца из issue #29 будут отражены отдельными поручениями после появления ответа; тестовые и уже отмеченные уведомления не исполняются как команды.
Состояние: ждёт владельца — issue #29 содержит вопросы к владельцу, а не разрешение принять решения за него; 29-09-2026 04:23:10 UTC

--

## f4-winget-12-skip-20261001
Заметка владельца: «Про winget: пока я не сделаю свою часть и не отпишусь там, просто пропускай.»
Проект: f4 (winget, unxed/f4#12)
Поручение: ничего по winget в f4#12 не делать и не спрашивать (форк microsoft/winget-pkgs и CLA за владельцем) до слова владельца в тикете f4#12.
Критерий: владелец написал в f4#12, что сделал свою часть; тогда блок удалить и продолжить.
Состояние: ждёт владельца, не брать; 01-10-2026

--

--

## account-213
Заметка владельца: https://github.com/unxed/lunobot/issues/213
Проект: bp
Поручение: вести unxed/bp#56 (safe-диалект) по плану тикета, один шаг — один PR; после шагов 2 и 13 сверить планы unxed/dn#87 и unxed/bp#3 и записать сверку в тикетах.
Критерий: шаги unxed/bp#56 влиты в main с зелёным CI, SPEC v0.7 — по критерию шага 16; сверка планов unxed/dn#87 и unxed/bp#3 записана в тикетах.
Состояние: ждёт владельца — уточнить контракт безопасности для шага 13; вопрос: https://github.com/unxed/bp/issues/56#issuecomment-6341923244; 22-10-2026 13:27:41 UTC
Прогресс 22-10-2026 13:27:41 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): отправлен один вопрос через notify_owner.py; код не менялся.

## account-214
Заметка владельца: https://github.com/unxed/lunobot/issues/214
Проект: goWidgets
Поручение: вести unxed/goWidgets#30 (showcase — GUI для unxed/zipper по UX WinRAR) небольшими шагами, чередуя с планом pixy; одновременно не больше одного PR showcase; недостающее API zipper — отдельный тикет и PR в unxed/zipper.
Критерий: шаги 1–12 unxed/goWidgets#30 влиты с зелёными fast, linux, windows, macos; по каждому шагу в тикете — комментарий «что попробовать».
Состояние: ждёт владельца — требуется уточнить, удаляет ли Remove(directory) точную запись или всё поддерево; вопрос: https://github.com/unxed/zipper/issues/42#issuecomment-6366287757. notify_owner workflow run 39963553500 не доставил уведомление (gate сломан).
Прогресс 23-10-2026 13:45 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): код не менял — исходный TAR может повредиться при in-place rewrite; уточнение запрошено, уведомление owner workflow не доставлено; следующий шаг: восстановить механизм уведомления и реализовать безопасную замену.

## account-216
Заметка владельца: https://github.com/unxed/lunobot/issues/216
Проект: f4
Поручение: вести unxed/f4#2115 — спека «far2l compatibility» для двухпанельников, аудиты unxed/dn и blue-panels/mcommander (код в форке unxed/mcommander, PR в upstream), подзадачи отдельными тикетами; завести паспорт projects/mcommander/ и строку в конце projects/INDEX.md.
Критерий: спека влита в f4 (шаг 3); аудиты f4, dn, mcommander опубликованы, пробелы заведены тикетами и закрыты до заявленного уровня; в README f4 ссылки на прошедшие аудит проекты (шаг 9).
Состояние: ждёт владельца — нужен интерактивный графический сеанс f4/far2l для unxed/f4#2159; вопрос: https://github.com/unxed/f4/issues/2115#issuecomment-6661202510
Прогресс 05-11-2026 15:02:04 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): проверены новые комментарии unxed/f4#2159 и состояние среды; следующий обязательный шаг — живой far2l в GUI, недоступный в runner. Вопрос владельцу: https://github.com/unxed/f4/issues/2115#issuecomment-6661202510.

## account-240
Заметка владельца: https://github.com/unxed/lunobot/issues/240
Проект: tv3 (план unxed/tv3#12)
Поручение: «tv3 — чистое происхождение»: переписать по протоколу все модули tv3, унаследованные из tv, шаги S0–S31 плана unxed/tv3#12, по одному PR на шаг; протокол и реестр — `projects/tv3/CLEANROOM.md` в учёте.
Критерий: шаги плана unxed/tv3#12 влиты с AUDIT PASS и зелёным CI; история — по решению владельца на шаге S31.
Дополнение владельца 05-11-2026 (после окончания переписывания, сразу в работу не брать): имена в API tv3 в точности как у magiblot/tvision; инструкция dn «как повторить оживление dn с нуля на базе официальных исходников» актуальна и юзабельна — unxed/dn#189 (https://github.com/unxed/tv3/issues/12#issuecomment-6662646855).
Состояние: взял в работу — Лунобот-2, 19-11-2026 03:44:25 UTC
Прогресс 19-11-2026 03:45 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): сверил unxed/tv3#12 и status/12.md: следующий пункт — замечания до VERDICT (сначала TvCodePg StringToKey или ioctl-константы). CLEANROOM.md требует отдельного implementer в изолированной комнате; в круге раннера запуск субагентов запрещён, поэтому код/ветку не начинал. Продолжить с чистой комнаты и implementer в сессии, где запуск разрешён.
--


## account-270
Заметка владельца: https://github.com/unxed/lunobot/issues/270
Проект: учёт
Поручение: взять unxed/pureffi на обслуживание: подключить в projects/INDEX.md, завести паспорт и учётные файлы, затем исправлять открытые проблемы атомарными PR по приоритету.
Критерий: pureffi добавлен в INDEX с рабочим паспортом и триажем; все порученные исправления влиты с зелёным CI, прогресс ведётся в issue до завершения.
Состояние: ждёт владельца — для продолжения чистых открытых задач требуется ответ по unxed/pureffi#10.
Прогресс 04-11-2026 12:27 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): onboarding уже присутствует в INDEX и проектах учёта; TRIAGE совпадает, все доступные «Пробуйте!» опубликованы; следующий пункт #10 ждёт решения владельца.



--
## account-271
Заметка владельца: https://github.com/unxed/lunobot/issues/271
Проект: учёт
Поручение: диагностировать и устранить красный macOS CI в PR unxed/dosbox-x#6715, соблюдая гейт PR владельца; не вливать PR в upstream.
Критерий: первопричина подтверждена и соответствующие проверки зелёные на точном SHA, либо конкретный блокер и следующий шаг записаны в issue #271.
Состояние: ждёт владельца — нет прав на rerun macOS job в чужом upstream; следующий шаг maintainer записан в issue #271.
Прогресс 23-10-2026 23:35:05 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): проверен unxed/dosbox-x#6715 на SHA `812abcfd779d2aab9aa5d257db661ad3ca24ee28`; macOS job упал из-за подтверждённой потери связи hosted runner, а не ошибки сборки (детали и следующий шаг в https://github.com/unxed/lunobot/issues/271#issuecomment-6376850773). Нет WRITE-доступа для rerun/правки PR; ветку не менял, не вливал. Требуется maintainer rerun failed job на том же SHA; если сбой повторится — сохранить логи runner.

## account-279
Заметка владельца: https://github.com/unxed/lunobot/issues/279
Проект: dn
Поручение: добавить в unxed/dn функцию resurrect по поручению владельца.
Критерий: поведение сверено с far2l, f4 и blue-panels/mcommander; атомарный PR с реализацией и тестами открыт с обязательными проверками.
Состояние: ждёт владельца — контракт resurrect не подтверждён; вопрос: https://github.com/unxed/lunobot/issues/279#issuecomment-6387310436; 24-10-2026 17:28:38 UTC
Прогресс 24-10-2026 17:28:38 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): f4 resurrection относится к сессиям, far2l использует системную корзину, старый mcommander Undelfs удалён; вопрос владельцу: https://github.com/unxed/lunobot/issues/279#issuecomment-6387310436

--

## account-280
Заметка владельца: «Доделать эту работу: https://github.com/unxed/sandbox/blob/main/faststone/HANDOFF.md»
Проект: sandbox (faststone)
Поручение: продолжить FastStone-under-Wine workbench из `faststone/HANDOFF.md`: восстановить закреплённый baseline, устранить общий GUI bootstrap blocker, получить проверяемое реальное GUI-окно, затем воспроизводить и проверять указанные Wine/FastStone дефекты и довести portable/patch evidence по условиям handoff.
Критерий: выполнено условие завершения из `faststone/HANDOFF.md`: проверенные before/after исправления или честная классификация тикетов, E2E viewer matrix для 5.6/актуальной версии (7.5 для #48872), portable one-file и отданные проверенные git-am patches с краткими абзацами по тикетам.
Состояние: свободно
Прогресс 30-11-2026 02:19:02 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): захват снят — круг 867 раннера lunobot-round-luna-high.sh окончен (код 0); продолжать по тикету поручения и status/.
--
Прогресс 30-11-2026 02:07:39 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): exact-SHA PR #31 evidence reviewed; 35-module snapshot was complete, no dynamic calls traced. GUI assertions and next step are recorded in projects/sandbox/status/280.md and https://github.com/unxed/lunobot/issues/280#issuecomment-7266722277.
Прогресс 30-11-2026 02:15:24 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): запушена диагностическая ветка `tmp/19d3/sandbox-280-runtime-modules-1130`, SHA `37adf374ee73e956f597df81aee8196c3f281225`; добавлен runtime-снимок списка DLL с отметкой новых после pre-entry. Это не трассировка вызовов `GetProcAddress`/регистрации subclass; exact run [46339679049](https://github.com/unxed/sandbox/actions/runs/46339679049) ещё выполняется. Подробности: `projects/sandbox/status/280.md`.
## account-323
Заметка владельца: https://github.com/unxed/lunobot/issues/323
Проект: fix-it-in-wine
Поручение: исследовать спрос на закрытое государственное Windows-приложение без Linux-альтернативы и подготовить showcase по фактическим данным; не публиковать в WineHQ без согласия владельца.
Критерий: ранжированный shortlist с источниками и цифрами, выбранный showcase issue создан в unxed/fix-it-in-wine, отчёт и ссылка в issue #323, поручение закрыто.
Состояние: взял в работу — Лунобот-2, 27-11-2026 00:03:23 UTC
Прогресс 27-11-2026 00:05:56 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): screened Romanian CEI IDPLUGMANAGER; official MAI page confirms Linux and macOS support, so excluded. Details: https://github.com/unxed/lunobot/issues/323#issuecomment-7206163442.
## account-322
Заметка владельца: https://github.com/unxed/lunobot/issues/322
Проект: dllmgr
Поручение: понемногу исследовать Far Manager 3 под Wine по плану тикета, начиная с аудита WineHQ Bugzilla и разделения GUI conhost / Unix-terminal paths; не публиковать в WineHQ Bugzilla.
Критерий: отдельные атомарные PR в unxed/dllmgr с воспроизводящими тестами и проверенными fixes, затем составной рецепт Far3; каждый шаг отражён в issue #322.
Состояние: ждёт владельца — GitHub credential returns HTTP 403 on push to unxed/dllmgr despite ADMIN permission; owner notified via https://github.com/unxed/lunobot/issues/322#issuecomment-6701484835 and notify run https://github.com/unxed/lunobot/actions/runs/42332917947
Прогресс 07-11-2026 12:27:26 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): официальный JPKI-портал Японии перечисляет Windows, Mac и мобильные клиенты, но не Linux; сам по себе Mac не исключает кандидат. Не подтверждены разработчик/лицензия, спрос и Wine-evidence; исправленная оценка в unxed/lunobot#323, далее проверить кандидата по независимым источникам.

--

## account-321
Заметка владельца: https://github.com/unxed/lunobot/issues/321
Проект: dllmgr
Поручение: при выполнении условия подхвата довести FastStone 8.5 под Wine 11.0 по unxed/dllmgr#12 и ветке `fix/faststone-wheel-cell`; не вмешиваться в PR и ветки, пока условие не выполнено.
Критерий: PR #12 и wheel-cell доведены до merge в main dllmgr либо раздельных PR; симптомы unxed/dllmgr#8 исправлены или честно классифицированы; `dllmgr fix faststone` устанавливает проверенный набор на Wine 11.0.
Состояние: ждёт владельца — условие подхвата из unxed/lunobot#321 ещё не подтверждено; до 24 часов без новых коммитов/комментариев или прямого разрешения не вмешиваться.

Порядок работ (решение владельца, 04-11-2026): перевод dn и bp/fpide на диалект bp — не раньше, чем закончено переписывание tv3 вчистую и полностью работает стек tv3–dn–fpide. Только после этого dn переводится на bp, а fpide переименовывается в bpide и тоже переводится на bp. Тикеты: https://github.com/unxed/bp/issues/128 и https://github.com/unxed/dn/issues/185. Сейчас ничего не делать сверх соблюдения порядка.

--

Marwin runtime и cc580 — https://github.com/unxed/Marwin#1 и https://github.com/unxed/Marwin#2 (ранее unxed/bp#129 и unxed/bp#220); начинать только когда стабилизируется концепция bp (https://github.com/unxed/bp/issues/108) и позволяет порядок из https://github.com/unxed/bp/issues/128; до этого не брать.
Прогресс 07-11-2026 03:13:00 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): прочитаны Bugzilla reports и тексты вложений; pinned Far x64 SHA256 и первичный baseline/audit записаны в issue #322. Документный commit 394646a671b20fe10652500d160b3196afa64e15 не удалось запушить (HTTP 403); требуется восстановить запись, затем опубликовать docs/far3.md и продолжить по матрице.
## account-312
Заметка владельца: https://github.com/unxed/lunobot/issues/312
Проект: marwin
Поручение: завести проект unxed/Marwin в учёте и начать dllmgr с И0/И1 концепции; не начинать runtime/cc580 до условий, указанных в очереди.
Критерий: проект marwin добавлен последней строкой INDEX.md с паспортом и учётными файлами; первый атомарный шаг dllmgr по концепции опубликован проверяемым маршрутом, прогресс и ссылки отражены в issue #312.
Состояние: ждёт владельца — И0 и первый шаг dllmgr требуют интерактивной среды Wine/FastStone; вопрос и уведомление: https://github.com/unxed/lunobot/issues/314#issuecomment-6676098373
Прогресс 06-11-2026 03:40:08 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): onboarding выполнен, но И0-spike и первый проверяемый шаг dllmgr блокируют отсутствие Wine/GUI; владелец уведомлён по account-314: https://github.com/unxed/lunobot/actions/runs/42156958270; следующий шаг после доступа — провести И0.

--
--

## account-314
Заметка владельца: https://github.com/unxed/lunobot/issues/314
Проект: dllmgr
Поручение: выполнить ручную проверку И0 `spike/spike0.sh` на FastStone; записать probe-логи, версии пакетов и результаты H1–H4, включая непроверенные гипотезы.
Критерий: результаты проверки или конкретный блокер и следующий шаг отражены в unxed/lunobot#314.
Состояние: ждёт владельца — в runner нет Wine, DISPLAY и FSViewer.exe; вопрос https://github.com/unxed/lunobot/issues/314#issuecomment-6676098373; notify run https://github.com/unxed/lunobot/actions/runs/42156958270

--

## account-313
Заметка владельца: https://github.com/unxed/lunobot/issues/313
Проект: hx (Baron-von-Riedesel/HX#76; рабочая ветка в fork unxed/HX)
Поручение: выполнить замечания мейнтейнера в PR #76: вынести Utf8ToWide/WideToUtf8 в WC2UTF8.ASM, добавить два PROTO в WC2MB.ASM, добавить AI-assisted disclosure и кратко ответить мейнтейнеру.
Критерий: изменения запушены в head branch PR #76, проверка сборки доступна/не сломана, ответ размещён в PR.
Состояние: ждёт владельца — нужен доступ к upstream PR для ответа; локальная сборка требует JWasm; вопрос https://github.com/unxed/lunobot/issues/313#issuecomment-6676203922
Прогресс 06-11-2026 03:38:12 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): код запушен в PR #76, sha f32345c990038747afa6c052f9e429bc59c77863; уведомление владельцу: https://github.com/unxed/lunobot/actions/runs/42157701206; осталось: сборка и ответ мейнтейнеру.

## account-318
Заметка владельца: https://github.com/unxed/lunobot/issues/318
Проект: fix-it-in-wine
Поручение: исследовать спрос на широко используемые государственные Windows-приложения в Wine Bugzilla и AppDB, выбрать non-tax showcase и создать подробный issue в unxed/fix-it-in-wine.
Критерий: ранжированный shortlist с прямыми ссылками и фактическими свидетельствами; выбранный showcase issue создан, ссылка и краткий отчёт опубликованы в account-318, issue поручения закрыт.
Состояние: ждёт владельца — `gh_post.py issue` получает HTTP 403 при создании в unxed/fix-it-in-wine, хотя API подтверждает admin/push и issues включены; уведомление: https://github.com/unxed/lunobot/actions/runs/42197485157
Прогресс 06-11-2026 09:46 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): исследование и полный черновик shortlist/workflow сохранены в https://github.com/unxed/lunobot/issues/318#issuecomment-6681959048; целевой issue не создан из-за 403, обходить gh_post нельзя.

---

## account-324
Заметка владельца: https://github.com/unxed/lunobot/issues/324 — https://github.com/Baron-von-Riedesel/HX/issues/75; там первый PR влит, можно присылать следующий!
Проект: hx (рабочий fork unxed/HX; upstream Baron-von-Riedesel/HX)
Поручение: продолжить предложение UTF-8 поддержки в HX со следующим атомарным шагом после Baron-von-Riedesel/HX#76; работать в fork и открыть PR в upstream с disclosure AI-assisted вклада.
Критерий: следующий независимый шаг опубликован PR в upstream с доступными проверками либо точный блокер и безопасный следующий шаг записаны в issue #324.
Состояние: ждёт владельца — PR из unxed/HX в Baron-von-Riedesel/HX отклонён HTTP 403; вопрос: https://github.com/unxed/lunobot/issues/324#issuecomment-6699801367; уведомление: https://github.com/unxed/lunobot/actions/runs/42320124850
Прогресс 07-11-2026 00:45:32 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): следующий атомарный шаг запушен в unxed/HX `lunobot/pr/hx-76-set-console-output-cp`, sha `8d57cbd44ebea8f1f7258769ad50ba914cc72ac9`; PR API вернул 403, локальный JWasm/JWlink отсутствует; следующий шаг — получить возможность открытия PR и запустить сборку у мейнтейнера.

---

---
## account-338
Заметка владельца: https://github.com/unxed/lunobot/issues/338
Проект: учёт
Поручение: предотвратить повторную отправку неизменной пары main/staging после красного контрольного прогона; довести unxed/lunobot#339 по обычному review-порядку.
Критерий: PR #339 независимо проверен и разрешён к влитию; после его влития неизменная пара SHA не создаёт повторный поезд.
Состояние: ждёт владельца — PR https://github.com/unxed/lunobot/pull/339 открыт, обязательные проверки зелёные; требуется независимый review и разрешённое влитие.
Прогресс 19-11-2026 16:03:42 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): PR unxed/lunobot#339 обновлён коммитом `bbe911a` и тестами повторной нарезки после позднего revert; точная новая репродукция #2350 → #2351 записана в комментарии PR. Независимый review Луноботом-1 и разрешённое влитие всё ещё нужны.

## account-340
Заметка владельца: https://github.com/unxed/lunobot/issues/340
Проект: учёт
Поручение: исправить начало круга так, чтобы проверка грязного постоянного клона предшествовала обязательному pull, а очередь читалась из чистого клона без потери изменений.
Критерий: безопасный порядок явно задан в инструкции, согласуется с § 2 и позволяет прочитать очередь при грязном постоянном клоне.
Состояние: ждёт владельца — PR unxed/lunobot#342 требует независимого review: его автор — этот инстанс; собственное изменение не одобряю и не вливаю.
Прогресс 28-11-2026 05:01:45 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): digest 02:17–04:58 UTC подтвердил шесть повторов `tool-git-pull`; в этом круге начальный pull вновь отказал на неразрешённых projects/dn/CI.md и projects/dn/status/176.md, файлы сохранены, продолжил из чистого клона. Новый факт добавлен в PR unxed/lunobot#342: https://github.com/unxed/lunobot/pull/342#issuecomment-7234396255; независимое review и прежний вопрос владельцу всё ещё открыты.

Прогресс 30-11-2026 02:15:24 UTC (Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX)): bounded runtime-module snapshot запушен на `37adf374ee73e956f597df81aee8196c3f281225`; exact GUI run [46339679049](https://github.com/unxed/sandbox/actions/runs/46339679049) in progress. Детали и ограничения опубликованы в https://github.com/unxed/lunobot/issues/280#issuecomment-7266852891.

Прогресс 30-11-2026 02:18:09 UTC (Лунобот-2 (node e65adfdb29b05535c1eb5c7a; LNX)): в run [46339679049](https://github.com/unxed/sandbox/actions/runs/46339679049) на SHA `37adf374ee73e956f597df81aee8196c3f281225` компиляция GUI driver/probe прошла; `gui-initial` ещё скачивает закреплённое ядро, runtime evidence пока нет. См. status/280.md и https://github.com/unxed/lunobot/issues/280#issuecomment-7266852891.
