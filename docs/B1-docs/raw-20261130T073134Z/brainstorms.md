---
b1_id: B1-20261130T073134Z
phase_state: completed
source_raw: raw-20261130T073134Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKYZ5R
produced_candidate: C-20261130T073134Z-A
created_at: 2026-11-30
---

# B1_IBM: Windows Git Bash fresh-clone bootstrap

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表：
  - Windows / Git Bash / MSYS / drive-letter / longpaths：`README.md`、`.git/config`、`bin/freely-package`、`docs/system/workspace/worktree-seed.toml`
  - `abs_path_or_fail` / `PROJECT_ROOT` / `load_config` / `resolve_project_or_fail`：`docs/system/workspace/scripts/runtime/freely`
  - `config.toml` / `skip_ibm_gate.allowed_paths` / `config_schema`：`templates/config.toml.example`、`docs/system/workspace/scripts/runtime/freely_config.py`、`docs/B1-docs/raw-20261104T075810Z/`
  - `PYTHONUTF8` / `PYTHONIOENCODING` / `subprocess text=True` / GBK：`bin/freely`、`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/gitee-issue.py`
  - `wt-create` / `sync-tooling` / `worktree_seed` / `agent-table.toml`：`docs/system/workspace/scripts/worktree/wt-create`、`docs/system/workspace/worktree-seed.toml`
  - `freely-package` / `install-state` / `BIN_LINK` / `OUTPUT`：`bin/freely-package`、`docs/system/workspace/scripts/quality/install_state.py`
- 怀疑多份文档：是。README 描述目标流程，模板描述期望配置，runtime 才是当前执行事实；历史 config/install/worktree issue 只提供边界，不能替代当前 Windows 实测。
- 三类分层表：
  - 当前生效实现：`bin/freely`、`bin/freely-package`、`docs/system/workspace/scripts/runtime/freely`、`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/gitee-issue.py`、`docs/system/workspace/scripts/worktree/wt-create`、`docs/system/workspace/worktree-seed.toml`
  - 历史局部文档：`docs/B1-docs/raw-20261104T075810Z/`（config schema 诊断）、`docs/B2-docs/command-wrapper/install-command-parity/`（安装态 parity）、`docs/B2-docs/worktree-lifecycle/worktree-seed/`（seed 投影）
  - 当前权威恢复点：`docs/CONSTITUTION.md` §15/§16、`docs/LAWS.md` §2/§15、`docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md`
- 矛盾清单：
  - README 声称 `freely init` 会写入配置，但 `cmd_init` 在创建 `.freely/config.toml` 前没有 `mkdir -p .freely`。
  - 模板注释称后续 init 只补缺失字段，但已有 config 时 init 直接拒绝；平台门禁又在 agent-table 释放前退出。
  - `config.toml.example` 的 `allowed_paths` 是 TOML list，init 产物却被写成字符串。
  - `freely-package` 声称原子激活，但 Windows 路径被 Python 转成反斜杠后直接交给 Bash `dirname/cd`，触发错误的外部路径判断。
  - `wt-create` 声称同步 tooling，但 `sync-tooling` 失败被 `|| true` 静默吞掉；后续 raw pull/seed 才暴露缺配置。
  - `worktree-seed.toml` 要求符号链接，README/doctor 却没有 Windows Developer Mode 预检。
- 二元决策：继续。方向是修复 fresh-clone bootstrap 的跨平台路径、配置物化和依赖/权限预检；编码由独立 raw 拥有，不做 Windows 之外的重构。

### 外部锚点（引用原文，至少两类）

- 设计文档：`README.md:108-133` 的快速开始要求 clone 后执行 `freely init` 和 `freely doctor`；当前 Windows fresh clone 无法完成这两步。
- 硬约束：`docs/CONSTITUTION.md:328-340` 要求配置变更先备份；`docs/CONSTITUTION.md:342-354` 要求 Freely 自举不得绕开治理链。
- 法律：`docs/LAWS.md:47-101` 要求 worktree 与保护分支纪律；`docs/LAWS.md:569-581` 要求配置备份与恢复证据。
- 既有验收：`docs/B1-docs/raw-20261104T075810Z/brainstorms.md:37` 明确安装态不保证 PyYAML，doctor 必须 fail-closed；本轮 fresh clone 连 PyYAML 都未声明，属于同一依赖预检缺口。
- 门禁源码：`docs/system/workspace/scripts/runtime/freely:1293-1300` 的 `abs_path_or_fail` 只接受 `/` 开头；`:4507-4513` 再次拒绝 `D:/...`。
- 既有同类实现：`docs/system/workspace/worktree-seed.toml:14-19` 将 agent-table 链接作为 required seed，是 Windows symlink 权限需求的直接来源。

- 判定（五选一）：bug。README/init/package/wt-create 的既有设计意图正确，Windows 实现未完成且存在跨脚本表示不一致。
- 与既有断言的冲突：有。config schema 要求 list、init 却写 string；package 安全守卫拒绝真实自家输出；wt-create 的 seed 要求 symlink，但系统预检缺失。应修实现与预检，不放松门禁。
- 影响面：初始化、配置 schema、doctor、feedback/raw pull、worktree 创建、package activate、安装态自检、Windows 文档与测试。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力 + 跨平台实现缺口，核心是 fresh-clone onboarding。
- Q2 职责边界：`freely_config.py`/runtime 拥有配置语义，`bin/freely-package` 拥有安装态，worktree seed 拥有工位初始化，platform adapter 拥有平台 I/O；本轮只统一边界契约，不另造第二套配置真相。
- Q3 结构性冲突：若在每个脚本里各写一次 `D:/` 特判，会产生平台分叉和重复真相；应定义统一路径边界与可测试 helper。不能要求用户手工维护 `D:\d` 映射或关闭门禁。
- Q4 门禁失配：现有 gate 能发现 config 类型错误，却不能阻止 init 生成坏 config；package 路径守卫能阻止危险删除，却把合法 Windows 路径误判为外部路径。应新增生成端校验与 Windows 真值测试，不放宽安全守卫。

## Input

- raw issue：`raw-20261130T073134Z`，Gitee `IKYZ5R`。
- 实际环境：Windows 10 19045、Git Bash 5.2.37、Python 3.13.15、Node 24.22.1。
- 实际阻断链：clone 长路径 → init 缺目录 → doctor 未赋值变量 → config 路径/schema 无效 → feedback 缺 PyYAML → Gitee GBK 编解码 → wt-create sync/seed 缺配置与 symlink 权限 → package 路径误判。
- 现场处置：启用 `core.longpaths=true`、安装 PyYAML、设置 Python UTF-8、启用 Windows Developer Mode 后，标准 `freely wt-create` 恢复模式可创建 dev/test 工位；这些是临时环境处置，不是产品修复。

## Problem

Freely 当前只把 macOS/Linux 作为 README 依赖，Windows 用户即使使用 Git Bash，也会在 fresh clone 的 init、doctor、wt-create、package activate 任一阶段被不同路径表示、配置物化与系统权限预检阻断。文本编码已拆分为独立 raw `raw-20261130T095609Z`，本 issue 只负责路径、配置、依赖/权限预检，并消费该编码 issue 的统一 I/O 契约。

## Brainstorm

### Option A: 在每个 Windows 报错点增加局部特判

- 优点：改动点少、短期最快。
- 缺点：路径和配置逻辑散落到 runtime/package/seed，后续新增平台仍会复发；无法证明 macOS/Linux 不回退。
- 结论：否决。

### Option B: 统一边界契约 + fresh-clone 端到端门禁

- 路径：Bash 与 Python 都接受 POSIX 与 drive-letter 绝对路径；配置保留原生 Windows 路径供 Python 使用，Bash 校验接受 `^[A-Za-z]:/`；package 用统一 canonical path 比较。
- 编码：消费 `raw-20261130T095609Z` 的统一 UTF-8 helper，不在本 issue 重复实现或修改平台适配器编码边界。
- 配置：init 先建目录，正确初始化局部变量，保留 TOML 类型，释放 agent-table，失败可诊断。
- 依赖/权限：声明 PyYAML，doctor/init 预检；agent-table 保持 symlink 单一真相，Windows 无权限时 fail-fast 并指向 Developer Mode，不静默复制或硬链接回退。
- 生命周期：sync-tooling 失败显式告警；wt-create fresh clone 端到端测试覆盖 dev/test seed。
- package 安全：用 Path.resolve 同时规范化 HOME/OUTPUT/BIN_LINK，输出必须位于 versions 根内；拒绝 `..`、根目录和符号链接逃逸，并保留危险输出负向测试。
- Windows launcher：Git Bash 使用无扩展 `freely` launcher；原生 Windows terminal 额外生成 `freely.cmd`，两者指向同一激活版本。
- 优点：单一契约、可测试、可扩展到其他 Windows 工具链。
- 缺点：需要跨多个脚本修改，必须补真实 Windows 证据与回归测试。
- 结论：推荐。

### Option C: 只支持 WSL/macOS/Linux

- 优点：避免直接支持 Windows 原生工具链。
- 缺点：用户当前就在 Windows + Git Bash；README 未声明限制，且会继续产生“看似支持、实际阻断”的体验。
- 结论：否决作为本轮修复；WSL 可作为后续独立支持边界讨论。

## Decision: Option B

以统一路径边界、配置物化和 fresh-clone 端到端验收修复 Windows bootstrap；文本编码依赖 `raw-20261130T095609Z` 先交付。symlink 不回退为复制，package 不放宽 containment 守卫。所有修改仍走 B1→B2→RED→dev→test→guarded PR/merge，不通过关闭 hook、删除 seed 或绕过 package 安全守卫来解决。

### 测试层级决策

- Unit：路径规范化、TOML 类型保留、变量初始化、canonical containment、launcher 选择。
- Integration：init → doctor → sync-tooling → wt-create dev/test seed → package activate → install-state-check。
- End-to-End：真实 Windows fresh clone + Git Bash，覆盖 Developer Mode 关闭时的 fail-fast 与开启后的成功路径；macOS/Linux 同链路回归。
- Real-Environment：保留 Windows 真机日志与安装态命令输出，不能用 mock 替代。

## Candidate

- candidate_id: C-20261130T073134Z-A
- status: needs_research
- milestone: M-20261130T073134Z-A
- next_action: 独立 acceptance review 后转为 promoted，进入 B2 物化实现规格与 pre-tests
- revisit_trigger: acceptance review 完成，或 Windows 路径/权限约束出现新证据
