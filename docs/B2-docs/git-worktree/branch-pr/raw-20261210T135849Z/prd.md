# PRD: pr-create-guarded 参数接口统一

- issue_id: I-20261210T135849Z-A
- milestone: M-20261210T135849Z-A

## Goal

让 `pr-create-guarded` 真正解析公开契约声明的 `--title/--body/--base` flags，同时保留位置参数回退，消除「按帮助调用即失败」的接口偏差。

## 现状与根因

- `docs/system/workspace/commands.md:120` 声明 `[--title <title>] [--body <body>] [--base <branch>]`。
- `docs/system/workspace/scripts/worktree/pr-create-guarded:8` 脚本头同款声明。
- `pr-create-guarded:28-30` 用 `title="${1:-}"; body="${2:-}"; base="${3:-develop}"` 读位置参数，与声明不一致。
- `:560` 把 `$title`/`$body` 交给 `guarded-pr-update`，解析错会传到平台。

## 实现方案

Option A：在 `:28-30` 用 `while/case` 解析三种 flags 及等号形式，位置参数收集后回退填充；默认值不变；flags 优先于位置参数。

## Dev-Loop Handoff

- 先写 `docs/system/workspace/scripts/tests/test-pr-create-flags.py` 并确认 RED（统一解析标记不存在）。
- 再在 `pr-create-guarded` 中加入带固定标记的解析块，使测试 GREEN。
- 跑既有测试与 `freely check-cross-platform`。
- 证据写入 `verification/test-evidence/`；pre-tests.md 全部 green/pass。
