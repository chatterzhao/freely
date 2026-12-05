---
issue_id: I-20261205T084654Z-A
issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/issues/I-20261205T084654Z-A.md
phase_state: completed
---

- issue_id: I-20261205T084654Z-A
- issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/issues/I-20261205T084654Z-A.md

# Implementation Decision Note

- decision: 在 `wt-create` 的**全新创建路径**（`using_new=1 && resume_mode=0`）建工位之前，先对 raw issue 在各配置平台做 `doing` 标签认领：任一平台已有 `doing` → 打印 AI 可读失败提示、退出 1、不建工位；全无 → 各平台打 `doing` 后继续。标签增删能力补在唯一跨平台写入口 `platform-adapter.py`（GitHub 走 `gh issue edit --add-label/--remove-label` + REST 兜底；Gitee 复用已测的 `gitee-issue.py get/update --labels`），并新增 `claim-doing`/`release-doing` CLI。收口时 `wt-close` 三处关闭成功点调用 `_release_doing_readonly` 释放标签。
- why_this: 多设备/多会话并行会同时抢做同一 raw。平台 issue 的 `doing` 标签是**跨会话可见、无新真源**的最小信号；`wt-create` 是所有人开工的必经入口，把认领塞在这里才能第一个动作就拦下重复劳动。否决设备级 lease/本地 DB 锁（跨设备不可见、需额外基础设施、与"平台 issue 是唯一真源"哲学冲突）。
- alternatives_considered: (a) 设备级 lease/DB 锁 —— 跨设备不可见、需额外设施，否决；(b) 只做本地标记 —— 跨设备不可见等于没做，否决；(c) 深合并标签语义 —— 平台标签本就是整集合，直接读/加/删即可，无深合并问题。
- boundary_non_goals: 认领**只加在全新创建路径**，resume/恢复不重复认领（幂等）；不改 `wt-create` 既有参数/四态机/恢复语义；不改 raw 生命周期三态（`doing` 只是平台标签，不是新状态机）；平台不可读 → degraded/sync-debt、**不阻塞**建工位（与既有"不可读是债不是事实"一致）；不自动改 issue 正文/标题，只操作 `doing` 标签；不改 `create_issue` 既有 `labels` 行为。
- residual_risk: 多平台"部分认领成功"（一端 acquired、另一端失败）时本实现保留已打的 doing 并报 failures、不自动回滚——避免自动回滚再引入一次写竞态；由 sync-debt 记录待人工/后续对账。`doing` 依赖持有者在收口时释放；若持有者异常退出未释放，标签会滞留，需人工或后续看门狗清理（本 issue 不实现看门狗）。
