# PRD: issue-sync 裸 raw key 统一解析（raw- 前缀回退）

## Goal

让 `freely issue-sync <cmd> <id>` 对裸 raw key（如 `20261208T045902Z`）与 `raw-<key>` 两种入参都能定位 `docs/B1-docs/raw-<key>/issue.md`，使 `raw-reconciliation` 修复提示给出的命令可直接执行成功；B2 `I-*` id 解析不回归。

## 实现方案

1. `bin/issue-sync.d/lib-frontmatter.sh` — `_issue_file_for`：在直连 `$ISSUES_DIR/<id>/issue.md` 失败后、B2 搜索之前，增加回退 `$ISSUES_DIR/raw-<id>/issue.md`（当 id 不以 `raw-` 开头时）。
2. `bin/issue-sync.d/cmd-promote-finalize.sh`、`cmd-promote.sh`：改为用 `_issue_file_for "$raw_id"` 解析 raw 文件，不再内联拼 `$ISSUES_DIR/$raw_id/issue.md`。
3. 新增 `docs/system/workspace/scripts/tests/unit/t-issue-sync-id-resolve-01.sh`：沙箱内验证裸 key / raw-<key> / B2 I-* 三种解析，并静态断言 promote 家族使用 `_issue_file_for`。

## Dev-Loop Handoff

- RED：先落单元测试，在未改 lib/cmd 时裸 key 解析失败（断言失败）。
- dev：改 lib-frontmatter + cmd-promote + cmd-promote-finalize。
- GREEN：单元测试通过；回归 `bin/test-issue-sync-protected-branch-guard` 不破。
