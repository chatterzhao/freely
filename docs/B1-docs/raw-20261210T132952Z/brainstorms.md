---
b1_id: B1-20261210T132952Z
phase_state: completed
source_raw: raw-20261210T132952Z
source_url: https://github.com/chatterzhao/freely/issues/5341
produced_candidate: C-20261210T132952Z-A
created_at: 2026-12-10
---

# B1_IBM: freely commands 入口缺少执行位

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 命令名 `freely commands` → `bin/freely:86`、`docs/system/workspace/commands.md`、`docs/B1-docs/raw-20261104T080251Z/brainstorms.md`
  - 机制名 `command_manifest` → `bin/commands`、`docs/system/workspace/scripts/commands/command_manifest.py`、`docs/system/workspace/scripts/tests/test-command-manifest.py`
  - 能力族 `命令 manifest / 覆盖率` → `docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/prd.md`、`docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/code-reviews/pr-review-raw-20261104T080243Z.md`
  - 失败模式 `Permission denied / 100644` → `docs/B1-docs/raw-20261210T132952Z/issue.md`、`git ls-files -s bin/commands`
- 怀疑多份文档：是——命令 manifest 同时存在当前能力真源（prd/pre-tests）、历史 brainstorm、以及本次 raw；不得只读一份就下结论。
- 三类分层表:
  - 当前生效实现：`bin/freely:86` + `bin/commands` + `command_manifest.py`（权重：现状，`freely commands` 的唯一调用链）
  - 历史局部文档：`docs/B1-docs/raw-20261104T080251Z/brainstorms.md`（权重：仅背景，描述立项动机）
  - 当前权威恢复点：`docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/prd.md` 与 `verification/pre-tests.md`（权重：验收真源）
- 矛盾清单：`prd.md` 声称交付物是「`freely commands --json/--coverage`」，但 `test-command-manifest.py` 直接 import `command_manifest.py`，从不执行 `freely commands` 入口；因此测试全绿不代表用户命令可用。此为「验收维度与交付维度失配」。
- 平台 open issue 广搜：`platform-adapter.py search-all "commands" "Permission denied" "executable"` → github=ok（无重复命中）、gitee=unknown（读取失败，不得当作无命中，记 sync-debt）。本 raw 自身为 github #5341。
- 二元决策：继续——这是已有能力（command manifest）的入口不可达 bug，未被其它 issue 覆盖；修法见下。

### 外部锚点（引用原文，至少两类）:
- 实现入口: `bin/freely:86`「exec "$ROOT_DIR/bin/commands" "$@"」——调用方直接 exec 包装脚本，要求该文件可执行。
- 既有验收测试: `docs/system/workspace/scripts/tests/test-command-manifest.py`「spec = importlib.util.spec_from_file_location("command_manifest_under_test", MOD)」——测试绕过包装层，未覆盖 CLI 入口。
- 权威恢复点: `docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/prd.md`「contracts/commands/*.yaml + command_manifest.py + freely commands --json/--coverage」——交付面明确包含 `freely commands`。
- 同类实现对照: `git ls-files -s bin/commands` → `100644`；`git ls-files -s bin/freely bin/evidence bin/issue-index` → 均为 `100755`。
- 判定（五选一，附证据）: 实现偏差——功能已按 PRD 实现，但包装脚本文件模式为 100644，导致 `freely commands` 在干净 clone 下必然失败（实测 rc=126）。
- 与既有断言的冲突: 无。`test-command-manifest.py` 断言的是 manifest 内容与覆盖率，本修复不改变 manifest 语义，只修复入口可达性。
- 影响面: `bin/freely` 分派逻辑、`bin/commands` 文件模式、新增入口级 RED 测试；不改契约与门禁判据。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（既有命令入口不可达的 bug 修复），非生命周期/副本传播变更。
- Q2 职责边界: `command_manifest.py` 拥有清单真源；`bin/freely` 拥有命令分派；最终判定由入口级测试给出。
- Q3 结构性冲突: 无。不要求「每个命令一个工位」，也不改变 manifest 生成规则。
- Q4 门禁失配: 现有门禁测 manifest 内容与覆盖率（内容维度），本 bug 在入口可达性（执行维度）；不绕过门禁，而是新增入口级测试补齐判据。

## Input
- raw-20261210T132952Z（github #5341），P2，2026-12-10 由 dogfood 过程中发现并通过 `freely feedback` 登记。
- 复现：在项目根目录执行 `bin/freely commands` → `bin/freely: line 86: .../bin/commands: Permission denied`，rc=126。

## Problem
- `bin/commands` 以 100644 提交，而 `bin/freely` 用 `exec "$ROOT_DIR/bin/commands"` 直接执行；干净 clone 下该命令永久不可用。
- 根因是「测试只 import 实现模块、不执行 CLI 入口」造成的验证盲区，而非 manifest 实现错误。

## Brainstorm
### Option A: 仅修正 `bin/commands` 文件模式为 100755
- 最小改动，与 `bin/` 其它入口一致。
- 风险：部分平台/文件系统不保留 exec bit，入口仍可能不可达；未补验证盲区。

### Option B: 仅把 `bin/freely` 改为 `exec bash "$ROOT_DIR/bin/commands" "$@"`
- 显式用 bash 执行，不依赖 exec bit，跨平台更稳。
- 风险：与 `bin/freely` 中其它 `exec "$ROOT_DIR/bin/..."` 写法不一致；文件模式仍是 100644。

### Option C: 两者都做 + 新增入口级 RED 测试
- 同时修正模式（与同类入口一致）与调用方式（不依赖 exec bit），并用测试钉住「`freely commands` 必须可执行且输出 JSON」。
- 代价：改动面略大，但仍是同一逻辑修复，符合 checkpoint 的「逻辑完整性」判据。

## Decision: Option C
- 理由：根因是入口可达性 + 验证盲区两个面；只改其中一个都会留下复发路径。C 用最小代码改动同时关闭两个面，且不触碰 manifest 语义。
- 不采用 A/B 单独方案的原因如上，各自遗留一个未关闭的失效路径。

## Candidate
- candidate_id: C-20261210T132952Z-A
- status: promoted
- milestone: M-20261210T132952Z-A

## 终态
- phase_state: absorbed — 诉求由 I-20261210T132952Z-A 完整承接（入口模式 + bash 分派 + 入口级测试）。
- absorbed_into: I-20261210T132952Z-A
- 平台副本在 pr-merge 持久化后由 `freely issue-sync promote-finalize raw-20261210T132952Z` 关闭。
