---
b1_id: B1-20261201T061313Z
phase_state: completed
source_raw: raw-20261201T061313Z
produced_candidate: C-20261201T061313Z-A
created_at: 2026-12-01
---
# B1_IBM: 平台配置漂移导致单平台静默关闭

## 0. 设计意图审计
关键词：`configured_platforms` / `find_open_replicas_by_local_id` → `platform-adapter.py:1400/2294`；`detected_git_remote_platforms` → `:1415`（已有 guarded_pr_update 用法）。
锚点：raw 正文「Gitee 副本 IKZ2BK 已关闭，GitHub 孪生 #4783 仍 OPEN；本地 platform_state=closed 与 GitHub 实际状态矛盾」。
判定：实现不完整（close/reconcile 只扫已配置平台，未扫 git remotes 中未配置平台）。
- 二元决策：继续（find_open_replicas_by_local_id 增加 git remotes 未配置平台的 fail-closed 报告）。证据：平台原文 https://gitee.com/zhaoquan/freely/issues/IKZA3X 与 https://github.com/chatterzhao/freely/issues/4791；现有 `guarded_pr_update` 的 `detected_git_remote_platforms` 用法。无其它 issue 覆盖此缺口。
## 0.1 四问
Q1 与既有漂移检测一致；Q2 门禁强度提高（fail-closed）；Q3 无降级；Q4 无第二真源。
## Decision: close/reconcile 对未配置但远端存在的平台 fail-closed
## Candidate
- candidate_id: C-20261201T061313Z-A
- status: promoted
- milestone: M-20261201T061313Z-A
