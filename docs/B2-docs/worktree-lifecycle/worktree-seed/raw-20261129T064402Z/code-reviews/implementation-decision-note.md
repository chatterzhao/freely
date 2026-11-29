---
issue_id: I-20261129T064402Z-A
issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/issues/I-20261129T064402Z-A.md
phase_state: done_b2_ibm
---

# Implementation Decision Note

- issue_id: I-20261129T064402Z-A
- issue_path: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/issues/I-20261129T064402Z-A.md

- decision: 新增 `lifecycle/dropped_lane.py` 作为 dropped docs-only lane 的单一判据来源；`phase_gate.py` 改为消费并重新导出；`raw-reconciliation-gate.py` 增加显式 `--dropped-docs-only`；`worktree-common.sh` 统一注入，使 pr-merge / pr-review / wt-close 三个对账调用点零改动生效；pr-create / pr-review / wt-close 各自消费同一相位判据。

- why_this: 六处硬阻塞共享同一根因（把 closeout 判定证据当实现产物测），逐处加 `if` 会产生六份判据且无法被单一测试锁死（Q4 门禁失配必须以判据模型解决）。对账只按相位判定而不按 `git diff`，因为合并后 `develop...HEAD` 为空，而收口正是 `wt-close:603` 调对账的时刻——用 diff 判据会在最需要它的时候失效。注入点收敛在 `worktree-common.sh`（对账的唯一封装），避免三处各写一遍检测。显式 flag + receipt 的 `lane` / `local_checks=skipped` 让"跳过了什么"可审计，符合只读门禁不得静默改变判据的要求。

- alternatives_considered: 每个门禁各自加 dropped 特判（六份判据独立演化，否）；扩大 dropped 白名单允许携带 scripts（给 dropped 开"可改门禁"的后门，否）；让 closeout 文档补 H1 并把正文同步到平台（已关闭 issue 不可改正文，且判定证据会退化成平台副本，否）；继续用 `wt-close --force` 收口（该路径保留但会丢弃本地判定文档，与"判定证据进 develop"相反，不作为主路径）。

- boundary_non_goals: 不改 `raw_metadata_contract` 的终态字段要求；不改 `governance-merge-gate` 的白名单字面量（靠 `t-phase-gate-01.sh` 集合等价断言绑定）；不改 `platform-adapter` 的平台写通道；不改 `test-wt-close-dropped-closeout.py` 的 `--force` 路径断言；不给 dropped 开放携带白名单外文件的能力；不改变 absorbed / proposed 的任何行为。

- residual_risk: ① `governance-merge-gate` 仍维护字面量白名单，若 `t-phase-gate-01.sh` 被删除或弱化则两处会漂移（缓解：`dropped_lane.py` docstring 显式声明依赖，测试断言保持原样）；② pr-review 的 lane 分支跳过 I-* 校验，历史 dropped raw 若残留 I-* 不会被审（缓解：merge gate 仍校验治理产物）；③ 对账 lane 判据不看分支改动，理论上 dropped 分支偷改代码对账不会拦（缓解：该职责归 `phase_gate` 与 `governance-merge-gate:1067`，仍 fail-closed，已由 AT-001 的 dropped+code 拒绝覆盖）；④ 两条 dropped 通道并存，运维需区分 `--force`（不进 develop）与正常路径（进 develop）（缓解：`wt-close` lane 分支打印明确原因）。
