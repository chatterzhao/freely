# Brainstorms — raw-20261211T180818Z

## 0. 设计意图审计（先于方案）

关键词广搜：scan、ready、phase_state、raw_on_develop。命中 `task-lifecycle-scan.py:1138-1167`——scan 已按 `raw_on_develop` + `RAW_TERMINAL_PHASES` 区分 1a_fresh / 1b_reopen / 2a_state_mismatch，并读取本地 develop 上的 issue.md。

三类分层：当前生效=scan 已处理 develop 上的终态 raw；历史局部=本 raw 初版误把「并发完成」当「scan 缺陷」。

矛盾清单：本 raw 断言「scan 不排除终态 raw」，但代码已排除；实际现象是 scan 之后、wt-create 之前另一 sandbox 合并了终态（竞态）。

二元决策：**dropped（前提被推翻）**。

### 0.1 全局适配四问
Q1 误报；Q2 scan 判定与 git develop 真源一致；Q3 无结构性冲突；Q4 门禁未失配。

## discovery
本会话连续两次 wt-create 被拒（082432/082641 已 dropped/absorbed）；当时归因 scan 缺陷。

## research（覆盖者/反证证据）
- `git log --all --grep=082641` → e2afd1eb1 / d65f83b2c 等：另一 sandbox 在 scan 之后完成同一 raw。
- `docs/B1-docs/raw-20261210T082432Z/issue.md: phase_state: dropped`；`raw-20261210T082641Z/issue.md: phase_state: absorbed`。
- `task-lifecycle-scan.py:1154` 已按 `raw_issue["phase_state"] in RAW_TERMINAL_PHASES` 分类。

## decision
判定 **dropped**（前提被推翻：属并发竞态，非 scan 缺陷）。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL2986 。

Decision: dropped，不开工位改 scan；竞态属多 agent 并发常态，非本 raw 诉求。
