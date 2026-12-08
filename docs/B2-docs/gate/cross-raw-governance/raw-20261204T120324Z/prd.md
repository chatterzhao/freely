# PRD — GATE 1b 跨 raw 治理修复通道

## Goal

给 `governance-merge-gate` 的 GATE 1b 增加一条窄、可审计、可测试的跨 raw 治理修复通道，使携带代码的 lane 能修复历史终态 raw 的治理文档，同时不破坏「一工位一 raw」纪律。

## 问题

1. GATE 1b 对所有被触及的 issue 文档无条件要求时间戳与分支 key 一致，唯一豁免是基线结构损坏（无法覆盖合法 frontmatter 的跨 raw 修复）。
2. `_branch_raw_key()` 注释与 105048Z 移交认定该场景合法，但执行路径与之相反。
3. `FREELY_SKIP_IBM_GATE` 明确禁止实现路径，携带代码的 lane 无合规出路，形成死锁。
4. 105048Z 交付的 superseded 收口能力无落地实物，093053Z 仍停在 absorbed + completed + `completed_issues`。

## 实现方案

### A. 窄豁免 helper

- 新增 `cross_raw_governance_repair_reason(rel_path, args) -> Optional[str]`。
- 读取基线 frontmatter：仅当 `kind: raw`、`phase_state in {dropped, absorbed}`、`platform_state: closed` 时继续。
- 读取当前 frontmatter：必须仍为终态，且 `promoted_children` 未变。
- 负例（活跃 raw、平台未关闭、被改回活跃态、改动 `promoted_children`）一律返回 None。

### B. GATE 1b 接线

- 在 `legacy_frontmatter_damaged` 分支之后调用 helper。
- 命中：`warnings.append(...)` + `continue`，不再报 timestamp mismatch。
- 未命中：维持原 `_gate1_mismatch_msg` error。

### C. 回归测试

- 新增 `docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py`。
- 复用 SourceFileLoader + `GATE_SOURCE_ROOT` + no-capability stub 范式（RED 逐条报错）。
- 覆盖：终态 dropped/absorbed 放行、四类负例拦截、GATE 1b 源码接线断言。

## Dev-Loop Handoff

- 先写测试并以 `GATE_SOURCE_ROOT` 指向基线工位确认 RED。
- 再实现 helper 与接线，确认 GREEN。
- 验证：`python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py`。

## 非目标

- 不新增状态机、不放宽 `FREELY_SKIP_IBM_GATE`、不删除 GATE 1b。
- 不批量改写历史 B1/B2 文档。
- 不处理 linked I-* 文档与 093053Z 实物修正（后续增量）。
