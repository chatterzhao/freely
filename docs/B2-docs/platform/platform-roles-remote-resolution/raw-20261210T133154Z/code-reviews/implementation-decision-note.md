---
issue_id: I-20261210T133154Z-A
issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/issues/I-20261210T133154Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T133154Z-A
- issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/issues/I-20261210T133154Z-A.md

## Implementation Decision Note

- decision: 修在单一真源 `runtime/platform-roles.sh`：根路径 4→5 级修正；新增 `_freely_platform_resolve_remote`（镜像 `platform-adapter.py:268-284 remote_name()`），让 `freely_platform_primary/ci/code_remotes` 输出**真实 git remote 名**（如 `origin`），intake 永不进入 code remotes，legacy 语义逐字节不变。消费者 `pr-merge-guarded` / `wt-close` 零改动。

- why_this: 消费者早已把 helper 返回值当 git remote 名用（`git push "$remote"` / `git rev-parse "$remote/develop"`）。在源头把平台名解析为真实 remote 名，一处修复四处受益；同时修正根路径让 shell 角色层不再静默返回空（此前等价退回 legacy 全 remote，正是 bug 的隐蔽性来源）。`remote_name()` 是既有的平台名→remote 名权威映射，shell 侧对齐它而非另造算法。

- alternatives_considered: (A) 只修根路径——缺陷 2（平台名当 remote 名）仍在，`git push gitee` 必失败，否决；(B) 本方案（源头集中解析），采纳；(C) 在 pr-merge-guarded / wt-close 各自加映射——把同一映射复制多份，违反单一真源且新消费者仍会踩坑，否决。

- boundary_non_goals: 不新增/重命名 git remote；不改 Python 侧角色模型（`platform_roles.py`）；不实现统一 remote 命名；不改消费者脚本。

- residual_risk: 真实 `git push` 端到端推送到双平台需在 pr-create/merge 阶段由工位 owner 执行，本工位只到本地 commit；primary 平台在仓内无对应 remote（纯配置错误）时返回空，交消费者既有回退，可能落到非预期 remote，属既有行为，本轮不扩大。AT-012/AT-013 静态守卫保留，但新增 AT-014/AT-015 引入真 source 真调用以堵住运行时空值盲区。
