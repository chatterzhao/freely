---
b1_id: B1-20261207T103357Z
phase_state: completed
source_raw: raw-20261207T103357Z
produced_candidate: C-20261207T103357Z-A
created_at: 2026-12-07
---
# B1_IBM: merge-guard issue-sync repo 解析
## 0. 设计意图审计
关键词广搜：GH_REPO / FREELY_PLATFORM_REPO / detect_repo / pr-merge-guarded:621 / issue-sync。
分层：platform-adapter.py:308 是当前实现；bin/issue-sync:170 已用 GH_REPO 回退；pr-merge-guarded 直接用 bin/issue-sync。
矛盾：shell 层接受 GH_REPO，adapter 层忽略 GH_REPO 而依赖 gh repo view 网络探测。
锚点：bin/issue-sync:170「GH_REPO=...」；platform-adapter.py:308「FREELY_PLATFORM_REPO or detect_repo()」。
判定：实现不完整；外部锚点要求显式 repo 优先。
## 0.1 四问
Q1 平台读取健壮性；Q2 与 issue-sync 共享 repo 解析职责；Q3 无反设计；Q4 不改门禁语义。
## Decision: 在 GitHubHandler._repo 增加 GH_REPO 回退，先于网络探测。
## Candidate
- candidate_id: C-20261207T103357Z-A
- status: promoted
- milestone: M-20261207T103357Z-A
