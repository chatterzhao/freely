# PRD: I-20261208T105122Z-A 平台副本探测归一化

## Goal

让 Freely 在平台副本探测中不再把合法读取误判为不可读：Gitee 搜索使用合法 state，GitHub CLI 输出可被机器解析；所有读取失败仍保持 unknown/debt。

## 背景与证据

- Gitee v5 `/search/issues` 拒绝 `state=all`（HTTP 400），现有 `GiteeHandler.search_issues` 使用该值。
- `FORCE_COLOR/CLICOLOR_FORCE` 环境下 `gh --json` 输出 ANSI，`platform-adapter.py` 的 `search_raw_issue` 吞异常返回 None。
- 结果：`wt-create --source platform` 无法发现副本，无法开工位；吃狗粮全流程被阻断。

## 实现方案

1. `GiteeHandler.search_issues`：`state in ("all", "")` → `""`，其他值原样；保持一次 `gitee-issue.py search` 调用。
2. GitHub handler 的 `search_raw_issue` 与 REST fallback：调用 `gh` 时传入禁用颜色的 env；解析异常不吞掉，保持 unknown（返回 None 时由 `_retry_read` 记录 debt）。
3. 回归测试：Gitee state 映射一次读覆盖 open+closed；GitHub ANSI 场景可解析。

## Dev-Loop Handoff

- 先在 RED 阶段运行新增/既有测试，确认两处失败。
- 仅修改 `docs/system/workspace/scripts/sync/platform-adapter.py` 与对应测试文件。
- dev 完成 → GREEN → test-pre-merge 执行 `discover-raw` 端到端 → PR 门禁。
