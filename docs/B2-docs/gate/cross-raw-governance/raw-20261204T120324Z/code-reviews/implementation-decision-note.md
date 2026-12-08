# Implementation Decision Note — raw-20261204T120324Z

- issue_id: I-20261204T120324Z-A
- issue_path: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/issues/I-20261204T120324Z-A.md
- related_issues: []

## Implementation Decision Note

- decision: 在 GATE 1b 内新增窄 helper `cross_raw_governance_repair_reason`，仅对基线已终态（dropped/absorbed + platform_state: closed）、修复后仍终态且 promoted_children 未变的历史 raw issue 文档放行并记 warning；不新增状态机、不放宽 skip-gate、不删 GATE 1b。
- why_this: gate 源码注释、105048Z 移交与 GATE 1b 执行路径相互矛盾；结构损坏豁免已有「窄豁免 + 反向守卫 + RED/GREEN」的可验证范式，可原样复用到本场景，改动收敛在单文件 + 单测试。
- alternatives_considered: 放宽 `FREELY_SKIP_IBM_GATE` 允许实现路径（违反硬约束，等于撤销收紧过的门禁）；为每次修复新建 governance-only lane（本 raw 即此类 lane 仍被拦截，且终态 raw 需重开分支）；删除 GATE 1b（破坏一工位一 raw 纪律）。三者均否决。
- boundary_non_goals: 本次只覆盖 raw issue 文档；linked I-* 父 raw 终态解析与 093053Z raw/I-*/milestone 实物修正属后续增量；不批量改写历史文档；不把 dropped 当作带代码合并的完成捷径。
- residual_risk: 窄豁免依赖 frontmatter 的 phase_state / platform_state / promoted_children 可被 plain yaml 读取；若历史文档 frontmatter 损坏则走既有 `legacy_frontmatter_damaged` 分支，不重叠。接线断言防止 helper 只定义不调用。
