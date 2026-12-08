---
b1_id: B1-20261207T212131Z
phase_state: completed
source_raw: raw-20261207T212131Z
produced_candidate: C-20261207T212131Z-A
created_at: 2026-12-08
---
# B1_IBM: Gitee 全量枚举卡死 reconcile gate
## 0. 设计意图审计
关键词：search_raw_issue / discover_raw_replicas / list_open_issue_records / raw_title_normalize / platform_ids。
分层：platform-adapter.py:897 Gitee 全量枚举 20 页；raw_title_normalize.py:90 全量 list；worktree-common.sh:328 3 次重试。
矛盾：已知 platform_ids 却仍全量枚举，网络抖动下单平台 400s+，merge gate 卡死数小时。
锚点：_comment_via_local_issue 已用 platform_ids 直查（先例）；raw issue 根因。
判定：实现不完整（未复用已知 id）。
## 0.1 四问
Q1 工具链健壮性；Q2 与 raw_metadata_contract 共享 platform_ids 语义；Q3 无反设计；Q4 不改 missing/unknown 语义。
## Decision: 读本地 platform_ids，用 fetch_issue 直查替代全量枚举；无记录回退原路径。
## Candidate
- candidate_id: C-20261207T212131Z-A
- status: promoted
- milestone: M-20261207T212131Z-A
