---
b1_id: B1-20261209T080531Z
phase_state: completed
source_raw: raw-20261209T080531Z
source_url: https://github.com/chatterzhao/freely/issues/5188
produced_candidate: C-20261209T080531Z-A
created_at: 2026-12-09
---

# B1_IBM: harness 校验器对齐 acp-tool-config overlay（消除「校验器≠运行时」）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 `docs/`、`bin/`、`.freely/`）:
  - 机制名: `tool-registry` / `tool-registry-query` / `_resolve_registry` / `_overlay` / `acp-tool-config` → `docs/system/workspace/scripts/runtime/tool-registry-query.py`
  - 校验名: `harness_status` / `harness_config` / `harness-status` / `harness-select` / `REGISTRY_PATH` → `docs/system/workspace/scripts/runtime/harness_status.py`、`harness_config.py`、`bin/harness-select`、`bin/harness-status`
  - 消费者名: `tool-registry-query` 的调用方 → `ensure-acp-binary`、`ensure-codex-acp`、`freely`、`paths.sh`、`tool-launchers.sh`、`deploy-skills`、`start-lead-agent.sh`
  - 治理名: `校验器≠运行时` / `PR2` / `显式记录缺口` → `docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/prd.md`、`code-reviews/implementation-decision-note.md`
- 怀疑多份文档: 是——当前实现（`tool-registry-query.py` 4 层 overlay）、校验器实现（`harness_*` 直读）、治理记录（PRD 第 35 行 + implementation-decision-note 的 `boundary_non_goals`）
- 三类分层表:
  - 当前生效实现: `tool-registry-query.py::_resolve_registry`（4 层 overlay，整块 `[tool]` 覆盖）——权重：运行时真源
  - 历史局部文档: `docs/B1-docs/raw-20261205T071215Z/`（把「校验器≠运行时」列为问题 #4，但未单独开 issue 承接）
  - 当前权威恢复点: `docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/prd.md`（第 35 行「明确不在本 PR（PR2）」+ `implementation-decision-note.md` 的 `residual_risk`）
- 矛盾清单:
  1. `harness_status.py:20` 与 `harness_config.py:14` 硬编码 `REGISTRY_PATH` 直读系统 registry，而运行时经 `tool-registry-query.py` 读组装结果 → 同一 registry 两套可见性。
  2. `harness_config._health` 读 `.freely/config.toml` 的 `FREELY_ACP_<TOOL>_BIN`（能解析出 binary），但 `capabilities` / `acp` 判定读系统 registry → 同一份 validate 输出里 `health.ok=true` 与 `acp=false` 自相矛盾。
- 二元决策: **继续**（补 PR1 显式推迟的校验器对齐）。

### 外部锚点（引用原文，≥2 类）

- 权威恢复点 `docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/prd.md:35`：「**校验器对齐**：`harness_status.py` / `harness_config.py` 目前**直接读** `tool-registry.toml`，未走 query，故仍存在"校验器≠运行时"。本 PR **不**改它们（避免扩大改动面、牵动既有 harness 测试），在 PR2 统一对齐。这是已知、显式记录的缺口，不谎称已修。」
- 权威恢复点 `implementation-decision-note.md` 的 `residual_risk`：「校验器（harness-status / doctor / harness-select）未走合并读取，自定义 ACP 在运行时可用、但校验状态可能仍显示 unknown；PR2 统一到 assembled effective config。」
- 既有实现 `tool-registry-query.py::_resolve_registry`：「system tool-registry.toml < `~/.freely/tool-registry.toml` < `~/.freely/acp-tool-config.toml` < `<root>/.freely/acp-tool-config.toml`」——已是运行时真源，校验器应改为复用而非另写一份。
- 既有单元测试 `docs/system/workspace/scripts/tests/unit/t-acp-tool-config-overlay-01.sh`：已用 `importlib.util.spec_from_file_location` 加载 `tool-registry-query.py` 并直接断言 `_merge_registries` / `_find_project_root` / `_overlay` —— 证明该模块可被外部 import 复用，是接线校验器的既有可行路径。
- 治理 `docs/CONSTITUTION.md §2`：develop 不可直接改/提交；校验器对齐属 tracked 源码改动，必须走工位流程。

### 判定（五选一）

- **实现未达标（已知缺口未闭合）**：PR1 只交付了「运行时能认自定义 ACP」，把「校验器能认」显式推迟到 PR2 且未开承接 issue。距 `raw-20261205T071215Z` 验收标准「运行时 + harness-status 都认（读组装结果），无需改 tracked 文件」仍差一半。→ 本 issue 承接 PR2 的校验器对齐部分。

### 与既有断言的冲突

- 与 PR1 的 `boundary_non_goals` 不冲突：PR1 声明「本 PR 不改 `harness_status.py` / `harness_config.py`」，本 issue 正是其后续，不回溯修改 PR1 已合并内容。
- 需注意的边界：`raw-20261205T071215Z` 验收里的 `freely init` 渲染与 `acp-tool sync|reset` 仍属 PR2 其他部分，**不在本 issue 范围**（init 发现缺口已另开 `raw-20261209T080840Z`）。

### 影响面

- `docs/system/workspace/scripts/runtime/harness_status.py`（`load_registry` / `REGISTRY_PATH` / `main` 中 registry 装配点）
- `docs/system/workspace/scripts/runtime/harness_config.py`（`REGISTRY_PATH` / `_registry`）
- 新增或扩展测试：`docs/system/workspace/scripts/tests/` 下 harness 相关 AT（`test-harness-config.py` / `test-harness-status.py` / `test-harness-role.py` / `test-harness-e2e.py` 已存在，需确认不回归）
- 不改 `tool-registry-query.py` 合并语义；不改 `tool-registry.toml` 内容

## 0.1 全局适配反思（四问）

- Q1 类别: Freely 可复用能力（runtime 校验器），非项目特定例外。
- Q2 职责边界: registry 解析真源归 `tool-registry-query.py`；校验器只做「读同一份 effective registry + 判定」，不得另立解析实现。
- Q3 结构性冲突: 无——不改「一 issue 一工位」，不改 overlay 整块覆盖语义。
- Q4 门禁失配: 校验器若继续直读系统 registry，则「配置正确」这一事实无法被 `harness-select apply` / `--strict` 判定，治理门禁与运行时状态长期不一致；本 issue 消除该失配。

## Input

- raw-20261209T080531Z（GitHub `#5188` / Gitee `IL1N3B`），fix，P1。

## Problem

用户在 `acp-tool-config.toml` overlay 中新增自定义 ACP 工具后，运行时可启动，但 `bin/harness-select validate/apply` 与 `bin/harness-status` 报 `unknown tool` / `tool has no ACP adapter`，导致：

1. 正规换 slot 入口 `harness_config.apply()` 对自定义工具恒 `applied: false`
2. 用户无法用校验器自证配置正确
3. `harness_status --strict` 对自定义工具恒失败

根因：`harness_status.py` / `harness_config.py` 硬编码 `REGISTRY_PATH` 直读系统 `tool-registry.toml`，未走 `tool-registry-query.py` 的 `_resolve_registry` 组装。

## Decision

**继续**，采用最小接线方案：让两个校验器复用 `tool-registry-query.py` 的 effective registry 解析，与运行时同源。

- 不重写 registry 解析，不改 `_merge_registries` 整块覆盖语义，不改 4 层优先级
- 校验器侧以 `importlib` 加载 `tool-registry-query.py` 并调用 `_resolve_registry`（沿用 `t-acp-tool-config-overlay-01.sh` 已验证的加载方式）
- 项目根解析需与运行时一致（`FREELY_PROJECT` > cwd 祖先含 `.freely/` > cwd），避免校验器与运行时对「项目 overlay」定位分歧
- 坏 overlay 静默跳过、不崩；无 overlay 时结果与现状完全一致

## 下一跳

- 产出 candidate `C-20261209T080531Z-A`（promoted）→ 进入 `freely-doc-B2_IBM-execution`。
