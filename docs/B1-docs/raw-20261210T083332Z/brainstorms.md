---
b1_id: B1-20261210T083332Z
phase_state: completed
source_raw: raw-20261210T083332Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WNC
produced_candidate: C-20261210T083332Z-A
created_at: 2026-12-10
---

# Brainstorms — raw-20261210T083332Z

> 结论：**继续**，单一 candidate `C-20261210T083332Z-A`。修复 `freely init` 三处破坏性副作用：`.freely/ai-auth/` 每次重置、`core.hooksPath` 无条件覆盖且非 git 目录直接 exit、`.githooks/` 下非 hook 文件被 `chmod +x`；`.gitignore` 的 `--force` 全量覆盖改为保留原文件并备份。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：
- **命令/机制名** `init`、`--force` → `docs/system/workspace/scripts/runtime/freely:21600-21730`（`init_project` 主流程）、`docs/system/workspace/scripts/tests/test-selfhost-hook-sync.py`。
- **路径/字段名** `.gitignore`、`.freely/ai-auth` → `runtime/freely:21654-21712`、`docs/CONSTITUTION.md`、`docs/system/workspace/hooks/pre-commit.sh`。
- **配置/门禁名** `core.hooksPath`、`ensure_repo_hooks_enabled_or_fail`、`sync_repo_hook_assets_from_source` → `runtime/freely:1234`、`:6209`、`:21629-21630`、`docs/CONSTITUTION.md`。
- **相关 raw key** `raw-20261208T155032Z`、`raw-20261210T083332Z` → `docs/B1-docs/raw-20261208T155032Z/{issue,brainstorms,candidates}.md`、`docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/code-reviews/pr-review-raw-20261208T155032Z.md`、本 issue。

怀疑多份文档：是。init 的 hook 同步同时存在「当前实现」「历史修复 B1/B2」「本 issue 基于旧 HEAD 99444fe81 的描述」三份来源，只读本 issue 会把已修复部分重复计入 scope。

三类分层表：
- 当前生效实现：`runtime/freely:1234`（hooksPath 覆盖）、`:6209-6231`（hook 同步 + 全量 chmod）、`:21654-21712`（ai-auth / .gitignore 处理）——权重：现状，唯一判据来源。
- 历史局部文档：`docs/B1-docs/raw-20261208T155032Z/`（自举 init 的 source==target 短路 + 临时目录原子替换）——权重：背景，证明「非破坏性 init」已是既有设计意图，不能当现状。
- 当前权威恢复点：`docs/CONSTITUTION.md`（hooksPath 门禁要求）、本 issue 的「修复方向」——权重：目标态。

矛盾清单：本 issue 第 1 点称「.gitignore 缺失或传 --force 时整体重写」；当前 `runtime/freely:21709-21712` 已在无 `--force` 时对既有文件做 `.freely/` 追加。差异原因是本 issue 基于旧 HEAD，当前 develop 已部分修复。因此本轮 scope 收窄为「仅 `--force` 路径仍需保留原文件 + 备份」，不重复实现一个已有能力。

平台 open issue 广搜（`platform-adapter.py search-all init gitignore ai-auth hooksPath`）：

| platform | issue | state | 可证伪断言 | 验证结果 |
|---|---|---|---|---|
| github | 5290 / RAW-20261210T083332Z | OPEN | init 有四处破坏性副作用 | 部分支持：ai-auth / hooksPath / chmod 仍成立；.gitignore 仅 --force 路径成立 |
| gitee | IL1WKI / RAW-20261210T082916Z | OPEN | `upsert_config_toml` 全量重写 config.toml 抹掉注释 | 支持，但对象不同文件（config.toml），与本 issue 不重叠 |
| gitee | IL1WLM / RAW-20261210T083019Z | OPEN | ai-auth README 的 cp 指引产出无效 slot | 支持，但对象是模板内容，与本 issue 的「目录每次重置」不重叠 |
| gitee | IL1WN7 / RAW-20261210T083317Z | OPEN | init 不登记 projects.tsv | 支持，但对象不同机制 |
| gitee | IL1WKS / RAW-20261210T082932Z | OPEN | init 把 agent-table 占位符当生效配置 | 支持，但对象不同文件 |

两平台读取均为 ok（无 unknown）。多 issue 治理：全部为**部分覆盖**——保留各自 issue，本 issue 只处理「init 对宿主项目已有文件/配置的破坏性写入」，不吞并 config.toml 重写、模板内容、projects.tsv 登记等独立诉求。

二元决策：**继续**。证据：本 issue 原文「`.freely/ai-auth/` 每次 `rm -rf`」「`ensure_repo_hooks_enabled_or_fail` 无条件 `git config core.hooksPath .githooks`」「对 `.githooks/` 下每个文件执行 `chmod +x`，包括 `.gitignore` 等非 hook 文件」；当前源码逐字命中，无其他 issue 覆盖。

### 外部锚点（引用原文，至少两类）

- 当前实现：`runtime/freely:21658-21661`「`rm -rf "$_ai_auth_dst"; cp -r "$_ai_auth_src" "$_ai_auth_dst"`」——每次 init 重置用户目录。
- 门禁源码：`runtime/freely:1234-1244`「`git -C "$repo_root" config core.hooksPath .githooks`」且非 git 时「`exit 1`」——无检查、无备份、无指引。
- 既有同类实现（同文件 `:6228-6231`）「`while IFS= read -r hook_file; do chmod +x "$hook_file"; done < <(find "$target_hooks" -type f | sort)`」——按文件而非按 hook 语义授权。
- 设计意图锚点：`docs/B1-docs/raw-20261208T155032Z/brainstorms.md` 的「临时目录 `cp` + `mv` 原子替换、失败不破坏现状」——init 已被要求对宿主文件非破坏性，本轮是同一约束的遗漏面。

### 判定（五选一）

- **实现偏差**：项目的非破坏性 init 设计已由 raw-20261208T155032Z 确立，但 ai-auth / hooksPath / chmod 三条路径未遵守；`.gitignore --force` 是同一偏差的残留面。

### 与既有断言的冲突

- 有：本 issue 原文把 `.gitignore` 全量重写列为现状，与当前源码 `:21709-21712` 的追加逻辑冲突。处理：由本 B1 收窄 scope 并在 B2 pre-tests 中只覆盖 `--force` 路径，不改已正确的追加路径。

### 影响面

- `docs/system/workspace/scripts/runtime/freely`：`ensure_repo_hooks_enabled_or_fail`、`sync_repo_hook_assets_from_source`、`init_project` 的 ai-auth / `.gitignore` 段。
- 新增单测：hook 同步只 chmod 可执行文件、ai-auth 已存在时不重置、hooksPath 已有自定义值不静默覆盖、非 git 目录给出指引。
- dogfood 验证：在 `dogfood-freely`（活动扫码签到示例项目，含自定义 `.gitignore` / `.freely/ai-auth` / hooksPath）上实跑 `freely init`，确认宿主资产保留。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（init 对宿主项目的写入边界）。
- Q2 职责边界：与 `sync_repo_hook_assets_from_source` 的原子复制机制共享职责；最终判定归 init 主流程，本变更只补齐「已有资产不可被破坏」的约束，不改 hook 门禁语义。
- Q3 结构性冲突：无反设计；不要求每个宿主项目单独工位或额外 IBM 流程，仍走同一 init 入口。
- Q4 门禁失配：现有 selfhost-hook-sync 测试只覆盖 source==target 短路，维度是「复制不丢源」；本轮维度是「宿主已有文件不被覆盖」，需补测试判据，不绕过任何门禁。

## Input

- raw issue `raw-20261210T083332Z`（github #5290 / gitee IL1WNC，P2），从平台物化到本工位。
- 当前 develop HEAD `6d3b8414d`；raw issue 写作时 HEAD `99444fe81`，差异已在上文矛盾清单中处理。

## Problem

`freely init` 在宿主项目上执行时，对四类已有资产做无告警破坏性写入：`.freely/ai-auth/` 每次 rm -rf 后重拷；`core.hooksPath` 无条件覆盖，非 git 目录直接 exit 1；`.githooks/` 下所有文件（含 `.gitignore` 等）被 `chmod +x`；传 `--force` 时 `.gitignore` 被整体重写且无备份。结果是宿主项目本地鉴权配置、hook 配置、忽略规则可能被静默清除，违反项目已确立的非破坏性 init 设计。

## Brainstorm

### Option A（采用）：按资产类型做最小侵入的保留式写入

- ai-auth：目录已存在则跳过复制并 `log_info`，仅缺失时初始化。
- hooksPath：先读取现有值；若已是 `.githooks` 则 no-op；若有其他值则 `log_warn` 保留现状并提示手动迁移；非 git 目录输出可执行指引后返回明确错误，不再裸 `exit 1` 打断 init。
- hook 资产：只对实际 hook 文件（无扩展名的可执行脚本，或 manifest 列举项）赋可执行位；非 hook 文件保留原权限。
- `.gitignore --force`：已有文件时先备份为 `.gitignore.freely.bak.<timestamp>`，然后只追加缺失的 freely 规则，不整体重写。

优点：四类资产各自最小改动，不引入通用 framework；与既有原子复制设计一致；可在 dogfood-freely 上逐条验证。缺点：分支略多，需用单测钉住每种分支。

### Option B（否决）：init 全局禁止写宿主已有文件

- 缺点：会让首次 init 无法落地必需配置（如缺失的 `.gitignore` 规则），与「init 必须可用」冲突。

### Option C（否决）：引入统一的备份/回滚框架

- 缺点：为四处写入引入新抽象，超出该 P2 issue 的 scope，违反最小改动原则。

## Decision: Option A

理由：按资产类型分别保留宿主状态，既能消除破坏性写入，又不削弱 init 的必备能力；与 raw-20261208T155032Z 的非破坏性设计同源，可用 dogfood-freely 做真实项目验收。

## Candidate

- candidate_id: C-20261210T083332Z-A
- status: promoted
- milestone: M-20261210T083332Z-A
