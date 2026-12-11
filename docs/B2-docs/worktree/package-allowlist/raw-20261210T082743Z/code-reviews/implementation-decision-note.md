---
issue_id: I-20261210T082743Z-A
issue_path: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/issues/I-20261210T082743Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T082743Z-A
- issue_path: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/issues/I-20261210T082743Z-A.md

## Implementation Decision Note

- decision: package-allowlist.txt 新增 requirements.txt 条目，撤回 uvicorn 未声明论断。
- why_this: check_python_deps 真源是 ROOT/requirements.txt，安装态必须打包；uvicorn 由 a2a-sdk[http-server] 传递依赖提供（raw-20261208T152209Z 干净实测）。
- alternatives_considered: 改 check_python_deps 读内嵌清单（破坏真源）；显式声明 uvicorn（与实测冲突）。
- boundary_non_goals: 不改打包脚本其余逻辑。
- residual_risk: 无。
