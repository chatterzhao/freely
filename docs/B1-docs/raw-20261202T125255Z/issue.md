---
schema_version: '1'
local_id: raw-20261202T125255Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T125255Z-A
platform_ids:
  github:
    issue_id: '4810'
    url: https://github.com/chatterzhao/freely/issues/4810
    synced_at: ''
  gitee:
    issue_id: IKZW58
    url: https://gitee.com/zhaoquan/freely/issues/IKZW58
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/issues/I-20261202T125255Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T12:52:59Z'
updated_at: '2026-12-03T12:34:45Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261202T125255Z-A
source_candidate: docs/B1-docs/raw-20261202T125255Z/candidates.md#C-20261202T125255Z-A
completed_at: '2026-12-03T10:15:00Z'
closeout_note: ''
severity: P1
---

# feat: B1/B2 元数据应由脚本创建并自动维护状态（手写导致 epics-map/phase/证据漂移）

workflow_kind: feature



## feat: B1/B2 元数据应由脚本创建并自动维护状态（手写导致 epics-map/phase/证据漂移）



| Field | Value |

|-------|-------|

| local_id | `raw-20261202T125255Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/issues/I-20261202T125255Z-A.md` |

| created | 2026-12-02T12:52:59Z |

| updated | 2026-12-03T10:01:24Z |



---



> **Freely 治理**：这是 raw issue `raw-20261202T125255Z`。实现前请用 `wt-create --raw-key 20261202T125255Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 现象

本轮 060341Z/095732Z 收口中，多处元数据靠人工逐条编辑：epics-map.svg 的 story 增删（两次漂移）、milestones.md 的 candidate/committed/completed_issues、I-* 与 raw 的 phase_state、pre-tests 的 red-green-status、AT 证据文件、review verdict 文档。每次手工改完都要重新过门禁，且频繁出现 HEAD 绑定不一致。



## 根因

B1_IBM/B2_IBM 的产物没有单一真源与生成命令；同一事实分散在 frontmatter、正文 bullet、SVG、milestones 多处，改一处不改另一处就漂移。



## 影响

门禁反复拦截（本轮 pr-create 被 4 道门禁挡下多次）；证据伪风险；用户被迫做大量低价值手工操作。



## 修复方案

提供 `freely meta sync --project <path>` 之类的命令，从 raw/I-* frontmatter 单一真源生成 epics-map.svg、milestones.md 对应条目、pre-tests 状态摘要与证据索引；phase_state 转换（promoted→done_b2_ibm→completed）只能通过状态机命令写入并留痕。验收：手工改任意派生文件后，meta sync --check 报出漂移并可一键修复，相关门禁不再因漂移阻塞。
