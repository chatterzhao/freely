---
b1_id: B1-20261208T045902Z
phase_state: completed
source_raw: raw-20261208T045902Z
produced_candidate: C-20261208T045902Z-A
created_at: 2026-12-08
---
# B1_IBM: issue-sync 裸 raw key 无法定位 B1 目录

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 解析器: `_issue_file_for` / `ISSUES_DIR` → bin/issue-sync.d/lib-frontmatter.sh:24, cmd-promote-finalize.sh:10, cmd-promote.sh:8
  - 调用入口: `issue-sync promote-finalize|update|close|comment` → bin/issue-sync:181, cmd-*.sh
  - 修复提示: `content_diverged_diagnostic` → docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:210
  - B1 目录命名: `docs/B1-docs/raw-<key>/issue.md`（全 repo 统一 raw- 前缀）
- 怀疑多份文档: 是——id 语义在三处：`local_id`（frontmatter 为 `raw-<key>`）、目录名（`raw-<key>`）、命令行入参（提示/文档给裸 `<key>`）。
- 三类分层表:
  - 当前生效实现: bin/issue-sync.d/lib-frontmatter.sh `_issue_file_for`（权重：现状）——只认 `$ISSUES_DIR/<id>` 与 B2 issues，不认 `raw-<id>` 回退。
  - 历史局部文档: 旧命令内联 `$ISSUES_DIR/$raw_id/issue.md`（cmd-promote*/promote-finalize 绕过 `_issue_file_for`）（权重：遗留，未收口）。
  - 当前权威恢复点: bin/issue-sync 的 `_issue_file_for` 设计注释「resolve an issue document by local id across both layouts」+ raw_reconciliation 提示（权重：应作为单一解析口径）。
- 矛盾清单: raw_reconciliation.py:210 提示 `promote-finalize {bare}`；但 cmd-promote-finalize 直接 `$ISSUES_DIR/$bare/issue.md` 缺失 → 报错。提示与实现不一致。
- 二元决策: 继续（统一解析口径：让 `_issue_file_for` 支持 `raw-<id>` 回退，并让 promote/promote-finalize 复用它）。

### 外部锚点（引用原文，至少两类）:
- 设计文档: docs/LAWS.md（issue 文档以目录 local_id 为身份；B1 目录统一 `raw-<key>`）
- 既有验收测试: test-gitee-issue.py / issue-sync 相关测试断言 B1/B2 双布局可解析
- 门禁源码: raw_reconciliation.py:210 `content_diverged_diagnostic` 输出的 suggested_command
- 既有同类实现: `_issue_file_for` 已支持 B1 直连 + B2 `*/issues/<id>.md` 两种布局（#4183）
- 判定（五选一）: 实现偏差——`_issue_file_for` 设计为跨布局解析，但 promote/promote-finalize 绕过它；且缺少 `raw-` 前缀回退。
- 与既有断言的冲突: 无；本修法补齐既有解析口径，不放宽任何门禁。
- 影响面: issue-sync 全部子命令的 id 解析（create/update/comment/close/status/promote/promote-finalize）。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（CLI 参数解析健壮性）。
- Q2 职责边界: 单一解析口径归 `_issue_file_for`；本 issue 只补 `raw-` 回退并让 promote 家族复用，不重写各 cmd。
- Q3 结构性冲突: 无。
- Q4 门禁失配: 无需改门禁；新增单元测试守解析，不放宽。

## Input
- raw-20261208T045902Z：promote-finalize 裸 key 提示命令失败（GitHub #4992 / Gitee IL19AK，本会话狗粮实测）。

## Problem
`raw-reconciliation` 修复提示给 `freely issue-sync promote-finalize <bare-key>`，但 `cmd-promote-finalize` 直接拼 `$ISSUES_DIR/<bare-key>/issue.md`，而 B1 目录实为 `raw-<key>` → 报 not found。裸 key 对该命令及绕过 `_issue_file_for` 的 promote 家族均失败。

## Brainstorm
### Option A: 只改提示文本用 raw-<key>
改动最小，但 CLI 仍对裸 key 脆弱；其他 skill/文档仍可能给裸 key；治标。
### Option B: 统一到 `_issue_file_for` + 加 `raw-` 回退（推荐）
`_issue_file_for` 增加「若无 `$ISSUES_DIR/<id>` 则尝试 `$ISSUES_DIR/raw-<id>`」；cmd-promote/cmd-promote-finalize 改用 `_issue_file_for`。裸 key 与 raw-<key> 均可解析，一处修复覆盖全家族。
### Option C: 要求所有调用方一律传 raw-<key>
依赖使用方自觉，提示/文档易漂移，退回 Option A 问题，否决。

## Decision: Option B
- 理由: 单一解析口径、根因修复、覆盖全家族，改动集中且可单元测试。

## Candidate
- candidate_id: C-20261208T045902Z-A
- status: promoted
- milestone: M-20261208T045902Z-A
