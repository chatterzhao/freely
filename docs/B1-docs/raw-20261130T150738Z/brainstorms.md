---
b1_id: B1-20261130T150738Z
phase_state: completed
source_raw: raw-20261130T150738Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKZ4S0
produced_candidate: C-20261130T150738Z-A
created_at: 2026-12-07
---

# B1_IBM: freely-package 缺 .freely/tool-boundary-bootstrap.md 时打包中止

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 `docs/`、`bin/`、`.freely/`）:
  - 文件名 `tool-boundary-bootstrap` → `docs/system/workspace/package-allowlist.txt:59`、`docs/system/workspace/worktree-seed.toml:31-35`、`docs/system/workspace/scripts/runtime/freely:6069`（write_project_tool_boundary_bootstrap_file）
  - 命令名 `freely-package` / `allowlist` / `missing file` → `bin/freely-package:200-246`
  - 机制名 `seed-parity` / `required=false` → `docs/system/workspace/scripts/quality/package-seed-parity.py`、`docs/system/workspace/scripts/tests/test-worktree-seed-package-parity`
- 怀疑多份文档：是。allowlist 声明该文件为打包输入；worktree-seed.toml 把它声明为 copy seed 且 `required=false`；runtime 的生成器在 set-tool/init 时写它。三者对「该文件何时存在」的假设不一致，是本次缺口的根源。
- 三类分层表:
  - 当前生效实现: `bin/freely-package:200-246`（allowlist 复制循环，缺文件即 abort）与 `docs/system/workspace/scripts/runtime/freely:6069`（生成器）
  - 历史局部文档: `docs/system/workspace/worktree-seed.toml:31` 注释「the package gate fails closed if the file is absent」（旧设计意图）
  - 当前权威恢复点: `docs/system/workspace/package-allowlist.txt:59`（owner: runtime-maintainer）+ 生成器真源
- 矛盾清单:
  - allowlist 要求文件必须存在，但该文件 gitignored 且只在 set-tool/init 时生成；`seed required=false` 又允许全新 clone 没有 `.freely/`。于是「从未 init 的开发机」上打包必然 abort。
  - `test-worktree-seed-package-parity` 的 behavior 用例靠人为在 SOURCE 放 fixture 才通过，掩盖了「SOURCE 本身可能没有该文件」的真实缺口。

### 外部锚点（引用原文，至少两类）

- 打包契约: `docs/system/workspace/package-allowlist.txt:58-59`「# Owner: runtime-maintainer — 工具边界引导 / .freely/tool-boundary-bootstrap.md」。
- 复制循环源码: `bin/freely-package:236`「echo "  [ERROR] missing file: $line"」；`:243`「[ERROR] $missing allowlist path(s) not found — packaging aborted」——只有症状，无修复命令。
- 生成器源码: `docs/system/workspace/scripts/runtime/freely:6069`「write_project_tool_boundary_bootstrap_file()」在 `materialize_project_tooling_for_loaded_config` 中被调用。
- seed 契约: `docs/system/workspace/worktree-seed.toml:33-35`「path = ".freely/tool-boundary-bootstrap.md" / mode = "copy" / required = false」。
- 既有反例证据: raw 平台 comment-1（2026-12-05）显示 `pr-merge-guarded` 的 install-state refresh 也因同一缺失失败。

### 判定（五选一，必须给证据）

**实现未完成**。打包/安装态刷新路径在「文件缺失」时只 fail-closed 报出无指引的错误，且没有让该文件可靠存在的手段；issue 期望的「明确修复指引 或 生成占位文件，不得静默跳过」尚未实现。

### 与既有断言的冲突

有。`worktree-seed.toml:31` 旧注释主张「package gate fails closed if absent」。本 issue 明确要求不要停在「模糊 abort」，而要「可靠存在或明确指引」。解法不是删掉 fail-closed，而是在缺该*已知生成物*时按 owner 规则补齐并给出显式告警；对其它未知缺失仍保持 fail-closed。

### 影响面

- `bin/freely-package`（allowlist 复制循环前增加「生成物补齐 + 告警」分支）
- 回归测试（新增 or 扩展 `test-worktree-seed-package-parity`）
- 不改 allowlist、不改 seed 契约、不改 runtime 生成器

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力 / 安装态引导（打包健壮性）。不是新生命周期。
- Q2 职责边界: runtime `write_project_tool_boundary_bootstrap_file` 拥有「真实内容」的生成权；freely-package 只负责「打包前确保该声明文件存在」并引导 operator 去物化，不复制生成逻辑。
- Q3 结构性冲突: 若在 freely-package 里内联重写完整的 bootstrap 内容生成器，就是第二套真源（反设计）。因此只用*占位 + 明确告警*，真实内容仍由 `freely set-tool`/`init` 生成。
- Q4 门禁失配: 现有 seed-parity 只比较「声明」，不验证「文件存在」。补的应是运行时存在性兜底，不改 parity 判据。

## Input

- raw: `docs/B1-docs/raw-20261130T150738Z/issue.md`（Gitee IKZ4S0，severity P2）
- 现象: 在未 set-tool/init 的机器上 `bin/freely-package` 于 allowlist 校验阶段 `[ERROR] missing file: .freely/tool-boundary-bootstrap.md` → `packaging aborted`，无修复命令。
- 影响: 首次打包被阻断；`pr-merge-guarded` 末尾 install-state refresh 也失败（合并 rc=0 但安装态未刷新）。

## Problem

1. allowlist 声明 `.freely/tool-boundary-bootstrap.md` 为打包输入，但该文件 gitignored、仅由 set-tool/init 生成。
2. seed `required=false`：全新 clone 无该文件也允许建工位，于是「未 init 的机器」打包必失败。
3. 失败信息只报错不指路，operator 不知道跑 `freely set-tool`/`freely init`。
4. install-state refresh 因此静默失败（只 warning），后续命令仍用旧包。

## Brainstorm

### Option A: 从 allowlist 删除该文件

- 优点：打包不再要求它。
- 缺点：改变打包产物契约；可能让需要该文件的安装态丢文件；且 seed-parity 测试与注释都围绕它。否决。

### Option B: 缺该*已知生成物*时按 owner 规则生成占位文件 + 显式告警，其它缺失仍 fail-closed（采用）

- 优点：打包可靠通过；不是静默（打印 WARNING 指路）；真实内容仍由 set-tool/init 生成，不引入第二套真源；顺带修好 worktree 种子里缺该文件的问题。
- 缺点：产物里是该文件的占位版而非真实工具边界——但打包机器多为 CI/开发机，真实边界在各自项目 init 时生成。

### Option C: 只在报错里加修复指引，仍 abort

- 优点：改动最小、零风险。
- 缺点：仍阻断打包与 install-state 刷新，issue comment-1 明确希望「可靠存在」，仅改文案不够。作为 B 的补充但不是主方案。否决为主方案。

## Decision: Option B

- 在 `bin/freely-package` allowlist 复制循环中，对「已知由 runtime 生成的 gitignored 引导文件」集合（当前 = `.freely/tool-boundary-bootstrap.md`，与 package-allowlist / worktree-seed 对齐）若缺失，则：
  1. 生成一个明确标注为 placeholder 的文件（含 project_root/worktrees_root/wrapper_bin_dir 占位与「运行 freely set-tool/init 物化真实内容」指引）；
  2. 打印 `[package] WARNING: ... generated placeholder ... run freely set-tool/init`；
  3. 继续复制，使打包成功、install-state 刷新不再被阻断。
- 对其它未知 allowlist 缺失仍保持 fail-closed abort。
- 新增回归测试证明：缺该文件时打包 rc=0 且输出含占位文件与 WARNING；缺一个*非*已知生成物时仍 abort。

## Candidate

- candidate_id: C-20261130T150738Z-A
- status: promoted
- milestone: M-20261130T150738Z-A
- promoted_issue_id: I-20261130T150738Z-A
