---
b1_id: B1-20261208T145938Z
phase_state: completed
source_raw: raw-20261208T145938Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1FMX
produced_candidate: C-20261208T145938Z-A
created_at: 2026-12-08
---

# B1_IBM: develop 重复 merge 与残留冲突标记

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 docs/ bin/ .freely/）：
  - 命令名/门禁名：`update-ref`, `git pull --no-rebase`, `merge --ff-only`, `pr-create-guarded`, `pr-merge-guarded` → `worktree/pr-create-guarded:152,466`、`worktree/pr-merge-guarded:800-813`、`worktree/wt-create:1066-1080`
  - 机制名/字段名：`reference-transaction`, `pre-commit`, `conflict marker`, `MERGE_HEAD`, `dirty` → `.githooks/*`、`docs/system/workspace/hooks/pre-commit.sh`、`governance-merge-gate`
  - raw key/事故名：`20261208T145938Z`, `20261208T105122Z`, `20261208T095516Z`, `remove residual merge markers` → raw-145938Z issue.md、`e90bfbaaa`、`7295219ad`
- 怀疑多份文档：是——同一「update-ref 只改 ref 不改工作区」问题在 pr-merge-guarded 与 wt-create 中已有修复注释，pr-create-guarded 却仍是裸 update-ref；不能只读一份就下结论。
- 三类分层表：
  - 当前生效实现：`worktree/pr-merge-guarded:794-815` + `worktree/wt-create:1064-1083`（已按 checked-out 分支走 `merge --ff-only`，非 checked-out 才 update-ref）（权重：现状/权威恢复点）
  - 当前有缺口实现：`worktree/pr-create-guarded:139-159`（Step 1b 无条件 `git update-ref`，且 Step 3 `:466` 用 `git pull --no-rebase`）（权重：现状，本轮修）
  - 历史局部/证据：`e90bfbaaa`、`7295219ad` 两个 cleanup commit；raw-20261208T105122Z 19 次 merge 的 git log（权重：证据，非现状）
- 矛盾清单：pr-merge/wt-create 的注释明确「update-ref moves only the ref… fake dirty files」，pr-create 的注释却只说「controlled sync … only fast-forward allowed」——同一仓库对同一原语的风险判断不一致，pr-create 落后。
- 二元决策：**继续**。理由：已定位具体缺口（pr-create Step 1b 未跟随既有 ff-only 模式），且残留冲突标记检测在 hooks 中完全缺失（grep 无命中），诉求未被任何其他 issue 覆盖。

### 平台 open issue 广搜 + 多 issue 治理

执行 `search_all_platform_open_issue(["merge conflict"])` 与 `(["repeat merge"])`：

| platform | issue_id | title | state | 命中关键词 | 可证伪断言 | 验证结果 |
|---|---|---|---|---|---|---|
| gitee | IL1FMX | [RAW-20261208T145938Z] fix: develop 反复 merge 同一 raw 产生重复 merge commit 与残留冲突标记 | OPEN | merge conflict / repeat merge | 本仓库存在重复 merge 与残留标记问题 | 支持（本 issue 自身 + 下方锚点） |
| github | unknown | — | unknown | — | 是否有重复 issue | 未决（读失败，记 sync debt，不得当「无命中」） |

- 多 issue 治理：仅 Gitee IL1FMX 命中，无重复/部分覆盖 issue；无依赖排序需求。
- 治理动作：继续，按本 issue 实现；GitHub 读取失败记为 sync debt，不据此判定无重复。

### 外部锚点（引用原文，≥2 类）

- 设计文档：`docs/LAWS.md`「merge/promotion/release 前执行 ./bin/wt-status-all，结果全 CLEAN」；`docs/CONSTITUTION.md` §5 基线结构要求治理与实现可追溯。
- 既有验收测试：raw-20261208T095516Z 引入的 ff-only 同步测试（pr-merge-guarded 中 checked-out 分支路径）；`test-no-bare-bash-subprocess.py` 对 GPL 式门禁强度的断言风格。
- 门禁源码注释/理由：`worktree/pr-merge-guarded:800-804`「raw-20261208T095516Z: update-ref moves only the ref. When $target is the checked-out branch … HEAD moves while index/worktree stay put -> fake dirty files and a merge/stash retry loop. Use a real ff-only merge for the checked-out branch」；`worktree/wt-create:1066-1068`「update-ref moves only the ref. When develop is the checked-out branch in the primary worktree, HEAD moves while index/worktree stay put -> a fake reverse staged diff」。
- 既有同类实现：`pr-merge-guarded` 与 `wt-create` 的 checked-out ff-only + dirty guard 双分支模式（本轮直接复用，不造第二套）。
- 配置约束：`.githooks/` 已启用（`core.hooksPath=.githooks`），hook 真源在 `docs/system/workspace/hooks/`，禁止削弱。

- 判定（五选一，附证据）：**实现不完整 + bug**。证据：同一风险在 pr-merge/wt-create 已修但 pr-create 未修（实现不完整）；残留冲突标记在 hook 中零检测（bug——缺 fail-closed 边界）。
- 与既有断言的冲突：无。本轮不改任何既有「必须拒绝」断言，只新增检测与复用既有 ff-only 模式。
- 影响面：`worktree/pr-create-guarded`（Step 1b / Step 3）、`docs/system/workspace/hooks/pre-commit.sh` + `reference-transaction.sh`（新增冲突标记 fail-closed）、`scripts/tests/` 新增回归测试；不删除历史 merge commit，不放宽 develop 保护。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力 + 治理元数据修复（受保护分支同步机制的缺口与标记检测缺失）。
- Q2 职责边界：`pr-merge-guarded` 拥有 develop 合并最终判定；`pr-create-guarded` 拥有 PR 前置同步；hook 拥有提交/引用边界的 fail-closed。三者不重复判定，本轮只补齐 pr-create 与 hook。
- Q3 结构性冲突：按字面实现「每次同步都走 IBM」会反设计——本轮不涉及任务创建，只修已有命令实现，无反设计。
- Q4 门禁失配：现有 gate 测路径/身份/存在性（update-ref 只测 ff 合法性），本轮维度是「ref 与工作区一致性」+「内容无残留标记」，维度不同 → 在 hook 层新增判据，不就地放宽既有 gate。

## Input
- 来源：平台 Gitee IL1FMX / GitHub #5109，raw key 20261208T145938Z，P2。
- 现象：同一 raw 产生 19 次 merge commit（105122Z）、两个事后 cleanup commit（e90bfbaaa / 7295219ad），develop 主工作区反复出现假脏。

## Problem
1. `pr-create-guarded:152` 在 fix 工位执行 `git update-ref refs/heads/develop`，只改 ref 不改主仓工作区 → 主仓 `git status` 假脏。
2. `pr-create-guarded:466` 的 `git pull --no-rebase origin develop` 每次产生 merge commit，多个 fix 工位反复同步 → 重复 merge。
3. `.githooks/` 与 `docs/system/workspace/hooks/` 中没有任何残留冲突标记检测 → 机械解决冲突后 `<<<<<<<` 可落盘，需事后 cleanup。
4. `pr-merge-guarded` 无「同一 raw 分支已合并则拒绝重复 merge」保护。

## Brainstorm

### Option A: 复用既有 checked-out ff-only 模式修 pr-create Step 1b
- 把 `pr-merge-guarded:794-815` 的分支直接搬到 `pr-create-guarded` Step 1b：检查当前分支是否就是 base，是则要求工作区 clean 后 `git merge --ff-only`，否则 update-ref；fetch 失败/分叉保持 warning。
- 优点：逐字复用已验证实现，风险最低；不引入新语义。
- 缺点：不解决 Step 3 的 `--no-rebase` 与重复 merge 保护。

### Option B: 完全不碰本地 develop ref，gate 只读 origin/develop
- 把 `--range $base..HEAD` 改为 `--range origin/$base..HEAD`，彻底删掉 Step 1b。
- 优点：根除假脏源。
- 缺点：`pr-merge-guarded`、policy 检查都依赖本地 develop 是当前值；改判据模型影响面大，需多命令联动，超出 fix scope。否决。

### Option C: hook 新增残留冲突标记 fail-closed + pr-merge 重复 merge 保护
- `pre-commit.sh` 对本次提交的 tracked 文件检测 `<<<<<<< / ======= / >>>>>>>`；`reference-transaction.sh` 对 develop 的更新做同样检测（只增不改既有判据）。
- `pr-merge-guarded` 在 merge 前检查 develop 历史是否已有同 raw key 的 merge commit，有则拒绝重复合并（幂等退出）。
- 优点：覆盖 issue 期望 2/3/4，fail-closed。
- 缺点：hook 新增检测需小心不误伤文档中的示例代码块（用「行首标记 + 同行非空」判据并在测试中覆盖）。

## Decision: Option A + C
- 理由：A 逐字复用既有已验证模式，消除假脏根因；C 补齐 issue 明确要求的 fail-closed 标记检测与重复 merge 保护。B（只读 origin）影响多命令判据模型，留作后续 lane，不在本 fix 内。
- 边界：不删除历史 merge commit；不放宽 develop 保护；不重复实现 merge guard / dirty guard；不改 Step 3 的 `--no-rebase` 语义（其 merge commit 是并发协商产物，另 lane 收敛）。

## Candidate
- candidate_id: C-20261208T145938Z-A
- status: promoted
- milestone: M-20261208T145938Z-A
- promoted_issue_id: I-20261208T145938Z-A
