---
b1_id: B1-20261204T124211Z
phase_state: completed
source_raw: raw-20261204T124211Z
source_url: https://github.com/chatterzhao/freely/issues/4834
produced_candidate: C-20261204T124211Z-A
created_at: 2026-12-04
---

# B1_IBM: raw 副本对账的比较基准与换行保真

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

**关键词族表（≥3 组）**

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 投影契约 | `platform_body`, `BODY_MAX_LINES`, `max_lines`, `drop_comment_channel`, `strip_repeated_header` | `scripts/sync/issue_create_contract.py`、`scripts/lifecycle/raw-reconciliation-gate.py`、`bin/issue-sync.d/lib-content.sh` |
| 对账判据 | `canonical_projection`, `content_diverged`, `_local_record`, `fingerprint_no_labels`, `_comments` | `scripts/lifecycle/raw_reconciliation.py`、`scripts/lifecycle/raw-reconciliation-gate.py`、`scripts/worktree/worktree-common.sh` |
| 物化写路径 | `pull_raw_issue`, `write_text`, `find_local_heading`, `rendered_body`, `comment-platform-` | `scripts/sync/platform-adapter.py`、`scripts/lifecycle/raw_metadata_contract.py`（`write_issue`）、`scripts/sync/merge_issue_sync.py` |

**怀疑多份文档**：是。「平台正文长什么样」至少有三份表述：`issue_create_contract.platform_body()`（写入真源）、`raw-reconciliation-gate._local_record()`（对账观测）、`platform-adapter.pull_raw_issue()`（物化写回）。三者对同一份 raw 的正文行数与换行没有共同约束。

**三类分层表**

| 层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `scripts/sync/issue_create_contract.py`、`scripts/lifecycle/raw-reconciliation-gate.py`、`scripts/lifecycle/raw_reconciliation.py`、`scripts/sync/platform-adapter.py` | 现状真源 |
| 调用方 | `bin/issue-sync.d/lib-content.sh`（`_issue_body`）、`scripts/runtime/freely`（`cmd_feedback` 的 `_contract body`）、`scripts/worktree/worktree-common.sh`（`freely_wt_assert_raw_reconciled_readonly`） | 只消费投影，不重新定义 |
| 现场实物 | `docs/B1-docs/raw-20261204T124211Z/issue.md`、GitHub #4834 / Gitee IL0H0C 正文、`docs/B1-docs/raw-20261204T105048Z`（上一工位） | 证据，不是判据 |

**矛盾清单**

1. `issue_create_contract.py:44` 定义 `BODY_MAX_LINES = 80`，`platform_body()` 第 226 行 `lines += body_lines[:max_lines]` 截断人类正文；但 `raw-reconciliation-gate.py:31` 的 `_local_record()` 把 `read_issue()` 的**完整 markdown** 直接作为 local 观测，从不经过 `platform_body()`。写入用投影、对账用原文，基准不同源。
2. 平台 API 返回的正文是**纯 CRLF**（#4834：96 个 `\r\n`、0 个孤立 `\n`）；`platform-adapter.py:1946` 用 `Path.write_text(..., encoding="utf-8")` 写回，Windows 下 `\n` 被翻译成 `\r\n`，于是 `\r\n` 变成 `\r\r\n`。任何后续 `read_text`/`write_text` 往返（`write_issue`、`meta sync`）都会把 `\r\r\n` 落成**真实的多余空行**。
3. 两者叠加：本地人类正文行数被翻倍，`body_lines[:80]` 因此砍掉的是**真实内容**而不是空白。`raw-20261204T124211Z` 平台正文真实 55 行（41 非空），本地 109 行（41 非空），上限 80 只保留 30 条非空内容。
4. `raw_reconciliation._comments(body, values)` 同时从 body 内联块与 `comments` 字段取注释。若把 local 观测改成投影正文，`drop_comment_channel()` 会先删掉内联注释块，注释维度会从「非空」变成「空」，必须显式补齐，否则修好正文又弄坏注释。

**二元决策**：继续。两个缺口都能在现有架构内修正，不需要新的状态机或新命令；但必须分别验收，因为它们可以独立复现。

### 外部锚点（引用原文，至少两类）

- 契约原文：`issue_create_contract.py`「A platform issue should stay readable; the local document keeps the full text.」（`BODY_MAX_LINES` 的产品意图）
- 契约原文：`issue_create_contract.py`「Projection has to be idempotent: same input meaning -> same body.」（`strip_repeated_header` 的存在理由）
- 门禁原文：`raw_reconciliation.py`「Facts block: a readable platform that has no replica (`missing`), an ambiguous match, or two readable replicas that disagree.」
- 门禁原文：`raw-reconciliation-gate.py`「Labels are platform-side presentation state. A raw document only asserts them when it explicitly declares a `labels` frontmatter field.」（local 观测必须只断言文档真正声明的事实）
- 现场证据：`git config core.autocrlf = true` 且仓库无 `.gitattributes`，说明多余空行是**已提交内容**，不是 checkout 假象。

### 判定（五选一，附证据）

- 比较基准：**实现未完成**。`_local_record()` 绕过了写入真源，属于判据模型漂移；不是 gate 误判，不能靠放宽判定解决。
- 换行保真：**bug**。物化写路径把平台换行二次翻译，Windows 下必然污染本地文档；`core.autocrlf=true` 使污染进入提交内容。
- `BODY_MAX_LINES` 语义：**设计正确但不可审计**。它是有意的平台可读性上限，因此不能被当作副本漂移证据；但收据里没有任何字段记录「平台副本是节选」这一事实。

### 与既有断言的冲突

有。`_local_record()` 的「local 观测 = 本地 markdown 原文」与 `platform_body()` 的「平台正文 = 投影」冲突；同时 `raw_reconciliation` 的 fail-closed 判据要求真实漂移必须 block。修法必须让两侧同源，而**不是**降低 `content_diverged` 的判定强度（raw 的非目标已明确禁止）。

### 影响面

`raw-reconciliation-gate.py`、`raw_reconciliation.py`（注释维度需可复用）、`platform-adapter.pull_raw_issue()`、对应回归测试。历史文档不批量重写；已污染文档通过重新物化或 `issue-sync update` 收敛。

## 0.1 全局适配反思（四问）

- **Q1 类别**：对账判据修复 + 物化写路径 bug。
- **Q2 职责边界**：`issue_create_contract` 拥有投影真源；`raw-reconciliation-gate` 拥有 local 观测构造；`raw_reconciliation` 拥有纯比较；`platform-adapter` 拥有物化写回。本轮只补齐各自缺口，不另造第二套投影。
- **Q3 结构性冲突**：把 local 观测改成投影后，注释维度会失效。解法是把内联注释提取做成 `raw_reconciliation` 的可复用函数，让 gate 显式传 `comments`，而不是在 gate 里复制一份正则。
- **Q4 门禁失配**：现有 gate 能测正文漂移，但测不到「基准不同源」。先让 local 观测走同一投影，再补「截断一致 / 真实漂移」双回归；不绕过 gate，不放宽判定。

## Input

- raw：`raw-20261204T124211Z`（GitHub #4834 / Gitee IL0H0C）
- 来源：上一工位 `raw-20261204T105048Z` 的 `pr-create-guarded` 被 `[raw-reconciliation] local: content_diverged` 拦死；本轮复现并定位到两个独立根因。
- 相关实物：`docs/B1-docs/raw-20261204T124211Z/issue.md`、GitHub #4834 正文。

## Problem

1. local 维度用未投影的 markdown，平台维度用 `platform_body()` 投影；人类正文超过 `BODY_MAX_LINES` 的 raw 永远 `content_diverged`，`pr-create-guarded` 永远无法通过。
2. 平台正文是 CRLF，物化写回时换行被二次翻译，本地文档出现真实多余空行；行数翻倍使 80 行上限砍掉真实内容，即使正文本身很短也会被判漂移。

## Brainstorm

### 选项 A（比较基准）：`_local_record()` 走 `platform_body()` 投影

- 用与 `issue-sync`/`feedback` 完全相同的 `platform_body(local_id, title, metadata, body)` 生成 local 正文观测，注释维度改为从原始 markdown 显式提取后传入 `comments`。
- 判据从「本地原文 == 平台正文」变成「现在推送会写出的正文 == 平台正文」，这正是副本门禁真正要问的问题；真实漂移（平台被手改、推送后未同步）仍然 block。
- `raw_reconciliation` 暴露一个内联注释提取函数，`_comments()` 复用它，避免 gate 复制正则。

### 选项 B（比较基准）：把 `BODY_MAX_LINES` 截断同时施加到两侧

在 `_local_record()` 里手工 `body_lines[:80]`。与 `platform_body()` 的 header 行数、`strip_repeated_header`、`drop_comment_channel` 全部耦合，任何投影改动都会再次失配。否决。

### 选项 C（比较基准）：删除上限，改为无损投影

`BODY_MAX_LINES` 是明确的产品决定（平台保持可读，全文留在本地），删除会改变 27 份 raw 的平台正文并要求重新推送。与 raw 的非目标冲突。否决。

### 选项 A（换行）：物化写回前把平台派生文本归一为 `\n`

- 在 `pull_raw_issue()` 组装 `rendered_body` 之后、写入之前，把 `\r\n`/`\r` 归一为 `\n`；随后 `write_text` 的系统翻译保持仓库既有 CRLF 约定，行数不再失真。
- 只改「把平台派生文本写进本地文档」这一处；`write_issue()` 的输入来自 `read_issue()`（已是 `\n`），往返稳定，不需要改。

### 选项 B（换行）：在 `discover_raw_replicas()` 边界统一归一

更彻底，但会改变所有消费者的输入（含对账比较），而对账侧 `_body()` 已经自行归一，收益重复、影响面更大。否决。

### 选项 C（换行）：给 `write_text` 传 `newline="\n"`

能阻止翻译，但会把仓库工作树从 CRLF 改成 LF，与 `core.autocrlf=true` 的既有约定冲突，产生全仓换行噪声。否决。

## Decision: 比较基准 A / 换行 A

两个候选都取最小可验证方案：不新建投影、不放宽判定、不批量重写历史文档。共同底线是「同源 + 可回归 + 有证据」。

## Candidate

- C-20261204T124211Z-A：raw 副本对账的 local 观测与平台投影同源
- C-20261204T124211Z-B：平台派生正文的换行保真物化
