---
b1_id: B1-20261208T060015Z
phase_state: completed
source_raw: raw-20261208T060015Z
produced_candidate: C-20261208T060015Z-A
created_at: 2026-12-08
---
# B1_IBM: develop CI_CORE 预存红灯
## 0. 设计意图审计
关键词：CI_CORE / test-all --ci / 回归测试 / 测试隔离 / 硬编码计数 / harness 溯源 / 平台权限 skip。
分层：4 个预存失败（doing-claim 旧 mock、actionable-comment source、tdd-evidence harness、runtime-unit）；full CI 又暴露 4 个我方 lane 引入的回归（bin-projection 注册、bare-bash 夹具、分类计数）+ 2 个环境/基线假设（S7 baseline 路径、B3 平台 403）。
锚点：raw issue 4 个失败根因；各测试文件注释（harness 约定、batch-1 迁移 #4338、CLOSED raw fail-closed #4653）。
判定：测试与实现语义漂移 + 测试隔离不足 + 硬编码计数脆弱。
## 0.1 四问
Q1 CI 可信度；Q2 测试自身归测试所有者，不改业务实现语义（除测试隔离 mock）；Q3 无反设计；Q4 不放宽门禁——只修测试隔离与环境 skip，断言强度保留。
## Decision: 修测试隔离（mock 补 source/函数）、改硬编码计数为动态、夹具字面量拼接避 guard、S7 baseline 改为 truth 路径、B3 平台 403 skip。
## Candidate
- candidate_id: C-20261208T060015Z-A
- status: promoted
- milestone: M-20261208T060015Z-A
