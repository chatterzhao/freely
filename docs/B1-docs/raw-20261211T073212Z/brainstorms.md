---
b1_id: B1-20261211T073212Z
phase_state: completed
source_raw: raw-20261211T073212Z
source_url: https://github.com/chatterzhao/freely/issues/5392
produced_candidate: C-20261211T073212Z-A
created_at: 2026-12-11
---

# B1_IBM: doing 标签排除未覆盖远端分支/PR 场景

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表:
  - `doing` / `filter_open_issues_by_label` → `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:544-564`（仅按平台 label 排除）、`:1265`（--label 帮助）
  - `recall fetching branch head` / `ls-remote` → 全仓 runtime/scan 脚本无远端分支认领检查
  - `wt-create` claim → `docs/system/workspace/scripts/worktree/wt-create:1060-1074`（只比对 github/origin develop SHA，不查目标 raw 的远端分支）
- 怀疑多份文档: 是。claim 语义同时存在于平台 label、本地 doing-claims、git 分支/PR 三处，只读一处必误判。
- 三类分层表:
  - 当前生效实现: `task-lifecycle-scan.py::filter_open_issues_by_label`（平台 label 排除）
  - 历史文档: AGENTS.md 的 doing 叙事、各 skill 的认领说明
  - 权威恢复点: 平台 open issue + 远端分支/PR + 本地 worktree 的交集
- 矛盾清单: scan 声称默认排除 doing，但不查远端分支；真实事故 raw-20261210T111642Z 被重复开工并分叉。
- 平台 open issue 广搜: github #5392（本 raw，OPEN，doing=本工位）——可证伪断言「远端分支未被排除」，验证：支持（本会话实测）。gitee IL2553 同文副本（读取成功）。
- 多 issue 治理: 本 raw 为唯一 owner，无重复；不吸收 #5330/#5333（scan 分类缺陷，部分覆盖）。
- 二元决策: **继续**（方向：scan 增加远端 fix/feature 分支认领检查，命中标 doing 且 ready=false，并提供 --include-claimed 逃生口）。

### 外部锚点
- 实现: `task-lifecycle-scan.py:544-564` 只按平台 label 过滤。
- 实现: `task-lifecycle-scan.py:1055-1070` fresh 分支无条件 ready=true。
- 真实证据: raw-20261210T111642Z 本地完成流程后发现远端等价 PR #320/#5305 与 develop 合并 715aa50fe。
- 判定（五选一）: **设计不完整**（claim 模型只覆盖平台 label，缺远端分支/PR 维度）。
- 与既有断言冲突: 无——新增第二 claim 信号，不放宽现有门禁。
- 影响面: `task-lifecycle-scan.py` 的扫描决策树与 CLI；scan 输出新增 doing/claimed_by/remote_branches 字段。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（claim 发现）。
- Q2 职责边界: 平台 label 仍由 wt-create/pr 流程维护；远端分支是第二只读信号，不写平台。
- Q3 结构性冲突: 无。一个 key 可有多个 claim 信号，合并为统一 doing 视图。
- Q4 门禁失配: 现有门禁测文档/测试存在性；本轮维度是 scan 输出的可判定性，用 RED 测试锁定。

## Input / Problem
- scan 把已有远端 fix/feature 分支的 key 仍标为 1a_fresh(ready)，导致重复 wt-create 与 git 分叉；本会话已实际付出备份+手工清理成本。

## Brainstorm
- Option A（采用）: scan 读取 git ls-remote --heads，按 raw key 匹配远端 fix/feature 分支，命中则 emitting doing item（ready=false）并加 --include-claimed 逃生口。改动单文件、只读、失败开放。
- Option B（否决）: 让 wt-create 查询 GitHub/Gitee PR API 判断 ownership——改动跨模块、平台不可读时 fail-closed 会阻断所有 wt-create。
- Option C（否决）: 要求所有 agent 手工打 doing label——依赖人/agent 纪律，不可强制。

## Decision
- 选 Option A。scope 限定为远端分支信号；PR ownership 判定留作 follow-up（本 raw 期望 1 已满足主路径）。

## Research
- B0 广搜见 §0；已核对 raw-20261210T111642Z 真实事故证据。

## Acceptance
- candidate acceptance_criteria 必须覆盖：远端分支 key 不再 ready；--include-claimed 可查看；无远端分支的 key 行为不变。
