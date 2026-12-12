# PRD: role single-source guard
- issue_id: I-20261211T164925Z-A
## Goal
固化运行时角色单一真源（platform_roles.py + role_env_with_config），防止 origin URL 推导被误用到运行时。
## 实现方案
1. common.sh:detect_repo_platform_roles 加 INIT-ONLY bootstrap 注释，说明仅新仓库 config 无角色时用，不覆盖显式配置，禁止运行时命令调用。
2. 守卫测试 test-role-single-source-guard.py：运行时命令不调用 origin 推导 + Python 真源存在 + adapter config-aware + init-only 标记 + init 不覆盖显式 primary。9 ok。
3. 回归 test-init-origin-platform-roles + test-platform-capability-roles 全过。
## Dev-Loop Handoff
- 改动：common.sh（注释）+ 新守卫测试
- RED→GREEN：无守卫 → 9 ok + 回归
- 边界：不改门禁；不改运行时角色解析（已由 144856Z 统一）
