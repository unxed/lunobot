# Красный поезд f4 #2409 — откат выполнен

## Состояние

03-12-2026 17:28:24 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): бисект подтвердил виновника `172ab2841` (#2407). Падения `TestActionCreateLink_Flow` на Darwin/arm64 и Windows/amd64 вызваны строковым сравнением канонического symlink target с исходным путём (`/private` против `/var`; длинный Windows path против 8.3 alias), а не дефектом вычисления относительной ссылки. Автоматический `train.py eject` безопасно остановился из-за конфликтов `internal/app/actions.go` и `actions_test.go`; вручную удалён виновный функциональный diff с сохранением поздних staging-изменений, commit `996090ed6b2c8bab5ddd0866111c1f8b38c30653` запушен в `lunobot/staging` с `Staging-Revert:`. PR [unxed/f4#2409](https://github.com/unxed/f4/pull/2409) закрыт `train.py close-train`. Новый staging quick [run 47161511894](https://github.com/unxed/f4/actions/runs/47161511894) при последней проверке `in_progress`; health ещё сообщает застой main, поэтому инцидент не закрыт.

## Осталось

После завершения quick запустить следующий `tick-all`, чтобы нарезать оставшиеся исправления без #2407 и проверить продвижение main. Исправленная часть #2407 и точные sandbox прогоны записаны в `status/2407.md`; не опрашивать CI в цикле.
