---
b1_id: B1-20261208T105104Z
phase_state: completed
source_raw: raw-20261208T105104Z
produced_candidate: C-20261208T105104Z-A
created_at: 2026-12-08
---
# B1_IBM: gitee search state=all 触发 400 阻断 wt-create

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名 `search_raw_issue` → `docs/system/workspace/scripts/sync/platform-adapter.py:528/1002`、`docs/system/workspace/scripts/tests/test-gitee-issue-search.py:220`
  - 字段名 `state=all` → `platform-adapter.py:1006`（Gitee 硬编码）、`:537`（GitHub 用 all 合法）、`gitee-issue.py:465`（帮助文本声称 all 合法）
  - 命令名 `gitee-issue.py search` → `gitee-issue.py:282`、`test-gitee-issue-search.py`
  - 门禁名 `wt-create --source platform` → `docs/system/workspace/scripts/worktree/wt-create:731-744`、`AGENTS.md` 速查表
  - 相关 raw key `raw-20261208T060346Z`（引入 server-side search）→ `test-gitee-issue-search.py` 头部注释、`test-platform-adapter-gitee-search.py`
- 怀疑多份文档: 是——同一搜索能力有「当前实现」「契约测试」「帮助文本」三份，其中帮助文本与测试对 `state=all` 的说法冲突。
- 三类分层表:
  - 当前生效实现: `platform-adapter.py:1002-1006`、`gitee-issue.py:282-306`（权重：现状）
  - 历史局部文档: `test-platform-adapter-gitee-search.py` 注释中「state=all keeps historical-replica coverage」（权重：仅背景，已被 Gitee API 事实推翻）
  - 当前权威恢复点: `gitee-issue.py search` 子命令契约 + Gitee v5 API 实际行为（权重：当前真相）
- 矛盾清单: `platform-adapter.py:1004` 注释称 `state=all` 覆盖历史副本，`gitee-issue.py:465` 帮助称 all 合法；但 Gitee v5 `GET /search/issues` 实际返回 HTTP 400 `state does not have a valid value`。实现与测试（`test-gitee-issue-search.py:232` 断言 all）共同固化了错误假设。
- 二元决策: 继续——Gitee 无 `all` 语义，必须由调用方用 open+closed 两次读取实现等价覆盖；不是 dropped（无覆盖者）。平台副本 https://github.com/chatterzhao/freely/issues/5033 与 https://gitee.com/zhaoquan/freely/issues/IL1ECA 均 open，证伪结论：raw-20261208T060346Z 的 state=all 假设在 Gitee 被 API 400 证伪。

### 外部锚点（引用原文，至少两类）:
- 门禁源码注释/理由: `platform-adapter.py:970`「A read failure/timeout returns None so the caller can report `unknown` instead of a false 'no hit' (fail-closed).」
- 既有验收测试: `test-gitee-issue-search.py:241`「read failure must be unknown (None), not a confirmed no-hit」。
- 设计文档/API 契约: Gitee v5 `GET /search/issues` 实测 `state=all` → HTTP 400；`state=open|closed` → 正常返回 bare list。
- 既有同类实现: `GitHubHandler.search_raw_issue` 用 `gh issue list --state all` 合法，但不能照搬到 Gitee（平台语义不同）。

- 判定（五选一，必须给证据）: **bug**——实现把平台不支持的 `state=all` 传给 API，读失败被上层当作 no hit。
- 与既有断言的冲突: 有——`test-gitee-issue-search.py:232` 断言 `state == "all"`，必须改为断言 open+closed 两次读取；这是「测试固化错误契约」，测试该改而不是放宽实现。
- 影响面: `GiteeHandler.search_raw_issue`、契约测试两处、帮助文本；不改变 `is_identity_title` 身份判定和 fail-closed 语义。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（平台读取原语修复）。
- Q2 职责边界: `gitee-issue.py` 拥有单平台 API 参数契约，`GiteeHandler` 拥有跨平台语义适配；平台读失败最终判定由 `_retry_read` / `search_raw_issue` 包装层拥有（unknown）。
- Q3 结构性冲突: 无——open+closed 两次 server-side 读取仍是单次语义请求，不引入「每个 issue 一个工位」类反设计。
- Q4 门禁失配: 现有测试测「单次读取 + state=all」，本轮维度是「平台合法 state 值 + 读失败 unknown」，判据模型需从「all 一次」改为「open/closed 各一次 + 失败保留 unknown」，不绕过门禁。

## Input
- raw-20261208T105104Z（吃狗粮发现）：`wt-create --source platform` 对 gitee raw issue 永远报 not found。

## Problem
- `GiteeHandler.search_raw_issue` 硬编码 `state="all"`，Gitee API 400 → `search_issues` 返回 None → `{}` → wt-create 拒绝建工位。GitHub 侧不可读时全部阻塞。

## Brainstorm
### Option A: 在 GiteeHandler.search_raw_issue 层改为 open+closed 两次读取并合并
- 保持 `gitee-issue.py` 单请求契约不变；平台容错集中在 adapter 层。
### Option B: 在 gitee-issue.py cmd_search 层把 all 规范化为 open+closed 两次请求
- 改动 CLI 语义，影响所有调用方；契约测试需重写。
### Option C: 改用 list 全枚举绕过 state 参数
- 被 raw-20261208T060346Z 明确否决（多分钟门禁停顿），不采用。

## Decision: Option A
- 理由：职责边界最清晰（平台合法性由 adapter 适配），保留 fail-closed，改动面最小，不回归 raw-20261208T060346Z 的 server-side search 契约。
- 读失败语义：open/closed 任一读失败 → 返回 None（unknown），绝不伪造 absence；两者都确认无命中 → `{"matches": []}`。

## Candidate
- candidate_id: C-20261208T105104Z-A
- status: promoted
- milestone: M-20261208T105104Z-A
