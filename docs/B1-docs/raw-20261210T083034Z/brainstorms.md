# Brainstorms — raw-20261210T083034Z

## 0. 设计意图审计（先于方案）

关键词广搜：`init 下一步`、`FREELY_REPO_PLATFORMS`、`config.toml.example`、`check-runtime-size`。命中 `docs/system/workspace/scripts/runtime/freely:21695-21697` 的「至少需确认: FREELY_REPO_PLATFORMS」与 :21327 的自动探测写入；`bin/check-runtime-size` 预算 27166。

三类分层：当前生效 = init 已自动探测并写入平台（:21324-21327），下一步框仍要求确认；历史局部 = 初版 issue 未复盘；权威恢复点 = 本 issue 复盘结论「valid-bug（次要），修复方式为删行」。

矛盾清单：下一步框说法与 init 实际行为冲突——框架要求确认已自动填好的键。

二元决策：**继续（实现未完成）** —— 删行即可修复，且契合行数门禁（净减行）。

### 0.1 全局适配四问
- Q1 类别：CLI UX / 流程能力。
- Q2 职责边界：平台探测由 :21324-21327 拥有；下一步框只展示结果，不重复要求确认。
- Q3 结构性冲突：无。
- Q4 门禁失配：行数门禁要求净减行，本修复删 1 行，一致。

## discovery
init 后续提示引导用户确认已完成的动作，并遗漏真正待决策项；仍相关。

## research
- 证据 1：`freely:21327` 自动探测 FREELY_REPO_PLATFORMS 并 log_info。
- 证据 2：`freely:21695-21697` 下一步框要求「至少需确认: FREELY_REPO_PLATFORMS」。
- 证据 3：`freely:21613-21618` 生成 config.toml.example，但下一步框未指向。
- 证据 4：`bin/check-runtime-size` 已超预算，修复必须净减行。

## decision
判定 **实现未完成**，design_verdict=实现未完成。修法：把下一步框第 1 步从 3 行压为 2 行——不再要求确认已填好的 FREELY_REPO_PLATFORMS，改为说明已自动填入并指向 config.toml.example 模板。净减 1 行。anchor_refs: `freely:21327`, `freely:21695-21697`, `bin/check-runtime-size`。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1W6X 。

Decision: 继续实现（已物化 I-20261210T083034Z-A 并完成）。
