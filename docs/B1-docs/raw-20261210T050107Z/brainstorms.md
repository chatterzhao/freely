---
b1_id: B1-20261210T050107Z
phase_state: completed
source_raw: raw-20261210T050107Z
source_url: https://github.com/chatterzhao/freely/issues/5249
produced_candidate: C-20261210T050107Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261210T050107Z

> 结论：**继续**，单一 candidate `C-20261210T050107Z-A`。linked I-* 平台标题统一为 `[I-*]: <纯标题>`：scaffold 声明 `issue_title`，标题投影加冒号分隔，去掉内层 ID 重复。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 主要命中 |
|---|---|
| 标题投影函数 `platform_title` | `docs/system/workspace/scripts/sync/raw_title_contract.py:119-130`（`return f"[{lid}] {title}"`）、`bin/issue-sync.d/lib-content.sh:94-108`（`_platform_title()` 调用） |
| 标题提取 `_issue_title` | `bin/issue-sync.d/lib-content.sh:75-92`（先读 frontmatter `issue_title`，回退正文首个 H1） |
| linked scaffold | `docs/system/workspace/scripts/lifecycle/meta_scaffold.py:113-169`（`scaffold_linked()`，H1 `# {issue_id}: {title}`，frontmatter 无 `issue_title`） |
| 旧格式期望 `[I-*] 讨论入口` | `docs/system/workspace/scripts/tests/test-raw-title-normalize.py:153,155`、`docs/system/workspace/scripts/tests/unit/t-raw-title-normalize-01.sh:24` |
| 相关 raw key | `raw-20261210T134336Z`（linked 产出 CRLF）、`raw-20261210T135902Z`（banner 污染 stdout）、`raw-20261210T135832Z`（--json banner） |

怀疑多份文档：是。标题契约同时出现在「投影真源」（`raw_title_contract.py`）、「提取真源」（`lib-content.sh`）、「生成真源」（`meta_scaffold.py`）、「测试期望」（`test-raw-title-normalize.py`/`t-raw-title-normalize-01.sh`）与「历史 raw 文档」。只读一份必误判。

三类分层表：

- 当前生效实现：`raw_title_contract.py:119-130`、`lib-content.sh:75-108`、`meta_scaffold.py:113-169`。权重：现状（三段拼接产生双 ID）。
- 历史局部文档：`docs/B1-docs/raw-20261210T134336Z/`、`raw-20261210T135902Z/`（同为 meta_scaffold/输出层问题，根因不同）。权重：仅背景。
- 当前权威恢复点：`raw-20261210T050107Z/issue.md`「期望格式为 `[I-*]: <纯标题>`」（用户明确要求）；`test-raw-title-normalize.py:153` 旧期望 `[I-...] 讨论入口`。权重：判定依据。

矛盾清单：`issue.md` 明确要求 `[I-*]: <纯标题>`（带冒号、无内层 ID），而 `raw_title_contract.py:130` 产出 `[I-*] I-*: title`（无冒号、重复内层 ID）；`test-raw-title-normalize.py:153` 的 fixture 仍是旧格式。三处不一致：用户诉求是权威，测试与实现需对齐。

平台 open issue 广搜（`platform-adapter.py search-all "linked title" "I-* 标题"`）：

| platform | issue_id | 可证伪断言 | 验证结果 | 治理动作 |
|---|---|---|---|---|
| gitee | IL1TV0（本 raw） | linked 平台标题重复内层 ID 且分隔符不对 | 支持（`issue.md` 现场证据 + 三段代码逐行比对） | 本 raw 为唯一 owner，继续 |
| gitee | IL1ZAO（raw-20261210T134336Z） | linked scaffold 产出 CRLF 导致门禁失败 | 未决（换行维度，与标题文本正交） | 部分覆盖：各自独立，不动作 |
| gitee | IL1ZCR（raw-20261210T135902Z） | meta scaffold CLI banner 污染 stdout | 未决（banner 维度） | 不动作，属另一 owner |
| github | 5333（raw-20261210T124043Z） | scan flags in-progress I-issues ignoring parent RAW state | 未决（扫描维度，doing 已被他人认领） | 排除，doing 标签 |
| github | 5251（raw-20261210T050149Z） | issue 关闭后 doing 标签残留 | 未决（doing 生命周期维度，doing 已被他人认领） | 排除，doing 标签 |

二元决策：**继续**。证据：gitee IL1TV0 / github #5249；`raw-20261210T050107Z/issue.md` 的期望格式与 `raw_title_contract.py:119-130` + `meta_scaffold.py:113-169` 的逐行比对。

### 外部锚点（引用原文，至少两类）

- 用户诉求（权威）：`raw-20261210T050107Z/issue.md`「期望（用户明确要求）：`[I-20261209T080840Z-A]: freely init 发现 overlay 工具`，即 `[I-*]: <纯标题>`：方括号前缀后直接跟冒号，不再重复 `I-*:` 内层 ID」。
- 实现真源：`raw_title_contract.py:130`「`return f"[{lid}] {title}"`」；`:124`「`linked` and other kinds keep their historical `[<local_id>] <title>` projection unchanged.」
- 生成真源：`meta_scaffold.py:162`「`# {issue_id}: {title}`」；`:143-158` 的 `fm` 字典无 `issue_title` 键。
- 提取真源：`lib-content.sh:78`「`title=$(_fm_get "$file" "issue_title")`」、`:84` 回退到首个 `# ` 标题。
- 测试期望：`test-raw-title-normalize.py:153`「`"title": "[I-20260101T000000Z-C] 讨论入口"`」（旧格式，需改为带冒号）。

### 判定（五选一）

- **bug**：用户诉求（格式契约）明确，三段实现拼接产生双 ID + 缺冒号；测试 fixture 停留在旧格式。不是设计错误（格式规范本身清晰），不是能力缺失。属投影/生成层的实现偏差。

### 与既有断言的冲突

- 有。`test-raw-title-normalize.py:153` / `t-raw-title-normalize-01.sh:24` 断言旧格式。必须同步更新为新格式 `[I-*]: <纯标题>`；不削弱任何门禁（只改字符串格式）。

### 影响面

- `meta_scaffold.py:143-169`：linked scaffold 的 `fm` 增加 `issue_title: <纯标题>`；H1 保留 `# {issue_id}: {title}`（本地阅读需要 ID）。
- `raw_title_contract.py:119-130`：`platform_title()` 非 raw 分支改为 `f"[{lid}]: {title}"`，并对重复内层 ID 做剥离防御。
- 测试：`test-raw-title-normalize.py`、`t-raw-title-normalize-01.sh` 的 fixture 更新为新格式。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（平台标题投影格式）。
- Q2 职责边界：与 `platform-adapter.pull_raw_issue()` 共享「标题规范化」职责，但该函数只用 `canonical_raw_title`/`local_heading_title`（raw 分支），不碰 linked；`platform_title()` 仅被 `issue-sync` 使用。最终判定归用户诉求（issue.md）。
- Q3 结构性冲突：无反设计。不要求每个 I-* 新建工位；`issue_title` 是既有 frontmatter 字段（被广泛使用），不是第二套语义。
- Q4 门禁失配：现有 `pretests-gate` 测文档完备性，本轮新增「标题格式正确性」维度；两者互补，不绕过门禁。需要进程级测试断言真实投影输出。

## Input

- raw issue `raw-20261210T050107Z`，gitee IL1TV0 / github #5249，severity P2，created 2026-12-10T05:01:07Z。
- 现场证据：Gitee 最近 10 条 `kind/linked` 标题全部为 `[I-*] I-*: ...`（IL1QA9、IL1Q5H、IL1PW7、IL1PVZ、IL1PUP、IL1PQA、IL1PQ8、IL1PPR 等）。

## Problem

linked I-* 的平台标题由三段拼接产生：scaffold H1 写 `# {issue_id}: {title}` 且 frontmatter 无 `issue_title` → `_issue_title()` 回退 H1 得到带 ID 的整串 → `platform_title()` 返回 `[{lid}] {title}`。结果是 `[I-*] I-*: title`——双 ID + 分隔符是空格而非冒号。影响：平台标题冗长、检索变差、按标题解析身份可能重复匹配、测试期望与实际契约不一致。

## Brainstorm

### Option A（采用）：scaffold 声明纯标题 + 投影加冒号

- `scaffold_linked()` frontmatter 增加 `issue_title: <纯标题>`（从 title 参数原样写入，H1 保留 ID 供本地阅读）。
- `platform_title()` 非 raw 分支改为 `f"[{lid}]: {title}"`；并对 title 做 `{lid}: ` 前缀剥离（兼容历史 scaffold 未声明 issue_title 的情况）。
- 同步更新 `test-raw-title-normalize.py` 与 `t-raw-title-normalize-01.sh` 的 fixture。
- 优点：从源头声明纯标题，投影层只做格式；向后兼容历史文档（前缀剥离）；改动集中、可精确 RED/GREEN 验证。
- 缺点：需确认 `issue_title` 不触发任何 frontmatter 门禁（已查 `meta_scaffold.check_doc` 无字段白名单，且该字段被广泛使用）。

### Option B（否决）：仅投影层剥离内层 ID

- 优点：只改 `platform_title()` 一处。
- 缺点：依赖字符串猜测剥离，历史 H1 格式变化易失效；scaffold 仍不声明纯标题，问题根因未除。

### Option C（否决）：批量重投影所有历史 linked issue

- 缺点：平台写操作不可逆、受 rate limit 限制，且本 issue 验收只要求「新建 linked I-*」严格正确；历史重投影应独立立项。

## Decision: Option A

理由：用户诉求是权威格式契约；A 从生成源声明纯标题、投影层加冒号并兼容剥离，根因与表象同时修复；历史批量重投影（C）超出本 issue 范围，风险不可控。B 只治标。

## Candidate

- candidate_id: C-20261210T050107Z-A
- status: promoted
- milestone: M-20261210T050107Z-A
