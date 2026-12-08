---
b1_id: B1-20261207T094311Z
phase_state: completed
source_raw: raw-20261207T094311Z
produced_candidate: C-20261207T094311Z-A
created_at: 2026-12-07
---
# B1_IBM: projection.lock 一致性门禁
## 0. 设计意图审计
关键词：projection.lock / projection_verify / record / pre-commit / pr-merge。
分层：projection_verify.py:251 record 只写 lock；pre-commit/pr-merge 均无 verify 调用。
矛盾：record 注释自称不改投影，导致真源变更后重录制造第二种不一致；verify 无阻塞门禁。
锚点：raw issue 三个 sha 证据；verify fail-closed（exit 2）。
判定：实现不完整。
## 0.1 四问
Q1 门禁强度；Q2 与 deploy-skills / hooks 共享，verify 拥有漂移判定；Q3 无反设计；Q4 需阻塞式门禁。
## Decision: 加 record --sync 自愈 + pre-commit/pr-merge 阻塞 verify，无 waiver。
## Candidate
- candidate_id: C-20261207T094311Z-A
- status: promoted
- milestone: M-20261207T094311Z-A
