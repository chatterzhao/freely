---
schema_version: '1'
local_id: raw-20261104T080033Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080033Z-A
platform_ids:
  gitee:
    issue_id: IKSWAQ
    url: https://gitee.com/zhaoquan/freely/issues/IKSWAQ
    synced_at: ''
  github:
    issue_id: '4167'
    url: https://github.com/chatterzhao/freely/issues/4167
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/a2a/protocol-health/raw-20261104T080033Z/issues/I-20261104T080033Z-A.md
last_synced_comment_at:
  github: '2026-12-08T13:24:57Z'
  gitee: '2026-12-08T13:24:57Z'
hash: ''
created_at: '2026-11-04T08:00:33Z'
updated_at: '2026-12-08T13:24:57Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261104T080033Z-A
source_candidate: docs/B1-docs/raw-20261104T080033Z/candidates.md#C-20261104T080033Z-A
completed_at: '2026-12-08T13:24:57Z'
closeout_note: ''
---

# docs: A2A 设计文档与实现状态对齐

## 根因
A2A 相关设计文档的「实现状态」清单与代码实际进度不一致：文档仍标未实现，代码已落地；另有 Markdown 内嵌 JSON Schema 无机器校验。

## 证据
- `runtime/a2a/protocol-design.md` 的「实现状态」清单仍未勾选，而 `runtime/a2a/a2a_server.py` 已 920 行落地。
- `runtime/a2a/agent-card-schema.md` 是 Markdown 内嵌 JSON Schema，无任何机器校验。
- `a2a/exit-kind-mapping.md` 声称旧 `exit_kind` 已废弃，但 `runtime/freely` 的 `manager_exit_contract_kind` 仍从 `latest-manager` 记录里读 `exit_kind`。
- 另有文档仍引用已废弃的 CSV 路径。

## 影响
- 新 agent 按文档实现会与现有代码冲突。
- 文档声称的废弃项仍在运行，排障时判断错误。
- schema 无校验，字段漂移无法在 CI 发现。

## 修复方案
1. 以代码为准重写「实现状态」清单，每项标注文件与函数，并加 CI 检查：清单项与代码符号存在性一致。
2. `agent-card-schema.md` 拆出独立 JSON/YAML schema 文件，Markdown 只做说明；校验接入 CI。
3. 清理废弃项引用：`exit_kind`、CSV 路径二选一——要么改文档，要么改代码，不允许并存。
4. 文档变更纳入同一 PR 的验收：改协议必须同步改文档与测试。

## 验收标准
- GREEN：`protocol-design.md` 的每个实现状态项都有对应代码符号，CI 可校验。
- GREEN：`agent-card-schema` 有独立 schema 文件并通过校验。
- GREEN：`grep -rn "exit_kind"` 与文档声明一致，不存在「文档说废弃、代码仍在读」。
- GREEN：不存在指向已删除 CSV 的文档引用。

### comment-20261208T132457Z
- source: system
- event: promote_finalized
- children: ["I-20261104T080033Z-A"]

拆解为以下任务:
1. [I-20261104T080033Z-A](will-be-updated)
