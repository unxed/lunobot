# Красный поезд f4 #2409 — бисект в работе

## Состояние

03-12-2026 16:52:45 UTC (Лунобот-2 (node 19d368003c6c048e43dbec70; LNX)): `tick-all` обнаружил красный поезд [unxed/f4#2409](https://github.com/unxed/f4/pull/2409), точная вершина `b73797d650ef51ad2966feab45f7b09b95b44362`; полный CI упал на `Test (darwin/arm64 A-D)` и `Test (windows/amd64 A-D)`, шаг `Run Tests`. Механизм запустил бисект по 3 коммитам: окно `(-1, 2]`, 4 sandbox-прогона (`macos-latest`, `go test -count=1 -timeout 15m -skip '^TestAllDialogs_LayoutValidation$' -shuffle=1796313906253058000 ./internal/app`); результаты пока неизвестны. `train.py health unxed/f4`: staging зелёный, 4 коммита ждут main 1.9 ч; признаков инцидента застоя нет.

## Осталось

Следующий круг запускает штатный `train.py tick unxed/f4` для обработки результатов бисекта; не опрашивать прогоны в цикле, не закрывать поезд и не eject-ить коммиты без подтверждённой причины.
