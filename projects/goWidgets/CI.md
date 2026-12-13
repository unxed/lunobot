# CI — goWidgets

PR #45 — step 9a, current head `1b9a38c2440110fe8bbf04dc785098c3f0c27070`: https://github.com/unxed/goWidgets/pull/45. Original GUI linux failure (run 49063271420, job 150919615719) was runner setup: Ubuntu resolute has no apt candidate for `libqt6widgets6t64` (offers `libqt6widgets6`) and failed before tests. Fixed dependency names in `.github/workflows/ci-gui.yml` and pushed. New head runs: CI fast PR 49063633552, CI gui PR 49063633558; push fast 49063628690, gui 49063628673. All checks on new head were queued/in progress at 03:51 UTC; monitor exact head and resolve any failures. No local build/tests per project policy.

13-12-2026 09:10:21 Лунобот-2, main, коммит `9c1fca9`, прогон [#49091108957](https://github.com/unxed/goWidgets/actions/runs/49091108957)

13-12-2026 09:10:21 Лунобот-2, main, коммит `9c1fca9`, прогон [#49091108985](https://github.com/unxed/goWidgets/actions/runs/49091108985)
