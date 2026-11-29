## B1 判定：dropped（伞形 epic 已被子 story 覆盖）

### B0 广搜与多文档交叉
- 关键词族：A2A 协议 / Handoff 替换 → `docs/B2-docs/a2a/`（9 个子 story 目录）、`docs/system/workspace/scripts/runtime/a2a/`（server/client/types/registry）、`a2a_task.py`、`a2a_task_parser.py`。
- 三类分层：当前生效实现 = `runtime/a2a/*` + 子 story prd；历史局部 = 本伞形 epic 的 `done_b2_ibm` 文档；权威恢复点 = 各子 raw 的 absorbed/completed 状态。
- 矛盾清单：伞形 epic 仍 OPEN 平台副本，但其目标已由子 story 分块实现；继续按单 issue 实现会重复劳动。

### 覆盖者证据（dropped 举证责任）
1. `docs/B2-docs/a2a/handoff/raw-20260612T000223Z/prd.md` 与 `docs/B2-docs/a2a/handoff/raw-20261101T031502Z/prd.md`：协议与 handoff 子 story 已物化。
2. `docs/B2-docs/a2a/message-delivery/raw-20260711T083155Z/prd.md`、`agent-instance-id/raw-20260719T074532Z/prd.md`、`task-field-validation/raw-20260719T083853Z/prd.md`、`task-role-required/raw-20260719T071858Z/prd.md`、`protocol-health/raw-20261101T031502Z/prd.md`、`reviewer-agent/raw-20260807T121205Z/prd.md`：8 个能力切片均独立推进。
3. 代码实证：`docs/system/workspace/scripts/runtime/a2a/{a2a_server,a2a_client,a2a_types,a2a_registry,test_a2a}.py`、`a2a_task.py`、`a2a_task_parser.py`、`sse-watchdog.sh`。

### 判定
按 raw-20261114T095625Z 的 dropped 举证规则：前提被推翻——伞形 epic 不需要单独实现，其诉求已被上述子 issue/实现覆盖。平台重复副本属治理残留，用 `issue-sync close-orphans` 关闭。
