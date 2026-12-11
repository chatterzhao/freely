# PRD: init 复用 tooling sync（抽取补偿行数）

- issue_id: I-20261210T082550Z-A
- milestone: M-20261210T082550Z-A

## Goal

让 `freely init` 在完成初始化前把自由工作流的工具目录（`bin`、`docs/system/workspace/scripts`、`docs/system/workspace/agents`）同步进新项目，从而新项目 init 后即可用，消除「init 报 complete 却缺 tooling」的效率断点。

## 现状与根因

- `docs/system/workspace/scripts/runtime/freely:6273` 定义了 `sync_project_tooling_from_source`（复制 config + bin/scripts/agents + agent-roles + agent-table 绑定）。
- 全仓唯一调用方是 `cmd_sync_tooling`（`freely:21876`）。`cmd_init`（`:21310`）全程不调用它。
- `freely` 单体现 27450 行 > 预算 27166，`bin/check-runtime-size` 只许变小，不允许追加逻辑抬预算。

## 实现方案

Option A（采用）：

1. 抽取 `sync_project_tooling_from_source` 到 `docs/system/workspace/scripts/runtime/lib/tooling-sync.sh`，`freely` 内原函数定义处改为 source 该文件；两名调用方复用。
2. `cmd_init` 在 `init complete`（`:21815`）之前、非 self-host（`$SELF_ROOT != $project`）时调用 `sync_project_tooling_from_source "$SELF_ROOT" "$project"`。
3. 净减 `freely` 行数，满足 `bin/check-runtime-size`「extract, do not raise the budget」。

## Dev-Loop Handoff

- 先写 `docs/system/workspace/scripts/tests/test-init-tooling-sync.py`：断言 (a) `cmd_init` 体内存在对 `sync_project_tooling_from_source` 的调用、(b) 该函数已抽取（monolith 不再内联定义、lib 文件存在）；RED（改前两断言失败）。
- 再做抽取 + 调用，使测试 GREEN；跑 `freely check-cross-platform`。
- 证据写入 `verification/test-evidence/`；pre-tests 全 green/pass。