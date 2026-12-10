# PRD — raw-issue-pull 顶层 help 与实现参数集对齐

## Goal

让 `freely --help` 顶层用法表中 `raw-issue-pull` 行与实现脚本 `sync/raw-issue-pull` 的真实参数集一致，消除「按 help 操作立即失败」的 dogfood 踩坑。

## 实现方案

1. 修改 `docs/system/workspace/scripts/runtime/freely` 第 1106 行：
   - 从：`freely raw-issue-pull --raw-key <key> [--project <abs_path>] [--target <dir>]`
   - 改为：`freely raw-issue-pull --raw-key <key> [--target <dir>] [--platform <github|gitee>]`
2. 新增测试 `docs/system/workspace/scripts/tests/test-raw-issue-pull-help-parity.py`：
   - 静态断言顶层 usage 行不含 `--project`、含 `--platform`
   - 端到端断言 `freely --help` 与 `freely raw-issue-pull --help` 声明的参数集一致
   - 回归断言 `--project` 仍按设计不被实现接受

## Dev-Loop Handoff

- 严格 TDD：先跑新测试确认 RED（基线含 `--project`），再改 help 行，再跑 GREEN。
- 不触碰 `cmd_raw_issue_pull` 分派、`sync/raw-issue-pull` 参数解析、protected-branch 守卫。
- 完成后在 test-pre-merge 工位重跑测试与回归，再走 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。
