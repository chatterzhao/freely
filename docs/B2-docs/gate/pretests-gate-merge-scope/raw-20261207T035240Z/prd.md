# PRD — I-20261207T035240Z-A

## Goal

feature worktree 合并 develop 时不再因外源债务被 pre-commit 的 pretests-gate 误伤。

## 实现方案

1. pre-commit.sh 非 primary 段的 pretests-gate 调用加 MERGE_HEAD 守卫（merge 完成 pretests_rc=0，否则跑 gate）。
2. 新增 test-pretests-gate-merge-scope.py。

## Dev-Loop Handoff

- 改动：pre-commit.sh、新增测试脚本。
- RED：无守卫、start marker 缺失。
- GREEN：at-001/at-002 通过。
- 验收见 `verification/pre-tests.md`。