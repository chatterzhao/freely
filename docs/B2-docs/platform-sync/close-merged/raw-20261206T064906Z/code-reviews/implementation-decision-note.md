# Implementation Decision Note — I-20261206T064906Z-A

- issue_id: I-20261206T064906Z-A
- issue_path: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/issues/I-20261206T064906Z-A.md

## Implementation Decision Note

- decision: 在 `raw_reconciliation.py` 的两个 `content_diverged` 分支补 `suggested_command`，在 `pr-create-guarded` 失败块补两条封装命令与特征判据，并把 `promote-finalize` 写入三个 workflow SKILL、`commands.md` 与 `ibm-framework.md` 触发表；判定逻辑零改动。
- why_this: 现场事故已经证明「手工改 frontmatter」会被当作合法吸收路径，而门禁报错不指路。`suggested_command` 的渲染出口与 `promote-finalize` 的幂等实现都已存在，最小接线即可同时修根因与下游症状，避免改判定带来的不可回滚风险。
- alternatives_considered:
  - 让门禁自动 update/close：违反 read-only lifecycle gate 不变量，且合并决策前写平台无法回滚。
  - 新增 `issue-sync reconcile` 合并命令：削弱 update/close 的独立终态门与 operator 可诊断性。
  - 只改文档不改报错：已经卡在门禁前的人仍拿不到下一跳。
- boundary_non_goals:
  - 不改 `ok` / `decision` / fail-closed；`content_diverged` 仍然 block。
  - 不改 `issue-sync update` / `close` / `promote-finalize` 语义，不新增平台写通道。
  - 不处理其它 raw 的跨 raw 镜像回写（属 governance-only lane）。
  - 不新增 epic/story，不修改 `docs/epics-map.svg`。
- residual_risk: `suggested_command` 是文本提示，不能保证执行者一定按正向路径操作；若未来把字段纳入 fingerprint 或在门禁内自动执行，会重新引入判定/回滚风险，需另立 raw 重审。
