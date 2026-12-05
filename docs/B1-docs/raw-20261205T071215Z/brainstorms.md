---
b1_id: B1-20261205T071215Z
phase_state: completed
source_raw: raw-20261205T071215Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL0MPD
produced_candidate: C-20261205T071215Z-A
created_at: 2026-12-05
---

# B1_IBM: ACP 工具配置 git-untracked 化（custom-tool-registry.toml + example + 组装）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名: `tool-registry` / `tool-registry-query` / `_merge_registries` / `~/.freely/tool-registry.toml` → `docs/system/workspace/scripts/runtime/tool-registry-query.py`
  - 校验名: `harness-status` / `harness-select` / `doctor` → `bin/`、`docs/system/workspace/scripts/runtime/`
  - 初始化名: `freely init` / `config.toml` 生成 → `bin/freely`、`docs/system/workspace/scripts/runtime/freely`
  - 治理名: `develop 保护` / `职责分层` → `docs/CONSTITUTION.md §2/§11.2`、`docs/LAWS.md`
- 怀疑多份文档: 是——当前实现（tool-registry-query.py）、系统数据（tool-registry.toml）、治理边界（CONSTITUTION）
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/tool-registry-query.py`（读系统 + 合并 `~/.freely/tool-registry.toml`，user 整块覆盖）——权重：现状
  - 历史局部文档: 无独立文档
  - 当前权威恢复点: `docs/system/workspace/tools/tool-registry.toml`（系统支持 schema）+ `tool-registry-query.py`（解析真源）
- 矛盾清单: **校验器≠运行时**——`harness-status`/`doctor` 倾向只读系统 registry，运行时另合并 `~/.freely` → 同一 registry 两套可见性。
- 二元决策: **继续**（补"项目本地 git-untracked custom 层 + 校验器读组装结果 + init 生成"）。

### 外部锚点（引用原文，≥2 类）
- 既有实现 `tool-registry-query.py::_merge_registries`：「`merged[key] = value  # user overrides entire tool section`」——已是"整块覆盖、用户为准"语义，本设计沿用。
- 既有配置 `tool-registry.toml`：含 `[claude]/[codex]/[opencode]/[cline]`——系统支持集合。
- 治理 `docs/CONSTITUTION.md §2`：develop 不可直接改/提交；"往 tracked tool-registry.toml 里塞 ACP 配置"违反此约束。
- 治理 `docs/CONSTITUTION.md §11.2`：「skills 可补充更细执行细节，但不得违反宪法边界或覆盖法律门禁结论」。
- 设计意图 `docs/PROJECT_INTENT.md`：外部 AI tooling 是 Freely core 编排的执行提供层 → 用户自定义 ACP 应可自助接入。

### 判定（五选一）
- **设计不完整**：系统 registry 只有 home-global 覆盖（`~/.freely`），缺"项目本地、git-untracked 的 custom 层"；且校验器与运行时对同一 registry 的可见性不一致。→ 补 `custom-tool-registry.toml` 项目本地层 + 校验器读组装结果 + init 生成。

### 与既有断言的冲突
- 无（新增一层，不改既有"整块覆盖/用户为准"语义）。

### 影响面
- `tool-registry-query.py`（合并顺序 + 项目 custom）、`harness-status`/`harness-select`/`doctor`（读组装结果）、`freely init`（生成 `custom-tool-registry.toml`）、新增 `tool-registry.toml.example`（tracked 参考）+ `custom-tool-registry.toml`（git-untracked）。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（配置分发 / 能力接入）
- Q2 职责边界: 与 `tool-registry-query.py`（唯一 registry 解析真源）共享；最终判定归它。
- Q3 结构性冲突: 无——不改"一 issue 一工位"等反设计。
- Q4 门禁失配: 必须确保校验器与运行时读同一份 effective config，否则"校验器≠运行时"持续。

## Input
- raw-20261205T071215Z（Gitee `IL0MPD` / GitHub `#4840`），feat，P2。

## Problem
把 ACP 配置写进 tracked `tool-registry.toml` 违反 develop 纪律；用户无法自助加自定义 ACP；版本升级无法安全合并；校验器≠运行时（详见 issue.md）。

## Decision
**继续**，采用方案 A（stale-override 安全）：`custom-tool-registry.toml` 默认留空（仅格式注释），系统默认永远来自 tracked `tool-registry.toml`；运行 + 校验都读「system tool-registry.toml + ~/.freely/tool-registry.toml(home) + 项目 custom-tool-registry.toml」组装结果，按整块 `[tool]` 去重、**custom 为准**。

## 下一跳
- 产出 candidate `C-20261205T071215Z-A`（promoted）→ 进入 `freely-doc-B2_IBM-execution`。