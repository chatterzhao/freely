---
b1_id: B1-20261206T081327Z
phase_state: completed
source_raw: raw-20261206T081327Z
source_url: https://github.com/chatterzhao/freely/issues/4864
produced_candidate: C-20261206T081327Z-A
created_at: 2026-12-06
---

# B1_IBM: feedback edit 无本地文档时的平台发现回归

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表:
  - 命令名：`cmd_feedback` / `feedback edit` → `docs/system/workspace/scripts/runtime/freely:25120-25294`
  - 机制名：`platform discovery` / `platform_ids` / `search` → `docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py`
  - 错误签名：`no issue_id for` / `SyntaxError` → `platform-adapter.py:1158/1318/1340/1799`、raw issue 现象段
  - raw key：`raw-20261125T100958Z`（原实现）/ `raw-20261206T081327Z`（本轮） → `git log -S "platform discovery failed for raw-"` 命中 `35c60d706`
- 怀疑多份文档: 是——raw 报告的错误片段与当前源码文本不完全一致；必须区分「源码文本」与「bash 实际传给 python 的字符串」。
- 三类分层表:
  - 当前生效实现: `freely:25178-25183` 的内联 `python3 -c "...{p:{'issue_id':...} for p,i in d.items()}..."`
  - 历史局部文档: `35c60d706` 的同款内联实现，当时未覆盖 bash/zsh 解析差异
  - 当前权威恢复点: raw 验收 1-4（无本地文档可 edit、部分失败非零、回归测试、不要求 wt-create）
- 矛盾清单:
  - 源码字面量在 zsh 中手工执行正常，在 `bash runtime/freely` 中被花括号展开并按逗号拆成 3 个 python 片段；源码文本不能代表运行时实际字符串。
  - 同一会话 `feedback create` / `comment` 成功，说明不是凭证或网络问题；`no issue_id for github/gitee` 是下游症状。
  - `wt-create` 不是 edit 的前置条件（raw 明确禁止要求先认领）。
- 二元决策: 继续（方案：把平台发现/ID 提取移到独立 Python 模块，bash 只传 JSON，不再内联含 `{}` 的 python 代码）。

### 外部锚点（引用原文，至少两类）

- 设计文档: `docs/LAWS.md` §2C「所有其他项目上下文必须由 AI 从项目文件中发现」；raw 验收 4「不要求 wt-create，不写本地 issue.md，不改变 comment 语义」。
- 既有实现: `35c60d706 fix: feedback edit 缺本地文档时按 raw key 平台发现（#4704）` 引入的契约「无本地 issue.md → platform-adapter search → 提取 issue_id → update_issue」。
- 运行时源码: `freely:25181` 含 `json.dumps({p:{'issue_id':str(i.get('issue_number',''))} for p,i in d.items() ...})`。
- 实测证据: `bash -x docs/system/workspace/scripts/runtime/freely feedback edit --raw-key 20261206T101448Z --title ...` 输出三份 SyntaxError，`printf` 收到 3 个空参数而非 1 个 JSON；`platform-adapter.py search 20261206T101448Z` 独立返回结构正确的双平台 issue_number。
- 既有测试空白: `docs/system/workspace/scripts/tests/` 无覆盖 `feedback edit` 无本地文档链路的用例。

- 判定（五选一，附证据）: 实现偏差（bash/zsh 引号解析差异导致内联 python 在运行时变形；设计契约本身正确）。
- 与既有断言的冲突: 无。raw 验收与 `35c60d706` 契约一致，冲突只在实现层。
- 影响面: `cmd_feedback` 的 edit 分支；新增可测 Python 模块；回归测试；不改 comment/create 语义、不改平台适配器。

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力（feedback create → edit 命令链完整性）。
- Q2 职责边界: bash 负责命令解析与调用封装；Python 模块负责 JSON 解析与 ID 提取；platform-adapter 负责平台读。最终判定归模块输出，bash 只汇总 rc。
- Q3 结构性冲突: 不要求 wt-create；不为测试引入第二个平台写通道。
- Q4 门禁失配: 无门禁放宽；本轮修实现，不动任何 gate 判据。

## Input

- raw-20261206T081327Z（GitHub #4864 / Gitee IL0S92，P1）；覆盖域：cmd_feedback edit 平台发现、独立可测模块、回归测试、逐平台 rc 汇总。

## Problem

- 无本地 raw 文档时，`feedback edit` 的内联 Python 在 bash 下被花括号展开/分词破坏，双平台均拿不到 issue_id，命令链断裂。

## Brainstorm

### Option A: 转义内联 Python

- 优点：单行改动。缺点：依赖脆弱的引号组合，bash/zsh 差异仍可能复现；不可单测。否决。

### Option B: 要求先 wt-create

- 优点：本地文档存在即绕过该路径。缺点：违反 raw 验收 4，且 edit 不应要求认领。否决。

### Option C: 独立 Python 模块 + bash 只传 JSON（选中）

- 模块从 stdin 读 `platform-adapter search` JSON，输出最小 local issue frontmatter；bash 用 `printf '%s' | python3 module >tmp` 调用，无嵌套引号。
- 模块提供可单测函数，覆盖合法/部分失败/畸形输入；逐平台错误可操作。
- 保留 create/comment 语义，不写本地 issue.md。

## Decision: Option C

- 理由：唯一同时满足「修根因、可单测、不要求 wt-create、不引入第二写通道」的方案。
- 验收映射：raw 验收 1→E2E dogfood；验收 2→模块部分失败用例；验收 3→模块单测 + 静态断言；验收 4→diff 范围检查。

## Candidate

- candidate_id: C-20261206T081327Z-A
- status: promoted
- milestone: M-20261206T081327Z-A
- design_verdict: 实现偏差
- next_recommended_route: freely-doc-B2_IBM-execution
