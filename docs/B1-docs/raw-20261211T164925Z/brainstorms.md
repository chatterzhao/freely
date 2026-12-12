---
b1_id: B1-20261211T164925Z
phase_state: completed
source_raw: raw-20261211T164925Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL295O
produced_candidate: C-20261211T164925Z-A
created_at: 2026-12-12
---
# B1_IBM: 角色真源多套实现冲突
## 0. 设计意图审计
- 关键词族表: platform_roles.py:resolve_roles（Python 真源）；platform-roles.sh（shell config）；common.sh:detect_repo_platform_roles（origin URL 推导）；pr-merge-guarded:26（就地 grep）；freely:21343（upsert）
- 三类分层: 运行时真源（platform_roles.py + role_env_with_config，已由 144856Z 统一）；init bootstrap（origin URL 推导，仅新仓库）；守卫（缺）
- 矛盾清单: raw 担心多套实现在运行时冲突；实测运行时命令均不调用 origin 推导，且 init 推导只在 config 无显式 primary 时写入（不覆盖）
- 二元决策：**继续（最小核心：守卫测试 + init-only 语义澄清）**。证据：https://gitee.com/zhaoquan/freely/issues/IL295O 原文「5 套实现…从 origin URL 推导 primary 与配置冲突」；证伪断言「运行时单一真源可由源码级守卫固化，防止 origin 推导被误用」经 test-role-single-source-guard 9 ok + 回归 62 ok 验证成立。
### 外部锚点
- raw-20261211T144856Z（role_env_with_config 统一运行时真源）
- raw-20261209T065642Z（init origin 推导 bootstrap 来源）
- 判定: 守卫缺口（运行时真源已统一，但缺防回归守卫 + init-only 语义未明示）。影响面: common.sh 注释 + 新守卫测试。
### 0.1 全局适配反思
- Q1: 多真源风险。Q2: 运行时已统一，补守卫固化。Q3: 无冲突。Q4: 不改门禁。
### 治理动作
- **继续**：C-20261211T164925Z-A → B2 → 测试 → full 流程。
