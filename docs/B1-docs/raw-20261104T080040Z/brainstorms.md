---
b1_id: B1-20261104T080040Z
phase_state: completed
source_raw: raw-20261104T080040Z
produced_candidate: C-20261104T080040Z-A
created_at: 2026-11-04
---
# B1_IBM: 清理废弃脚本与副本
## 0. 设计意图审计
- 关键词族：*.bak.py / DEPRECATED / .githooks/*.sh → check_stale_artifacts.sh。
- 三类分层：当前实现（1 个 .bak.py，.githooks 已无 .sh 副本）/ 历史局部（issue 报告的 4 个副本已清除）/ 权威（lint 检查）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWAY ：死文件造成改错与审计噪音。
- 外部锚点：issue 原文「runtime/task-lifecycle-scan.bak.py（2007 行）」；仓库 grep 无调用点。
- 判定：实现未完成（残留 .bak + 无 lint）。
## 0.1 四问
Q1 流程能力；Q2 git 清单拥有文件存在性，lint 拥有准入；Q3 无反设计；Q4 不绕过门禁，新增检查。
## Decision: 删除无引用 .bak.py；新增 freely check-stale-artifacts 防止新增 .bak/.old 与 .githooks .sh 副本。
## Candidate
- candidate_id: C-20261104T080040Z-A
- status: promoted
- milestone: M-20261104T080040Z-A
