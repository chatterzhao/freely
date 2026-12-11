# PRD — 合并门禁 PR 判定平台无关化

## Goal

让 `pr-merge-guarded` 在 gitee-primary（以及任意配置平台）项目中，只要目标分支存在对应 OPEN PR 就通过 PR gate，不再强制要求 GitHub PR；无 OPEN PR 或平台读取失败仍然拦截/fail-closed。

## 实现方案

1. `docs/system/workspace/scripts/sync/platform-adapter.py`
   - 新增 `pr_open_check(branch, platforms=None, lister=None)`：
     - 平台顺序：primary 优先，其余已配置平台随后；
     - 通过 `lister`（可注入，默认走 `_list_prs_for_handler(..., "open")`）读取 PR；
     - 仅保留 `head_ref == branch` 且 `state == open` 的 PR；
     - 返回 `{"found","matches","health","error"}`；读失败记 health/error，不作为「无 PR」。
   - CLI 新增 `pr-open-check <branch>`：found→exit 0，not found→exit 2，read error→exit 1。
2. `docs/system/workspace/scripts/worktree/pr-merge-guarded`
   - PR gate 先调用 `platform-adapter.py pr-open-check "$source_branch"`；found 则记录 `[MERGE-GUARD] PR gate: <platform> PR #<n> exists`；
   - adapter 不可用或 read error 时回退原 `gh pr list` 判定（向后兼容）；
   - 两者都未找到 OPEN PR 才 `no open PR found` 拦截。
3. 测试：
   - `docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py`（AT-001/002）
   - `docs/system/workspace/scripts/tests/unit/t-pr-merge-gitee-gate-01.sh`（AT-003）

## 边界 / 非目标

- 不改角色能力模型 `REQUIREMENTS`。
- 不改平台 PR 状态，不新增平台写入。
- 不移除 gh 回退；不跳过 PR gate。

## Dev-Loop Handoff

- 实现文件：platform-adapter.py、pr-merge-guarded（+ projection sync）。
- 验收：python 单测全绿；gitee-only OPEN PR 场景 gate pass；无 PR 场景 gate fail。
