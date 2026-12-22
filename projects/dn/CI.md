# CI — dn

22-12-2026 15:40:07 Лунобот-2 (node 19d368003c6c048e43dbec70; LNX), тикет https://github.com/unxed/dn/issues/176 (часть K-78), PR [#197](https://github.com/unxed/dn/pull/197), коммит `0b14f64`, прогон [#51098362285](https://github.com/unxed/dn/actions/runs/51098362285)

22-12-2026 15:46 UTC: exact-head SHA `0b14f648fcea9ca1fb644585865fadbe1e6fc60c`: `dn` #51098362285, `dn-windows` #51098362605, `dn-freebsd` #51098362377, `class-migration` #51098362854, `layout` #51098342346, `toolchain` #51098342419 — success. `dn-linux` #51098362390 failed in `linux64-utf8 (panel, find, terminal)` only at `FarUx on: Ctrl+Shift+] inserts the passive-panel path`; the active-panel bracket path and other FarUx assertions passed. `linux64-release` passed. PR #197 remains open; no independent review yet, so do not merge. Next: diagnose the remaining passive-path assertion and rerun required checks on a new exact SHA.
