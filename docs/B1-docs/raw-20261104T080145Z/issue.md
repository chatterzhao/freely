---
schema_version: '1'
local_id: raw-20261104T080145Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080145Z-A
platform_ids:
  gitee:
    issue_id: IKSWC0
    url: https://gitee.com/zhaoquan/freely/issues/IKSWC0
    synced_at: ''
  github:
    issue_id: '4173'
    url: https://github.com/chatterzhao/freely/issues/4173
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/issues/I-20261104T080145Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:26:21Z'
  gitee: '2026-12-08T16:26:21Z'
hash: ''
created_at: '2026-11-04T08:01:46Z'
updated_at: '2026-12-08T16:39:25Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261104T080145Z-A
source_candidate: docs/B1-docs/raw-20261104T080145Z/candidates.md#C-20261104T080145Z-A
completed_at: '2026-12-08T16:24:00Z'
closeout_note: ''
---

# fix: ACP bridge 双实现 fallback 掩盖真实失败

## 根因
ACP bridge 同时保留 SDK 与 legacy 两套实现，运行时不区分「SDK 不可用」与「SDK 调用失败」，一律回退到 legacy，导致真实缺陷被 fallback 掩盖。

## 证据
- `runtime/acp-bridge.py` 存在双路径选择逻辑。
- `bin/ensure-acp-binary` 在工具缺失时整段跳过并只留 warn。
- 回退失败后仍可能返回成功语义，调用方无法判断实际走了哪条路径。

## 影响
- SDK 路径的真实 bug 长期不被发现。
- 排障时无法确定当前会话用的是哪套实现。
- 两套实现行为差异导致偶发不一致。

## 修复方案
1. 启动时显式选择实现并记录：`acp_impl=sdk|legacy`，写入 session 元数据与日志。
2. 区分「不可用」与「调用失败」：不可用才允许 fallback，调用失败必须暴露。
3. fallback 发生时输出结构化告警（含原因、降级路径），并计入指标。
4. 给两套实现补同一组契约测试，行为差异必须显式声明。

## 验收标准
- GREEN：每个 ACP session 记录 `acp_impl`，日志可查。
- GREEN：SDK 调用失败时不再静默回退，必须有错误码。
- GREEN：fallback 有结构化告警与计数指标。
- GREEN：两套实现通过同一组契约测试，差异有文档说明。

### comment-20261208T162621Z
- source: system
- event: promote_finalized
- children: ["I-20261104T080145Z-A"]

拆解为以下任务:
1. [I-20261104T080145Z-A](will-be-updated)
