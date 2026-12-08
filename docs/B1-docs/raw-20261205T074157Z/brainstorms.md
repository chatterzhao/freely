---
b1_id: B1-20261205T074157Z
phase_state: completed
source_raw: raw-20261205T074157Z
source_url: https://github.com/chatterzhao/freely/issues/4842
produced_candidate: C-20261205T074157Z-A
created_at: 2026-12-05
---

# B1_IBM: raw issue 平台正文 Markdown 可读性（去机读元数据裸 dump）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/、bin/、docs/system/）:
  - 函数/机制名：`platform_body` / `strip_frontmatter` / `strip_repeated_header` / `drop_comment_channel` / `split_workflow_kind` → `docs/system/workspace/scripts/sync/issue_create_contract.py`
  - 字段/标记名：`schema_version` / `workflow_kind` / `BODY_MAX_LINES` / `platform_ids` → `issue_create_contract.py`；`platform-adapter.py:2016-2046`
  - 反序列化/对账：`pull_raw_issue` / `_local_record` / `reconcile` / `inline_comment_texts` → `docs/system/workspace/scripts/sync/platform-adapter.py`；`docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py`；`docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`
  - 历史同类 raw：`raw-20261204T124211Z`（raw-replica-body-cap：截断一致 + CRLF 保真）→ `docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/`
  - 回归测试：`test-raw-replica-body-cap.py` / `test-raw-issue-pull-parity.py` / `test-issue-sync-modules.py` → `docs/system/workspace/scripts/tests/`
- 怀疑多份文档: 是——平台正文的“写入投影”与“反向物化”是两份独立代码（`platform_body` 写、`pull_raw_issue` 读），历史上另有一份对账投影（gate 复用 `platform_body`）。只读其中一份会误判“删掉 frontmatter 即可”。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/sync/issue_create_contract.py:177-227`（`platform_body` 现把完整 metadata 以 `---` YAML fence 裸 dump，并输出 `## {title}` + `| Field | Value |` 表 + `workflow_kind:` 裸行）（权重：门禁/写入现状）
  - 历史局部文档: `docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/issues/I-20261204T124211Z-A/B.md`（权重：仅说明上一轮只修“对账同源 + CRLF”，未改投影可读性，不能当成本次现状）
  - 当前权威恢复点: `docs/system/workspace/scripts/sync/platform-adapter.py:2016-2046`（`pull_raw_issue` 依赖正文顶部 `---` frontmatter + `schema_version == "1"` 走 strict 分支）（权重：删除 frontmatter 会降级为 legacy metadata 分支——这是必须同时照顾的硬约束）+ raw `raw-20261205T074157Z` 原文的“期望（好阅读的格式）”。
- 矛盾清单:
  - `issue_create_contract.py:16-20` docstring 明确“正文保留 frontmatter fence 是为了 `pull_raw_issue` 能重新物化并读 `schema_version`”，与 raw 期望“正文顶部不再 dump 完整 frontmatter”直接冲突。冲突必须靠“机读标记改为不可见的 HTML 注释”化解，而不是删掉可机读性。
  - `strip_repeated_header()`（`:146-174`）按“`## {title}` + `| Field | Value |` + `---`”识别历史 header；一旦去掉可见 header，该函数需同步收敛，否则下一版又会把新正文误判为旧 header。
  - 历史修复 `raw-20261204T124211Z` 只保证“推送投影 == 对账投影”与 CRLF 保真，从未要求投影本身“面向人可读”；本 raw 是新缺口，不是重复。
- 二元决策: 继续（附方向）——把“机读元数据”从可见正文迁移到不可见 HTML 注释，保留 `pull_raw_issue` 的 strict 可物化能力；可见正文只留人类内容 + 一行治理提示；同时让反向物化与对账兼容新旧两种格式。

### 外部锚点（引用原文，至少两类）

- 设计文档/源码注释: `docs/system/workspace/scripts/sync/issue_create_contract.py:16-20`「Why the body keeps a frontmatter fence: the platform issue is the durable copy of a raw issue. `platform-adapter.pull_raw_issue()` re-materializes the local `issue.md` from it and reads `schema_version` to pick the strict branch, so dropping the block would silently downgrade every materialized raw to the legacy metadata branch.」
- 现状实现: `docs/system/workspace/scripts/sync/issue_create_contract.py:195-217`（`lines += ["---", dumped, "---", ""]` 后紧跟 `f"## {title}"` 与 `| Field | Value |` 表）
- 反向物化硬约束: `docs/system/workspace/scripts/sync/platform-adapter.py:2017-2024`「`if body.startswith("---"): ... payload = yaml.safe_load(...)`；`if str(payload.get("schema_version", "")) == "1":` 走 `RAW_METADATA_FIELDS` strict 分支」
- 对账同源: `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:53-59`「`"body": platform_body(local_id, title, metadata, body)`」——本地观测与推送投影同函数，改投影格式必须保证两侧一致。
- 既有回归测试: `docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py:1-13`「the replica gate must compare like for like」并加载真实 `issue_create_contract.platform_body` 做 reconcile。
- raw 原文期望: `docs/B1-docs/raw-20261205T074157Z/issue.md`「正文顶部不再 dump 完整 frontmatter… 内部字段…绝不进平台正文… `workflow_kind` 若仍被工具依赖 → 用 HTML 注释… 治理提示压缩成一行，放末尾」。

- 判定（五选一，附证据）: 设计不完整——投影契约只定义了“可机读往返”（durability），从未定义“面向人的正文形态”；实现忠实执行了耐久性，却把机读字段裸投到可见正文，造成首屏不可读。不是纯 bug（不是某条断言写错），也不是实现偏差（实现符合既有 docstring 意图）。
- 与既有断言的冲突: 有。`pull_raw_issue` 对 `body.startswith("---")` 的 strict 分支断言，与“正文不再有可见 YAML”冲突；必须让反向物化识别新的不可见机读标记（并保留旧 `---` 兼容），不是降低 strict 分支。
- 影响面: `issue_create_contract.platform_body` / `strip_repeated_header` 的可见形态；`platform-adapter.pull_raw_issue` 的正文解析；`raw-reconciliation-gate._local_record` 的比较基准（两侧必须同为“当前推送会写出的正文”，历史平台副本需兼容归一）；相关回归测试。

## 0.1 全局适配反思（四问）

- Q1 类别: 副本传播（平台 issue 正文投影的形态契约）。
- Q2 职责边界: `issue_create_contract.platform_body` 拥有“平台正文长什么样”的唯一投影权；`platform-adapter.pull_raw_issue` 拥有“从平台副本反向物化本地文档”的解析权；`raw-reconciliation-gate` 拥有“本地观测 == 推送投影”的对账判定权。最终正文形态判定归 `platform_body`，但必须与反向解析器共享同一机读标记定义。
- Q3 结构性冲突: 按字面“删除 frontmatter”会要求反向物化放弃 strict 元数据，产生“每次 pull 都降级”的反设计。正确做法是保留机读通道（HTML 注释）而非删除它，问题定义落在“可见性/形态”，不是“是否存在机读数据”。
- Q4 门禁失配: 现对账门禁测的是“两侧 body 字面相等”；本轮变更维度是“可见正文去元数据 + 机读标记改形态”。维度不一致 → 必须让对账以“当前投影函数”为唯一基准（两侧同源），并为历史平台副本提供归一化兼容，而不是放宽相等断言。

## Input

- raw issue `raw-20261205T074157Z`（GitHub #4842 / Gitee IL0MVT，P2，primary=gitee）。覆盖域：`issue_create_contract.platform_body` 的正文渲染、`platform-adapter.pull_raw_issue` 的反向物化解析、`raw-reconciliation-gate` 的对账基准、以及相关回归测试。原文样例（ACP 配置 `raw-20261205T071215Z` / Gitee `IL0MPD`）已验证：平台 issue 正文顶部就是整段 YAML frontmatter。

## Problem

- `feedback` / `issue-sync` 生成平台 issue 正文时，把整段机读 frontmatter（含 `platform_ids` / `synced_at` / `hash` / `session_refs` 等内部字段）当人读正文发布；`---` 在 Markdown 里把相邻行渲染成标题/分隔线，`## title` 与 `| Field | Value |` 表又重复一遍，真实内容被压到首屏之外。可读性差且泄露内部字段。

## Brainstorm

### Option A: 直接删除平台正文里的 frontmatter 与 header
- 做法：`platform_body` 只输出人类正文 + 一行治理提示。
- 代价：`pull_raw_issue` 失去 `schema_version`，strict 分支降级为 legacy metadata——违反“平台副本是 raw 的耐久副本”这一硬约束，re-materialize 会丢字段。→ 否决。

### Option B: 机读元数据改放不可见 HTML 注释 + 可见正文精简
- 做法：`platform_body` 输出形如：
  ```
  <!-- freely-raw-meta: {<完整 metadata 的 JSON>} -->
  <!-- workflow_kind: fix -->

  <人类正文，保持 ## 背景/期望/验收 结构>

  > **Freely 治理**：这是 raw issue `raw-xxx`，实现前请用 `wt-create --raw-key xxx` 创建专属工位。
  ```
  去除可见 `---` fence、`## {title}` 重复标题、`| Field | Value |` 表。
- 反向物化：`pull_raw_issue` 优先解析顶部 `<!-- freely-raw-meta: ... -->` 的 JSON 取 `schema_version` 等字段；解析不到时回退旧 `---` YAML（兼容历史平台副本）。
- 对账：`raw-reconciliation-gate` 继续用 `platform_body` 作为本地观测；对历史平台副本提供“旧格式 → 新格式归一”再比较（或仅比较可见正文 + 机读字段集合）。
- 优点：同时满足可读性与耐久性；HTML 注释在 GitHub/Gitee 渲染中不可见；机读字段不进入渲染正文。
- 代价：需同步改 `platform_body`、`pull_raw_issue`、`strip_repeated_header` 与对账兼容层，测试面较大。

### Option C: 机读元数据只保留 `schema_version` + `local_id`
- 做法：可见正文只保留一个极简标记。
- 代价：`pull_raw_issue` strict 分支需要 `RAW_METADATA_FIELDS` 全量，缺字段会 `validate()` 失败；要么放弃 strict，要么把其余字段别处存（label/附件）→ 复杂且脆弱。→ 否决。

## Decision: Option B

- 理由：唯一同时满足 raw 期望（可见正文无元数据、无重复标题/表、内部字段不渲染）与 `pull_raw_issue` strict 耐久性、对账同源三项硬约束的方案；HTML 注释是 Markdown 标准中“对读者不可见但可机读”的天然通道，raw 原文亦明确接受“用 HTML 注释承载 `workflow_kind`”。
- 迁移风险：历史平台副本仍是旧 `---` 格式，对账比较必须兼容“旧格式归一”，否则会误报 `content_diverged`。B2 必须显式给出兼容策略与回归测试。
- 下一跳：进入 B2，物化 `I-20261205T074157Z-A`，实现投影与反向解析，并覆盖可见性/往返/对账三类测试。

## Candidate

- candidate_id: C-20261205T074157Z-A
- status: promoted
- milestone: M-20261205T074157Z-A
