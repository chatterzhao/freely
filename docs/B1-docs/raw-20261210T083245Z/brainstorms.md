---
b1_id: B1-20261210T083245Z
phase_state: completed
source_raw: raw-20261210T083245Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WJB
produced_candidate: C-20261210T083245Z-A
created_at: 2026-12-11
---

# B1_IBM: init 校验先于模板落地，greenfield 无法 bootstrap

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
- 功能名: `init` / `bootstrap` / `greenfield` → `docs/system/workspace/scripts/runtime/freely:21183` (`cmd_init`), `docs/B1-docs/raw-20260323T143500Z/candidates.md`
- 机制名: `materialize` / `template_dir` / `skip/force` → `docs/system/workspace/scripts/runtime/freely:21652`, `templates/PROJECT_INTENT.md.template`, `templates/CONSTITUTION.md.template`
- 字段名: `PROJECT_INTENT` / `CONSTITUTION` / `intent file not found` → `freely:21237`, `README.md`
- 命令名/门禁名: `freely init --auto` / `check-runtime-size` / `.size-budget` → `docs/system/workspace/scripts/runtime/.size-budget`, `bin/check-runtime-size`
- 相关 raw key: `20260323T143500Z` / `20261208T160811Z` / `20260405T235800Z` → `docs/B1-docs/`, `docs/B2-docs/`

怀疑多份文档: 是——一个功能（init bootstrap）同时存在「当前实现（freely cmd_init）」「历史局部文档（raw-20260323T143500Z 的 proposed candidate）」「当前权威恢复点（raw-20261208T160811Z 已 absorbed 的 I-* + 本 raw 的复核结论）」，只读一份必误判。

三类分层表:
- 当前生效实现: `docs/system/workspace/scripts/runtime/freely:21183-21711`（权重：现状，校验 21237 早于模板循环 21652）
- 历史局部文档: `docs/B1-docs/raw-20260323T143500Z/candidates.md`（权重：仅背景，candidate 仍 proposed，未 materialize）
- 当前权威恢复点: `docs/B2-docs/runtime/doctor-install-state/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md`（权重：当前真相，已完成的 init bootstrap followthrough）

矛盾清单:
- `raw-20260323T143500Z` 要求「空仓 bootstrap」统一语义，但当前 `cmd_init` 校验先于落地，greenfield 必失败——设计意图与实现冲突。
- `README.md`「初始化一个项目」示例假定 `PROJECT_INTENT.md`/`CONSTITUTION.md` 已存在；本 raw 证明该示例只在非 greenfield 场景成立——文档与实现冲突。
- `raw-20261208T160811Z`（GH #5145）已吸收 init runtime 同步，但未覆盖「校验/落地顺序」——部分覆盖，非重复。

平台 open issue 广搜表（`platform-adapter.py search-all init bootstrap greenfield`）:
- gitee/IL1WJB: [RAW-20261210T083245Z] init 校验先于模板落地 —— 本 issue（自己）
- gitee/IL1WLQ: init 下一步提示要求确认 FREELY_REPO_PLATFORMS —— 可证伪断言「auto-fill 需确认」；不同 claim，部分覆盖，验证结果=未决（不同 scope）
- gitee/IL1WMJ: init 忽略 --intent/--constitution/--reasoning-effort —— 可证伪断言「参数解析后不使用」；不同 claim，部分覆盖
- gitee/IL1WN7: init 不登记 ~/.freely/projects.tsv —— 不同 claim，部分覆盖
- 各平台 `ok`；未发现与本 raw 同一 claim 的重复 issue。

多 issue 治理表: 上述命中均为「部分覆盖」——保留各自 issue，本 raw 只负责「校验/落地顺序 + --auto 先 materialize 再校验」，交叉引用同批 init 问题。

二元决策: **继续**——这是 valid-bug（实现偏差），不是设计问题，也不是被覆盖项。方向：让 init 在 `--auto`/`--scaffold` 下先从 `templates/*.md.template` materialize 缺失的 `PROJECT_INTENT.md`/`CONSTITUTION.md`，再做存在性校验与配置写入；实现外抽到 `bin/` 或 `scripts/runtime/*.py` 以满足 runtime 行数净减约束。

### 外部锚点（引用原文，至少两类）:
- 设计文档: `docs/B1-docs/raw-20260323T143500Z/candidates.md`「`freely init` 当前缺少"目录接管 + 空仓 bootstrap + 逐项 skip/force"这条统一语义」
- 设计文档: `docs/PROJECT_INTENT.md` 中 bootstrap 相关约束（greenfield 场景应可初始化）
- 既有同类实现: `docs/B2-docs/runtime/doctor-install-state/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md`（已完成的 init bootstrap followthrough）
- 门禁源码/配置: `docs/system/workspace/scripts/runtime/.size-budget`「runtime 行数预算」+ 本 raw 复核「27309 行 > 27166，门禁要求 extract a subcommand into bin/」

判定（五选一，必须给证据）: **bug（实现偏差）**——存在性校验（`freely:21237`）先于模板落地（`freely:21652`），导致 greenfield 的 `--auto` 必失败，且 init 自带模板永远不被使用。

与既有断言的冲突: 有——`README.md` 的「初始化一个项目」示例与 greenfield 现实冲突；修法是改实现（重排 init 步骤），不改 README 的设计意图。

影响面: `cmd_init` 步骤顺序；`bin/check-runtime-size` 预算契约；`--auto` 非交互 contract；`templates/` 消费路径。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（init bootstrap 的非交互步骤重排），附带治理元数据（runtime 行数合规）
- Q2 职责边界: 与 `raw-20261208T160811Z`（init runtime sync）共享 init 入口职责；最终判定属于 `cmd_init` 的步骤图本身
- Q3 结构性冲突: 若字面实现为「每个缺失文件都新建工位」则为反设计——本修复限定在单一 init 工位内，不产生反设计
- Q4 门禁失配: `check-runtime-size` 测的是行数维度，本轮变更维度是步骤顺序——一致；但修复必须净减行或外抽，不得放宽预算

## Input
- raw issue `raw-20261210T083245Z`（gitee IL1WJB / github #5264），P1，2026-12-10 提出，2026-12-11 复核后仍有效。
- 复现：`mkdir newproj && cd newproj && git init` 后 `freely init --project "$PWD" --intent "$PWD/docs/PROJECT_INTENT.md" --constitution "$PWD/docs/CONSTITUTION.md" --auto` → `[ERROR] intent file not found`。

## Problem
- `cmd_init` 的存在性校验在 `freely:21303-21311`（实际日志点 21237），模板复制循环在 `freely:21694-21711`（21652+）。校验先于任何模板落地，导致 `--auto` greenfield 必失败，且 PROJECT_INTENT/CONSTITUTION 模板永远被 skip。

## Brainstorm
### Option A: 在 cmd_init 内把模板落地提前到校验之前
- 直接改 `freely` 本体。违反 runtime 行数预算（已超 143 行），且会让本已超预算的 `freely` 更大。否决。

### Option B: 抽出 `bin/init-materialize` / `scripts/runtime/*.py` 辅助，cmd_init 调用
- 把「materialize 缺失模板文件」逻辑外抽到独立脚本，`cmd_init` 在校验前调用；净减 `freely` 行数或至少不增。符合门禁要求。采纳。

### Option C: 要求用户预先手动创建两份文档（status quo）
- 即当前行为，greenfield 无法 bootstrap。否决。

## Decision: Option B
- 理由：既修复 greenfield bootstrap，又满足 `check-runtime-size`「extract a subcommand into bin/」的门禁方向。契约：`--auto` 下先 materialize 再校验；非 `--auto` 行为不变。

## Candidate
- candidate_id: C-20261210T083245Z-A
- status: promoted
- milestone: M-20261210T083245Z-A
