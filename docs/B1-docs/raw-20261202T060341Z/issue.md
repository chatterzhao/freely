---
schema_version: '1'
local_id: raw-20261202T060341Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T060341Z-A
platform_ids:
  github:
    issue_id: '4806'
    url: https://github.com/chatterzhao/freely/issues/4806
    synced_at: ''
  gitee:
    issue_id: IKZQQ4
    url: https://gitee.com/zhaoquan/freely/issues/IKZQQ4
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/ci-machine-nested/raw-20261202T060341Z/issues/I-20261202T060341Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T06:03:43Z'
updated_at: '2026-12-02T11:16:05Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261202T060341Z-A
source_candidate: ''
completed_at: '2026-12-02T11:12:08Z'
closeout_note: 吸收到 I-20261202T060341Z-A；全量门禁 69 ok / 0 failed，review verdict=pass
severity: P2
---

# fix: test-ci-machine-independence 嵌套全量 test-all 导致 Windows 门禁超时/抖动

workflow_kind: fix



## fix: test-ci-machine-independence 嵌套全量 test-all 导致 Windows 门禁超时/抖动



| Field | Value |

|-------|-------|

| local_id | `raw-20261202T060341Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/gate/ci-machine-nested/raw-20261202T060341Z/issues/I-20261202T060341Z-A.md` |

| created | 2026-12-02T06:03:43Z |

| updated | 2026-12-02T06:03:43Z |



---



> **Freely 治理**：这是 raw issue `raw-20261202T060341Z`。实现前请用 `wt-create --raw-key 20261202T060341Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 现象

Windows/Git Bash test-pre-merge 工位跑 bin/test-all --ci 时，test-ci-machine-independence.py 在顶层再嵌套一次完整 test-all --ci，把 CI_CORE 跑两遍；嵌套期间资源竞争导致 obs-ops prune 60s timeout、t-projection-01、t-exit-04、t-lock-04 等本可单独 GREEN 的用例超时/抖动。



## 根因

递归保护 FREELY_AT_NESTED=1 只传给内层 test-all，顶层断言仍执行嵌套全量套件；Windows 上放大超时与竞态。



## 期望

在不重复跑全量套件的前提下验证 machine-independence：顶层设 FREELY_AT_NESTED=1 走轻量探针，或把嵌套验证拆到独立 lane；CI_CORE 名单与断言强度不变。
