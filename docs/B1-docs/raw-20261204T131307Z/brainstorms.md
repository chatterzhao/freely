---
b1_id: B1-20261204T131307Z
phase_state: completed
source_raw: raw-20261204T131307Z
produced_candidate: C-20261204T131307Z-A
created_at: 2026-12-04
---
# B1_IBM: GitHub adapter 无 gh 时 REST 回退
## 0. 设计意图审计
- 关键词族：gh not installed → github_credential.py / platform-adapter.py detect_reason；REST downgrade → github_credential.write；读路径 → search_raw_issue / search_issues。
- 三类分层：当前实现（detect 已 token-only，读仍依赖 gh）/ 历史局部（无）/ 权威（单一平台写入口 + unknown/debt 语义）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL0H6C ：有 token 无 gh 时 GitHub 读全失败，reconciliation block。
- 外部锚点：detect_reason「token-only」；_search_raw_issue_via_rest 使用 gh api。
- 判定：实现未完成。
## 0.1 四问
Q1 流程能力；Q2 与 github_credential 共享凭据，adapter 拥有通道选择；Q3 无反设计；Q4 判据从「gh 可用」扩展到「REST 可用」，读失败仍 unknown，不绕过门禁。
## Decision: 无 gh 且有 token 时用 REST over HTTPS 完成读；有 gh 保持现有行为；都无则 BLOCKING 指引。
## Candidate
- candidate_id: C-20261204T131307Z-A
- status: promoted
- milestone: M-20261204T131307Z-A
