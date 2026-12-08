---
b1_id: B1-20261208T160811Z
phase_state: completed
source_raw: raw-20261208T160811Z
produced_candidate: C-20261208T160811Z-A
created_at: 2026-12-08
---
# B1_IBM: init 同步运行时工具目录
## 0. 设计意图审计
- 关键词族：bin / docs/system/workspace/scripts / agents / agent_working 身份解析。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL03NO ：新项目缺 scripts/runtime 导致 doctor 必 fail-closed。
- 外部锚点：issue 原文「软链三个目录后 doctor 越过该错误」；源码同步清单缺这些目录。
- 判定：实现未完成。
## Decision: init 同步 bin/scripts/agents 三目录，self-host 场景跳过。
## Candidate
- candidate_id: C-20261208T160811Z-A
- status: promoted
- milestone: M-20261208T160811Z-A
