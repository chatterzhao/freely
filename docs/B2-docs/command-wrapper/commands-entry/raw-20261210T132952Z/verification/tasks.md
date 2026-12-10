# Tasks: I-20261210T132952Z-A

- issue_id: I-20261210T132952Z-A
- issue_path: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md

## A1: 修正 bin/commands 的 git 文件模式
- [x] 使用 `git update-index --chmod=+x bin/commands` 将模式从 100644 改为 100755。
- [x] 断言 `git ls-files -s bin/commands` 以 100755 开头。

## A2: 加固 bin/freely 的 commands 分派
- [x] 将 `exec "$ROOT_DIR/bin/commands" "$@"` 改为 `exec bash "$ROOT_DIR/bin/commands" "$@"`。
- [x] 确认其它分派行未被改动。

## A3: 新增入口级回归测试并执行 RED→GREEN
- [x] 新增测试执行真实 `freely commands` 入口，断言 rc=0 且 JSON 含 total。
- [x] RED：修复前测试失败（rc=126）。
- [x] GREEN：修复后测试通过，并复跑既有 manifest 契约测试。
- [x] 在 test-pre-merge 工位同步改动并执行端到端验证。
