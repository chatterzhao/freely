# Implementation Decision Note — I-20261210T125009Z-A

- issue_id: I-20261210T125009Z-A
- issue_path: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/issues/I-20261210T125009Z-A.md

## decision

在 `platform-adapter.py` 新增可注入的 `pr_open_check(branch, platforms=None, lister=None)` 与 CLI `pr-open-check`；`pr-merge-guarded` 的 PR gate 优先消费该 CLI 结果，gh 仅作回退，不放宽无 PR 拦截。

## why_this

platform-adapter 已是 PR 事实读取的唯一真源（支持 github/gitee，读失败记 debt）。门禁消费同一真源即可与 primary/intake 角色配置对齐；可注入 lister 让 RED 测试不依赖真实平台网络；保留 gh 回退维持向后兼容。

## alternatives_considered

- bash 直连 Gitee API：复制平台 I/O，违背 adapter 单一真源与跨平台契约 → 否决。
- 跳过 PR gate：放宽门禁，违反 CONSTITUTION §5 → 否决。

## boundary_non_goals

- 不改 REQUIREMENTS 角色能力模型。
- 不改平台 PR 状态，不新增平台写入。
- 不移除 gh 回退路径。

## residual_risk

- 若配置平台读取失败而 gh 也不可用，门禁 fail-closed（拦截）而非放行——符合既有语义；需在文档中说明这是预期行为。
- dogfood-freely 目前只有 README；以其验证 PR gate 需先初始化 git 平台配置，本轮用可注入 lister 的单测覆盖核心判定，真实项目端到端验证作为后续增强。

- verdict: pass
