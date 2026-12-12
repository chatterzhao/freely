---
b1_id: B1-20261211T165154Z
phase_state: completed
source_raw: raw-20261211T165154Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL295Q
produced_candidate: C-20261211T165154Z-A
created_at: 2026-12-12
---
# B1_IBM: adapter 写路径不认角色（create_pr 建到 intake）
## 0. 设计意图审计
- 关键词族表: 顶层 create_pr → platform-adapter.py:2881（遍历所有 _handlers）；_issue_write_targets（角色感知，create_issue/close_issue/update_issue 已用）；guarded_pr_update primary-only
- 三类分层: 已收敛写（issue create/close/update）；未收敛写（create_pr 顶层无条件全平台）；comment（按 replica 写，合理 mirror）
- 矛盾清单: create_pr 顶层在所有平台建 PR → intake 出现 PR，违反「intake 只收集 issue」；API 写不受 .git/config pushurl 限制
- 二元决策：**继续（聚焦 create_pr 顶层）**。证据：https://gitee.com/zhaoquan/freely/issues/IL295Q 原文「create_pr 遍历 _handlers」；证伪断言「role 模式 create_pr 只建 primary，intake 零 PR」经 test-adapter-write-roles 4 ok（RED intake got PR → GREEN）验证成立。
### 外部锚点
- raw-20261211T144856Z（role 真源 + plan_platform_updates primary-only）
- raw-20261211T165944Z（代码推送角色，已 dropped/覆盖）
- 判定: 角色缺口（create_pr 顶层）。影响面: platform-adapter.py create_pr + 测试。
### 0.1 全局适配反思
- Q1: API 写绕过 git pushurl。Q2: 复用 resolve_roles + role_env_with_config 收敛。Q3: 无冲突。Q4: 不改门禁；legacy 无角色保持全平台。
### 治理动作
- **继续**：C-20261211T165154Z-A → B2 → 测试 → full。
