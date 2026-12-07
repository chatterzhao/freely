---
b1_id: B1-20261207T082750Z
phase_state: completed
source_raw: raw-20261207T082750Z
produced_candidate: C-20261207T082750Z-A
created_at: 2026-12-07
---
# B1_IBM: pr-merge 证据门禁 fail-open
## 0. 设计意图审计
关键词：_attest_test_evidence_equivalent / || true / evidence stale / test-evidence.py / pretests-retirement-gate。
分层：pr-merge-guarded:666 证据携带；:678 push fail-closed（自相矛盾）；wt-close usage 声称前置 pretests 但实际事后检查。
矛盾：同文件对 push fail-closed、对证据 `|| true`，破坏「gate 必须阻塞」契约。
锚点：raw issue 证据（raw-20261206T081327Z 先合并后验证）；既有测试只断言 helper 调用与提示。
判定：实现偏差（吞掉失败）。
## 0.1 四问
Q1 门禁强度；Q2 与 test-gate / wt-close 共享职责，pr-merge 拥有 merge 前阻塞判定；Q3 无反设计；Q4 门禁语义必须一致。
## Decision: 去掉 || true，失败即中止 merge；修正 wt-close usage；补回归。
## Candidate
- candidate_id: C-20261207T082750Z-A
- status: promoted
- milestone: M-20261207T082750Z-A
