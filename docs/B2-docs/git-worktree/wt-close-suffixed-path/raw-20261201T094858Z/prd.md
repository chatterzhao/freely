# PRD — I-20261201T094858Z-A

## Goal

修复 wt-close 在带后缀工位时读错路径（反推目录名）导致的收口阻断与 fail-open，统一以真实工位路径为真源。

## 实现方案

1. `wt-close` resolve 段 else 分支追加 `PROJECT_WORKTREE_PATH="$wt_path"` 与 `ISSUES_DIR="$PROJECT_WORKTREE_PATH/docs/B1-docs"`。
2. 新增 `tests/test-wt-close-suffixed-worktree-path.py`（AT-001 静态、AT-002 抽取块行为）。

## Dev-Loop Handoff

- 改动：wt-close（+2 行）、新增测试脚本。
- RED：AT-001 无覆盖赋值；AT-002 ISSUES_DIR 指向无后缀目录。
- GREEN：两者通过；force/platform-only 回退不变。
- 验收见 `verification/pre-tests.md`。
