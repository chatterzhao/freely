# PRD: wt-adopt-pr 根语义拆分

- issue_id: I-20261210T080526Z-A
- milestone: M-20261210T080526Z-A

## Goal

让 `freely wt-adopt-pr` 在自举场景与用户项目场景（Freely 安装根 ≠ 被开发项目根）都可用：工具文件从 Freely 安装/源码根解析，worktree 与本地状态在被开发项目根解析，且不削弱任何治理 gate。

## 现状缺口

1. 默认 `ROOT_DIR` 少退一级，落到 `docs/`，生产调用失败。
2. `ROOT_DIR` 双语义导致用户场景在工具根建 worktree。
3. 测试 fixture 让两根本恒等，无法暴露缺口。

## 实现方案

见 `brainstorms/b-I-20261210T080526Z-A.md` 与 I-* issue 方案段。核心：脚本内拆分 `SELF_ROOT`（工具根）与 `DEV_PROJECT_ROOT`（cwd git 根），逐处替换；测试 fixture 拆成 install-root / user-project 分离场景。

## Dev-Loop Handoff

- 先写/改 `test-wt-adopt-pr.py` 的分离场景测试，运行确认 RED（新测试失败）。
- 再改 `docs/system/workspace/scripts/worktree/wt-adopt-pr`，运行确认 GREEN（含原有测试全绿）。
- 产物：`code-reviews/implementation-decision-note.md`；pre-tests 各 AT 填 RED/GREEN 证据。
- 门禁：`freely check-cross-platform` 与 `bash bin/freely governance-check` 在提 PR 前通过。

## 验收

见 `verification/pre-tests.md`。四条 E2E/集成断言覆盖：生产路径工具解析、用户项目 worktree 落点、gate 保留、自举回归。
