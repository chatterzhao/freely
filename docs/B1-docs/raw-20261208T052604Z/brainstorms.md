---
b1_id: B1-20261208T052604Z
phase_state: completed
source_raw: raw-20261208T052604Z
source_url: https://github.com/chatterzhao/freely/issues/4999
produced_candidate: C-20261208T052604Z-A
created_at: 2026-12-08
---

# B1_IBM: wt-claim-decision 缺退出码致 ValueError

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）：
  - 函数/机制名 `wt_claim_decision` / `doing_status` / `claim_doing` → 命中 `docs/system/workspace/scripts/sync/platform-adapter.py:1310/2594`（唯一真源）、`docs/system/workspace/scripts/worktree/wt-create`（调用方）。
  - 回归来源 raw key `raw-20261207T103836Z`（doing-status 只读解耦）/ `raw-20261206T003924Z`（claim exit code）→ `git log -S wt_claim_decision` 命中 `5dc1f8f05 feat(claim): decouple doing status query from claim writes`。
  - 测试名 `test-wt-create-claim-exit` / `test-doing-status-readonly` → 命中 `docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`、`test-doing-status-readonly.py`。
- 怀疑多份文档：是——「wt_claim_decision 声明与 docstring（tuple[dict,int]）」「函数体三处单 dict return（现状缺陷）」「历史 claim-doing 契约」三份需交叉核对。
- 三类分层表：
  - 当前生效实现：`platform-adapter.py:1310-1342`（wt_claim_decision）与 `:2594`（`result, code = wt_claim_decision(...)` 强制 unpack 2）——现状。
  - 历史局部文档：`raw-20261206T003924Z`（claim-doing exit code 0/1/3 的三态契约）——背景，已演进。
  - 当前权威恢复点：`wt_claim_decision` 的 `-> tuple[dict, int]` 声明 + docstring「Returns (result, exit_code): 0 acquired/resumed, 3 blocked, 1 read degraded」——当前真相。
- 矛盾清单：声明/docstring 要求二元组 `(result, code)` 且 0 表示 acquired/resumed、1 表示 degraded；但函数体 resume/acquired/degraded 三条分支只 `return {dict}`（无退出码），`:2594` 强制 `result, code = ...` unpack → dict 的 key 数 >2 时抛 `ValueError: too many values to unpack (expected 2)`。这是 raw-20261207T103836Z 合入后的回归。
- 二元决策：**继续**。方向：三条单返回分支补齐退出码（resume→0、acquired→0、degraded→1），并补回归测试。

### 外部锚点（引用原文，至少两类）

- 函数契约声明：`platform-adapter.py:1310`「def wt_claim_decision(raw_key: str) -> tuple[dict, int]:」。
- 契约文档：`platform-adapter.py:1313-1317`「Returns (result, exit_code): 0 acquired / resumed ... 3 blocked by platform doing holder ... 1 read degraded (debt, not fact)」。
- 调用方 unpack：`platform-adapter.py:2594`「result, code = wt_claim_decision(a[2] if len(a) > 2 else "")」。
- 既有同类测试（进程级 exit-code 契约）：`test-wt-create-claim-exit.py:1-3`「AT-001: wt-create must honour claim-doing's exit codes (raw-20261206T003924Z)」。
- 实测证据：本会话 wt-create 三次复现（#4174、#4992、本 key）均打印 `ValueError: too many values to unpack (expected 2)`。

- 判定（五选一，必须给证据）：**bug**——契约声明返回二元组，实现三分支漏退出码，调用方解包崩溃；属 raw-20261207T103836Z 引入的实现回归。
- 与既有断言的冲突：无——修复使实现向既有契约收敛，不推翻任何断言。
- 影响面：`platform-adapter.py` 的 wt_claim_decision 三处 return；新增回归测试；无需改 wt-create（其 fallback 已正确处理 degraded，但退出码修复后其依赖的 `_claim_rc` 判定更可靠）。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（workflow capability）——认领决策 CLI 的退出码契约修复。
- Q2 职责边界：唯一真源 `platform-adapter.py:wt_claim_decision`；不新增第二套判定。
- Q3 结构性冲突：无——补退出码是补齐既有二元组契约，不要求额外工位/流程。
- Q4 门禁失配：无——不改门禁判据，只修实现与测试。

## Input

- raw-20261208T052604Z（GitHub #4999 / Gitee IL19GU），P1，kind=fix。

## Problem

- `wt_claim_decision` 声明返回 `tuple[dict, int]`，但 resume/acquired/degraded 三分支只返回单 dict；`:2594` `result, code = ...` 强制 unpack 2 元组 → 三个正常路径均抛 `ValueError: too many values to unpack`，退出码不可靠，stderr 噪声干扰排障。

## Brainstorm

### Option A: 补齐退出码（推荐）
- resume→`0`、acquired→`0`、degraded→`1`，与 docstring 一致；三处 return 后加 `, 0` / `, 1`。
- 好处：最小改动，直接对齐既有契约；wt-create 的 `_claim_rc` 判定恢复正常；无副作用。
- 代价：需补回归测试钉住三路径退出码。

### Option B: 改调用方为单值返回
- 让 wt_claim_decision 只返回 dict，退出码改在 `__main__` 里基于 decision 映射。
- 好处：类型更简单。
- 代价：改动更大、推翻既有 tuple 契约与 docstring，且 `claim-doing`/其它调用方需同步改，回归面大——否决。

## Decision: Option A（补齐退出码 resume/acquired→0, degraded→1）

- 理由：契约已声明，实现漏补，最小修法即对齐；风险最低且可测。
- 保底：保留 `holders`/`local_owned`/`claimed` 三条 `, 3` 路径不变；新增回归测试断言三种正常路径的退出码与 stdout JSON decision。

## Candidate

- candidate_id: C-20261208T052604Z-A
- status: promoted
- milestone: M-20261208T052604Z-A
- promoted_issue_id: I-20261208T052604Z-A