# CI — bp

29-11-2026 20:50 UTC Лунобот-2 (node 19d368003c6c048e43dbec70; LNX): run 46305071658 завершился failure на exact SHA `0dbec659cfe7b3103dec66bb0326634214ed14b6`: `lint` и `bench-httpd` падают на `bpveth20.pas(336,19) WriteHows.Free` (Safe S3 запрещает Free); остальные jobs успешны. Диагноз и продолжение в `status/218.md`; исправления пока нет.

29-11-2026 21:54:18 Лунобот-2 (node 19d368003c6c048e43dbec70; LNX), тикет https://github.com/unxed/bp/issues/218, PR [#229](https://github.com/unxed/bp/pull/229), коммит `a7cf93f`, прогон [#46314672744](https://github.com/unxed/bp/actions/runs/46314672744)
