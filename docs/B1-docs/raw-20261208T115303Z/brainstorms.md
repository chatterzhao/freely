---
b1_id: B1-20261208T115303Z
phase_state: completed
source_raw: raw-20261208T115303Z
produced_candidate: C-20261208T115303Z-A
created_at: 2026-12-08
---
# B1_IBM: gitee search 合并后测试不同步
## 0. 设计意图审计
- 关键词族：state=all 断言 → test-gitee-issue-search.py:231；缺失测试 → test-gitee-search-state-all-fix.py。
- 三类分层：当前 develop（代码已修，测试未同步）/ 原 gitee-search lane（测试齐全但未合并）/ 权威（代码与测试必须同 PR 落盘）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL1ERO ；develop 实测 17 tests / 1 failure。
- 外部锚点：test-gitee-issue-search.py:231「assertEqual(..., 'all')」；RED 运行输出 FAILED。
- 判定：bug（两阶段合并造成代码/测试漂移）。
## 0.1 四问
Q1 能力一致性；Q2 测试与代码同 PR 落盘；Q3 无反设计；Q4 不绕过门禁，补齐测试。
## Decision: 同步测试文件到 develop 并回归全绿。
## Candidate
- candidate_id: C-20261208T115303Z-A
- status: promoted
- milestone: M-20261208T115303Z-A
