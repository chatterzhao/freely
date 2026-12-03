---
schema_version: '1'
local_id: raw-20261202T125040Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T125040Z-A
platform_ids:
  github:
    issue_id: '4809'
    url: https://github.com/chatterzhao/freely/issues/4809
    synced_at: ''
  gitee:
    issue_id: IKZW50
    url: https://gitee.com/zhaoquan/freely/issues/IKZW50
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/test-performance/raw-20261202T125040Z/issues/I-20261202T125040Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T12:50:44Z'
updated_at: '2026-12-03T09:13:12Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261202T125040Z-A
source_candidate: docs/B1-docs/raw-20261202T125040Z/candidates.md#C-20261202T125040Z-A
completed_at: '2026-12-03T08:30:00Z'
closeout_note: ''
severity: P2
---

# perf: 全量 test-gate 与 pr 门禁耗时过长（37min/2min/12min），需分层与缓存

workflow_kind: feature



## perf: 全量 test-gate 与 PR 门禁耗时过长（37min/2min/12min），需分层与缓存



| Field | Value |

|-------|-------|

| local_id | `raw-20261202T125040Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/gate/test-performance/raw-20261202T125040Z/issues/I-20261202T125040Z-A.md` |

| created | 2026-12-02T12:50:44Z |

| updated | 2026-12-02T12:50:44Z |



---



> **Freely 治理**：这是 raw issue `raw-20261202T125040Z`。实现前请用 `wt-create --raw-key 20261202T125040Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 现象

Windows 自举中 freely test-gate run 全量 bin/test-all --ci 耗时约 37 分钟（test-runtime-tdd-evidence 内跑两轮 unit 套件）；pr-create-guarded 的 raw 副本一致性检查每次约 2 分钟（双平台串行读取+重试）；wt-create 从平台建双工位复制 8820 文件两次耗时约 12 分钟。



## 根因

门禁把所有验证塞进同一全量套件，且平台读取/工位物化没有缓存与并发；纯文档改动也要重跑 37 分钟。



## 影响

PR 收口从小时级起步，用户被迫取消长测试；本轮 060341Z 的最终证据因此无法刷新到 HEAD。



## 修复方案

1) test-gate 支持分层（unit/integration/e2e）与增量重跑，纯文档改动走等价链而不是全量；2) raw 副本检查缓存/并发，失败给可操作诊断；3) wt-create 复用对象或按需物化。验收：单次 PR 收口降到十分钟级，门禁强度不降。
