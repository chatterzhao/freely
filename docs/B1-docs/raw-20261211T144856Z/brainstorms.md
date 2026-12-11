---
b1_id: B1-20261211T144856Z
phase_state: completed
source_raw: raw-20261211T144856Z
produced_candidate: C-20261211T144856Z-A
created_at: 2026-12-11
---

# B1_IBM: PR plan 不识别 intake 平台

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL28PZ）: `pr_lifecycle.py` aggregate_results() 已有 role-based mode（raw-20261207T072749Z §1.4：仅 primary 必须过，intake 只观测）；`plan_platform_updates()` 仍按所有平台 all-or-nothing。`.freely/config.toml`: gitee primary, github intake；git github pushurl=DISABLED_GITHUB_PUSH。
- 判定: 实现未完成（plan 阶段缺角色判据，与 aggregate_results 分叉）。
- 二元决策: 继续（附方向）——证据：aggregate_results() 注释「only the primary receives code… intake platforms… never gates merge」与 plan_platform_updates() 全平台 all-or-nothing 直接冲突；gitee PR #375 因只读 github 阻断无法合并。方向：plan 接受 primary/intake 角色，仅 primary 强制。无覆盖者（既有 issue 均不处理 plan 角色）。
- Q1 无冲突；Q2 不放宽门禁（只把 intake 从 code 收窄为 observation，primary 强度不变）；Q3 不删能力；Q4 复用既有 roles 真源，不新增；Q5 无设计漂移。
## 0.1 四问
- Q1 流程能力；Q2 与 aggregate_results 共享 roles 判定；Q3 无反设计；Q4 判据模型对齐（plan 与 aggregate 同角色）。
## Input
- raw-20261211T144856Z: gitee-primary 仓库无法走完 PR 生命周期，pr-create plan 被只读 github 阻断。
## Problem
- plan_platform_updates() 对 intake 平台观测失败 fail_closed，且 push 动作包含 intake。
## Decision
- 给 plan 增加 primary_platform/intake_platforms 参数，仅 primary 强制；intake 记 observe_only。
## Candidate
- candidate_id: C-20261211T144856Z-A
- status: promoted
- milestone: M-20261211T144856Z-A
