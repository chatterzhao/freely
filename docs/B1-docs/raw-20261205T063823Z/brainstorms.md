---
b1_id: B1-20261205T063823Z
phase_state: completed
source_raw: raw-20261205T063823Z
produced_candidate: C-20261205T063823Z-A
created_at: 2026-12-05
---
# B1_IBM: 收养外部平台 issue 进入 B1
## 0. 设计意图审计
- 关键词族：无 raw-key 跳过 → task-lifecycle-scan.py / raw_title_normalize.py；标题规范化 → sync/raw_title_contract.py；收养入口 → freely issue-adopt。
- 三类分层：当前实现（只处理已有 raw-key）/ 历史局部（无）/ 权威（LAWS §2C 终态不变式）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL0MIH ：用户手建 issue 被扫描直接跳过，本地无记录。
- 外部锚点：task-lifecycle-scan「if not rk: continue」；canonical_raw_title 契约。
- 判定：实现未完成。
## 0.1 四问
Q1 流程能力；Q2 与 raw-issue-pull 共享物化，收养拥有发现判定；Q3 无反设计；Q4 判据从「有 key 才处理」扩展到「无 key 先铸造」，不绕过门禁。
## Decision: 发现时铸造 raw-key + 规范标题 + 物化本地 B1 + 平台留证。
## Candidate
- candidate_id: C-20261205T063823Z-A
- status: promoted
- milestone: M-20261205T063823Z-A
