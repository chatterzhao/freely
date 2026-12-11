---
b1_id: B1-20261210T100818Z
phase_state: completed
source_raw: raw-20261210T100818Z
source_url: https://github.com/chatterzhao/freely/issues/5291
produced_candidate: C-20261210T100818Z-A
created_at: 2026-12-10
---

# B1_IBM: feedback edit 临时文件与谎报修复

> 结论：**继续**，单一 candidate `C-20261210T100818Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `feedback edit` / `feedback_edit_discovery` → runtime/freely:25304-25393、sync/feedback_edit_discovery.py
  - `local issue.md body updated` → runtime/freely:25393；B2 story `feedback-edit-platform-discovery/prd.md`
  - `workflow_kind` / `--build-platform-body` → sync/feedback_edit_discovery.py、raw-20261207T125145Z
  - `mktemp /tmp/freely-feedback-edit-issue` → runtime/freely:25309
  - raw key `raw-20261210T100818Z` → docs/B1-docs/raw-20261210T100818Z/issue.md
- 怀疑多份文档: 是——同一功能有「设计非目标文档」「既有验收测试」「当前运行时实现」三类，不可只读其一。
- 三类分层表:
  - 当前生效实现: runtime/freely 的 edit 分支（权重：现状，含缺陷）
  - 历史局部文档: docs/B2-docs/human/feedback/raw-20261125T100958Z/ 验收 4（权重：设计真源：不写本地 issue.md）
  - 当前权威恢复点: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/（权重：边界真源）
- 矛盾清单: 设计声明「不写本地 issue.md」，实现却对 /tmp stub 写入并打印「local issue.md body updated」；测试 AT-001 第 4 条从未被断言。
- 二元决策: **继续**。证据：github #5291（https://github.com/chatterzhao/freely/issues/5291）的实测——32 条 raw 全部谎报、/tmp 残留 34 个 stub；源码直读证实成功路径无 `rm`。
### 外部锚点（引用原文，至少两类）:
  - 设计文档: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/prd.md「不要求 wt-create、不写本地 issue.md」
  - 既有验收测试: docs/B2-docs/human/feedback/raw-20261125T100958Z/verification/pre-tests.md「缺本地文件时不写本地 issue.md」
  - 门禁源码注释/理由: bin/check-runtime-size「the file may only get smaller; do not raise the budget」
  - 既有同类实现: sync/feedback_edit_discovery.py（frontmatter 读取与 platform body 契约）
- 判定（五选一）: bug（实现偏离设计契约：谎报 + 临时文件泄漏）
- 与既有断言的冲突: 有——AT-001「不写本地 issue.md」与实现打印「local issue.md body updated」冲突；修实现，不改设计。
- 影响面: runtime/freely edit 分支、test-feedback-edit-platform-discovery.py 断言、/tmp 清理语义。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（反馈命令正确性）+ 治理元数据修复（测试断言缺口）
- Q2 职责边界: 与 platform-adapter 的 update-issue 共享职责；本地写回仅属「真实本地文档」路径，discovery 只读平台。
- Q3 结构性冲突: 按字面把「更新本地文档」泛化到 stub 会产生「不写却报写」的反设计 → 区分真实文档与临时 stub 两种路径。
- Q4 门禁失配: check-runtime-size 测「行数不增」，本轮修复需净持平或净减，不靠抬高预算绕过。

## Input
来源 raw-20261210T100818Z（github #5291，P2）。缺陷 1：无本地文档时谎报已更新；缺陷 2：成功路径不清理 /tmp 临时文件；缺陷 3：AT-001 第 4 条无真实断言。

## Problem
`runtime/freely` edit 分支把 `_issue_file` 从真实本地路径重赋值为 `/tmp` mktemp stub，却无条件写回并打印「local issue.md body updated」，且成功路径无 `rm`。

## Brainstorm
### Option A（采用）: 用 `_tmp_issue` 标志区分真实文档与 discovery stub；stub 路径不写回、打印「platform-only」提示；成功与失败路径均清理临时文件；补真实断言。
### Option B（否决）: 删除 discovery 能力，强制要求本地文档——违背 AT-001 已确认的刻意设计。
### Option C（否决）: 只改提示文案不改文件生命周期——临时文件仍泄漏，缺陷 2 未修。

## Decision: Option A
- 理由：同时在实现与测试两侧闭合三个缺陷，且保持对已确认设计的忠诚。
- 行数约束：修复在 edit 分支内局部替换，不新增函数，净增控制在个位数（基线已超预算，不引入新门禁回归）。

## Candidate
- candidate_id: C-20261210T100818Z-A
- status: promoted
- milestone: M-20261210T100818Z-A
