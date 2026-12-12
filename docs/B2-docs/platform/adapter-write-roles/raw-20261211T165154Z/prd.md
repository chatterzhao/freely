# PRD: create_pr role-aware
- issue_id: I-20261211T165154Z-A
## Goal
role 模式下 create_pr 顶层只在 primary 建 PR，intake 零 PR（API 写不受 git pushurl 限制）。
## 实现方案
1. platform-adapter.py create_pr 顶层用 resolve_roles + role_env_with_config；primary 存在则只 targets primary，无 handler 则 fail-closed error；legacy 全平台。
2. 测试 test-adapter-write-roles.py：stub gitee(primary)+github(intake)，RED intake got PR → GREEN 4 ok。
## Dev-Loop Handoff
- 改动：platform-adapter.py create_pr + 测试
- RED→GREEN：intake got PR → 4 ok
- 边界：不改门禁；legacy 无角色保持全平台
