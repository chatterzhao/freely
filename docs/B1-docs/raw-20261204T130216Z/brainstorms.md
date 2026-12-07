---
b1_id: B1-20261204T130216Z
phase_state: completed
source_raw: raw-20261204T130216Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL0H4D
produced_candidate: C-20261204T130216Z-A
created_at: 2026-12-07
---

# B1_IBM: runtime 未初始化局部变量致 start/stop 崩溃

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

**关键词族（≥3 组，检索 docs/、bin/、.freely/）**

| 族 | 关键词 | 主要命中 |
|---|---|---|
| 变量名 | `recovered` / `watchdog_candidates` / `dispatcher_candidates` / `supervisor_candidates` | runtime/freely:18367-18512（recovered）、:22218-22315（三个 candidates） |
| 命令名 | `freely start` / `freely daemon stop` / `manager_runtime_recover_workers_if_needed` / `stop_project_runtime` | runtime/freely:cmd_start、cmd_daemon_stop；tests/test-freely-daemon-command-semantics、tests/test-freely-manager-runtime-recovery-* |
| 机制名 | `set -euo pipefail` / `unbound variable` / `local x=0` | runtime/freely:20-27；docs/B1-docs/raw-20260629T165403Z、raw-20260712T124601Z、raw-20261114T111702Z |
| raw key | `raw-20261204T130216Z` / `raw-20261130T135652Z` / `IL067Y` | 本 issue.md；milestones.md M-20261130T135652Z-A；gitee open IL067Y |

**一个功能可能有多份文档**：runtime 的 shell 严格模式既有模块头注释（:20-27）、函数体内联注释、历史 B1 头脑风暴与既有测试夹具四种载体。只读 raw issue 正文会漏掉「stop 路径还有另外两个同类变量」以及「历史上已有多起 unbound 先例」；只读历史 B1 会把别处的修法误套到本处。

**三类分层表**

| 层级 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | docs/system/workspace/scripts/runtime/freely:18363-18512、:22218-22315 | 现状真相，判定依据 |
| 历史局部文档 | docs/B1-docs/raw-20260629T165403Z、raw-20260712T124601Z、raw-20260701T024449Z、raw-20261114T111702Z | 同类 bug 先例，仅作背景，不能当本处现状 |
| 当前权威恢复点 | tests/test-freely-daemon-command-semantics、tests/test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough:125 | 既有验收标准与可复用的 sourced probe seam |

**矛盾清单**

1. raw issue.md:60 只点名 `recovered` 与 `watchdog_candidates`，但当前 `stop_project_runtime` 中 `supervisor_candidates`（:22304/:22309）与 `dispatcher_candidates`（:22276/:22288）同样未初始化即被 `[[ -n "$var" ]]` 引用。按字面只修两处，stop 路径会在下一处继续崩，无法满足「daemon stop 不再报 unbound variable」。
2. develop 刚合并的分支名 `fix/raw-20261130T135652Z-daemon-stop-unbound` 看起来像已覆盖本问题；但其 `candidates.md` 的实际范围是「checkpoint-guard 回归测试修复与 bad substitution 锁定」，未触及本处变量——按标题判 dropped 会误杀。
3. 历史 B1 把 unbound 归因于具体变量（AI_MODE / args / PROJECT_ROOT）并各自修法；本问题是函数内局部变量声明未初始化，变量与触发路径都不同，不能复用「补 `${VAR:-}`」的散点写法。

**二元决策**：**继续**（方向：保持 strict mode，在两个函数作用域内把全部同类局部变量初始化为 0 / 空串；不改业务逻辑）。无覆盖者。

### 外部锚点（引用原文，至少两类）

- 门禁源码注释/理由：runtime/freely:20-24「sourcing must not change the caller's shell options nor kill it when a library file is missing…only the direct-execution path opts into strict mode and exits」；:27「`set -euo pipefail`」——strict mode 是有意设计，不是要去掉的东西。
- 既有验收测试：tests/test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough:125「`recovered="$(manager_runtime_recover_workers_if_needed "$project")"`」——提供可直接调用的 RED seam；tests/test-freely-daemon-command-semantics 钉住 stop 命令语义。
- 既有同类实现/先例：docs/B1-docs/raw-20260712T124601Z/issue.md「`AI_MODE` 缺少默认值，session rotation 时 set -u 导致 unbound variable crash」；docs/B1-docs/raw-20261114T111702Z/brainstorms.md「`... line 25095: PROJECT_ROOT: unbound variable`…`set -u` 下…绕过 `|| true` 与重定向防护直接杀死整个进程」——同类根因与「必须初始化而非吞掉错误」的修法先例。
- raw issue：docs/B1-docs/raw-20261204T130216Z/issue.md:49-68「`recovered: unbound variable`」「`watchdog_candidates: unbound variable`」「期望修复：对应函数作用域内、使用前初始化…不改其它逻辑」。

### 判定（五选一，附证据）

**bug**。设计正确：strict mode（`set -euo pipefail`）在 runtime 直接执行路径是刻意启用的契约；实现不完整：两个函数的局部变量在声明处未初始化，特定分支（skip continuity / 无 pid 文件）下首次引用即触发 shell 级致命错误。不是设计偏差，也不是门禁缺失。

### 与既有断言的冲突

无强制冲突。既有断言（strict mode 保持、stop 只终止本项目拥有的 pid、recovered 为数字计数）必须全部保持为真；修复只能补初始化，不得关闭 `set -u`、不得用 `|| true` 吞错、不得放宽 pid 归属校验。

### 影响面

`docs/system/workspace/scripts/runtime/freely` 中 `manager_runtime_recover_workers_if_needed`、`stop_project_runtime` 两个函数；新增/调整对应行为测试；不改 CLI 接口、不改门禁脚本、不动 `.githooks/`、不动平台适配器。

## 0.1 全局适配反思（四问）

- **Q1 类别**：流程能力（runtime 可靠性 bug 修复）。
- **Q2 职责边界**：与 runtime 的 strict mode 契约、进程归属校验共享职责；最终判定归 runtime 函数自身。本修复只在函数作用域内初始化变量，不改变「谁有权终止哪个 pid」的判定。
- **Q3 结构性冲突**：不会要求「每文档一工位」「每次同步都走 IBM」，也不引入第二套 shell 选项管理；仍然是单文件局部修复。
- **Q4 门禁失配**：现有 governance gate 测路径/身份/字段一致性，不覆盖 `set -u` 下局部变量首次引用这一维度；因此通过新增行为断言（RED→GREEN）验证，不绕过也不放宽任何现有人群门禁。

## 1. 发散：候选方案

- **A 关闭 / 全局 `set +u`：否决**。直接违反 runtime/freely:20-27 的 fail-fast 契约，且会掩盖其它真实未绑定变量。
- **B 每个使用点写 `${var:-}` 守卫：否决**。四个变量散点补丁，未来新增分支仍会漏；也会把「空集合」与「未初始化」混为一谈。
- **C 函数开头集中初始化（选定）**：`recovered=0`、`watchdog_candidates=""`、`dispatcher_candidates=""`、`supervisor_candidates=""` 在声明处完成。集中、最小、保持 strict mode 与全部既有语义。
- **D 重构拆分 stop_project_runtime：否决**。超出 raw 范围（raw 明确要求「不改其它逻辑」），引入无关回归面。

## 2. 收敛：修改边界

仅两处：
1. `manager_runtime_recover_workers_if_needed`：`recovered` 在声明处初始化为 `0`（覆盖 `skip_continuity_recovery=true` 分支）。
2. `stop_project_runtime`：`watchdog_candidates` / `dispatcher_candidates` / `supervisor_candidates` 在声明处初始化为空串（raw 点名的 `watchdog_candidates` 加同一函数内两个同类变量，否则下一处仍崩）。

保留 `:27` 的 strict mode、pid 归属校验、`printf '%s\n' "$recovered"` 返回值语义与去重终止逻辑完全不变。

## 3. 关键设计点

1. 初始化放在 `local` 声明行（如 `local ... watchdog_candidates="" ...`），确保任何分支进入函数后变量已绑定；这是最小且可静态核对的改法。
2. RED 采用两层：函数级 sourced probe（`manager_runtime_recover_workers_if_needed "$project" true` 与无 pid 文件的 `stop_project_runtime`）+ CLI 级 fixture（`freely daemon stop --project <fixture>`）。
3. GREEN 判定：同一套 probe/CLI 不再出现 `unbound variable`，`bash -n` 通过，既有 daemon/recovery 测试全绿。

## 4. 风险与回退

- 同一函数内补两个未被 raw 点名的变量属于「同类根因完整修复」，不是范围蔓延：不补则验收项「daemon stop 不再报 unbound variable」无法成立。
- `set -u` 下初始化后，空集合仍走原有 `if [[ -n "$var" ]]` 假分支，行为与历史一致（历史未初始化时根本走不到这里）。
- 若真实环境仍能复现 unbound，应回到 B1 重新定位变量，而不是放宽门禁。

## Decision: Option C

## Candidate

- candidate_id: C-20261204T130216Z-A
- status: promoted
- milestone: M-20261204T130216Z-A
- promoted_issue_id: I-20261204T130216Z-A
