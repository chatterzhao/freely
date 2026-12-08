# PRD: progress 路径单一契约

- issue_id: I-20261206T080153Z-A
- milestone: M-20261206T080153Z-A

## Goal

消除「按 dev-loop skill 写 progress 仍被 pr-create-guarded 误拦」的返工，同时不降低 governance-merge-gate 对 owner 绑定的判定强度。

## 用户可见行为

1. Agent 按 skill 指引，在 owner I-* issue 的 B2 story 包下创建 `raw-{key}/progress/p-I-{key}-{suffix}.md` 并写 `- issue_id` / `- issue_path`。
2. 该 I-* 处于 `in_dev` 且 diff 含实现变更时，pr-create-guarded 不再因缺少同链 progress 而拒绝。
3. 历史 `_legacy-progress/**` progress 继续通过门禁；没有 owner 绑定的 progress 仍被拒绝。
4. 门禁失败文案直接给出 canonical 与 legacy 两类可接受路径。

## 实现方案

1. `docs/system/workspace/scripts/quality/governance-merge-gate`
   - 新增 `CANONICAL_PROGRESS_PATH_RE`、`LEGACY_PROGRESS_PATH_RE` 与 `is_progress_path(path)`。
   - `progress_paths` 由 `is_progress_path` 过滤。
   - in_dev 缺 progress 的错误文案列出可接受路径。
2. `docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md`
   - 情景 B 路径改为 canonical，并强制显式 owner 绑定；说明该路径与 gate 谓词同源。
3. 测试
   - 新增 `docs/system/workspace/scripts/tests/test-progress-path-contract.py`：从 skill 文本抽取示例路径，断言 `is_progress_path` 识别 canonical、识别 legacy、拒绝旧 epic 级路径；断言无绑定 progress 解析不出 owner。
   - 扩展 `docs/system/workspace/scripts/tests/test-governance-merge-gate`：新增 canonical bound 通过、unbound 拒绝两条场景。
4. 架构索引：新增 story `gate/progress-artifact-binding`，更新 `docs/epics-map.svg`。

## Dev-Loop Handoff

- 先跑 RED：新测试在现有代码上失败（谓词不存在 / canonical 路径不被识别）。
- 再实现 gate 与 skill 修改。
- GREEN：新测试与既有门禁全量回归通过。
- 交付证据写入 `verification/test-evidence/` 并在 pre-tests.md 逐条回写。

## 非目标

- 不迁移历史 legacy progress。
- 不修改 review verdict 规则、phase_state 时序。
- 不触碰 raw-20261206T064906Z 的实现范围。
