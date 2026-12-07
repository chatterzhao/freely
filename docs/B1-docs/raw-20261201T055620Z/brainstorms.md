---
b1_id: B1-20261201T055620Z
phase_state: completed
source_raw: raw-20261201T055620Z
source_url: https://github.com/chatterzhao/freely/issues/4786
produced_candidate: C-20261201T055620Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — 工位平台配置漂移导致 GitHub PR 被静默跳过

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 平台配置 `configured_platforms` / `FREELY_REPO_PLATFORMS` → `docs/system/workspace/scripts/sync/platform-adapter.py:1042-1058`（只读 env/config）。
  - PR 更新 `guarded_pr_update` → `platform-adapter.py:1653`（用 configured_platforms，无 remote 交叉校验）。
  - 远端来源 `git remote -v` / github.com / gitee.com → 未被 configured_platforms 参考。
  - 现有测试 `test-guarded-pr-plan-diagnostics.py` / `test-command-lifecycle-pr-update.py`（加载 adapter 的函数级测试范式）。
- 怀疑多份文档: 是——「配置（FREELY_REPO_PLATFORMS）」与「真实远端（git remote）」两个来源，配置落后时无人交叉校验。
- 三类分层表:
  - 当前生效实现: `configured_platforms`（只读 env/config）与 `guarded_pr_update`（消费它）。
  - 历史局部文档: issue 正文中 raw-20261201T042749Z 的具体工位路径（背景）。
  - 当前权威恢复点: 「用户要求双平台全部同步」+ 「git remote 已指向 github.com」事实。
- 矛盾清单: 主克隆 config=github,gitee，旧工位 config=gitee，且 origin 双 pushurl 已把内容推到 GitHub，但 configured_platforms 只信工位 config → GitHub PR 静默缺失且返回全绿失败。
- 二元决策: 继续（方向：guarded_pr_update 增加 remote 检测交叉校验；检测到远端平台未纳入配置时显式 fail-closed，不再静默；补函数级测试）。

### 外部锚点（引用原文，至少两类）:
- 设计文档/契约: issue「用户要求双平台（Gitee+GitHub）全部同步，这一步静默缺失」「若检测到的远端平台未被纳入 configured_platforms，应当显式报错/警告而不是静默跳过」。
- 缺陷源码: `platform-adapter.py:1042-1058`（configured_platforms 仅 env/config）；`guarded_pr_update:1653` 直接用该列表。
- 既有测试范式: `test-command-lifecycle-pr-update.py` 的 `load_adapter()` + monkeypatch。
- 判定（五选一）: **实现未完成**——缺少远端检测与漂移告警/失败。
- 与既有断言的冲突: 无。仅新增 fail-closed 校验；正常双平台配置不受影响。
- 影响面: `guarded_pr_update` 与新增 `detected_git_remote_platforms`；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（平台同步正确性）。
- Q2 职责边界: `configured_platforms` 拥有「要同步哪些平台」判定；`git remote` 提供客观远端事实。二者不一致时由 guarded_pr_update fail-closed。
- Q3 结构性冲突: 无。只加交叉校验，不改变正常路径。
- Q4 门禁失配: 现实现把「配置」当唯一真相、忽略远端事实，与「双平台全部同步」维度不一致；修复不改门禁，只补检测。

## Input
- raw issue `raw-20261201T055620Z`（GitHub #4786），kind=fix，severity=P2。
- 现象：pr-create-guarded rc=0、failed_platforms=[]，但 platforms 只有 gitee，GitHub 无 PR（push 已经由 origin 双 pushurl 到达 GitHub）。

## Problem
`configured_platforms()` 只读 env/工位 config；旧工位 config 落后于主克隆（gitee vs github,gitee）时，`guarded_pr_update` 静默只做单平台并返回全绿，误导性强。

## Brainstorm
### Option A: guarded_pr_update 增加 remote 检测；检测到远端平台未配置则 fail-closed 报错
- 优点：不改正常路径；漂移时显式失败，不再静默；最小。
### Option B: 自动把 remote 平台并入 configured_platforms
- 优点：自动补齐。缺点：可能向用户未显式启用的平台写数据，风险大。
### Option C: 每次 guarded 命令前刷新工位配置
- 优点：根因对齐。缺点：涉及写配置、跨进程，范围大。

## Decision: Option A
- 理由：符合 issue「显式报错而不是静默跳过」，最小且安全；自动补平台（B）越权，刷新配置（C）超 scope（可作为后续）。
- 边界：正常 github,gitee 配置路径行为不变。

## Candidate
- candidate_id: C-20261201T055620Z-A
- status: promoted
- milestone: M-20261201T055620Z-A
- design_verdict: 实现未完成
