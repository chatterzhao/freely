---
b1_id: B1-20261208T124327Z
phase_state: completed
source_raw: raw-20261208T124327Z
produced_candidate: C-20261208T124327Z-A
created_at: 2026-12-08
---
# B1_IBM: 中途接手他人 PR 的工位叙事（wt-adopt-pr）

## 0. 设计意图审计

关键词广搜：wt-create / pr-create-guarded / pr-merge-guarded / test-pre-merge / reference-transaction / pr-create-gate-passed / raw replica reconciliation / doing-claims / GATE 1。

现状是单向生命周期：`raw(open) → wt-create → B1/B2 → dev → test → pr-create → pr-merge → wt-close(raw closed)`。中途接手一个已存在的 PR 是逆向场景：PR 已存在、head 分支只在远程、raw 通常已 closed、本地没有工位。现有门禁没有为这个场景设计入口。

## 0.1 实测死角（2026-12-08 接手 Gitee PR236/201）

1. 裸 `git worktree add -b review/*` 可建树，但 `pr-merge-guarded` 只接受 fix|feature|hotfix|release/*。
2. `git branch -m review/* → fix/*` 可改名，但 pre-push 要求 `.freely/run/pr-create-gate-passed`。
3. `pr-create-guarded` 要求专用 `test-pre-merge-*` 工位 + raw replica 配置，裸 worktree 均缺。
4. `wt-create` 拒绝 CLOSED raw；`--reopen` 被 doing 认领拦。
5. 平台 PR merge 因分支落后 develop（milestones.md / epics-map.svg 冲突）失败。
6. docs-only 豁免 `FREELY_SKIP_CREATE_GATE` 在 pre-push.sh 顶层误用 `local`（脚本 bug）。
7. 同 raw-key 可能有多个 PR（PR245 已 merged，PR236 是重复），接手前未做重复识别。

锚点：CONSTITUTION §5（门禁不可绕过）、AGENTS.md 速查表（必须走封装命令）、raw-20261205T084654Z（原子认领）、raw-20261207T103836Z（只读不写）、raw-20261208T105122Z（读失败不伪造 absence）。

## 0.2 四问

- Q1 意图：让"接手已有 PR"成为一等公民，而不是临时改名/绕过。
- Q2 职责：adopt 只负责"把远程 PR 变成合规本地工位"，后半段复用现有 pr-create → review → merge → close。
- Q3 反设计：不新增第二套治理状态，不绕过任何 gate。
- Q4 门禁强度：准入更严（分支-key ↔ candidate-key 校验、重复 PR、doing 认领），不放宽。

## Decision

新增 `freely wt-adopt-pr <pr-ref> [--platform github|gitee] [--take-over --reason "..."]`（thin command，bin/freely 分发）。用户设想被完整采纳：第一步仍走正常 wt-create（创建 dev + companion test 工位），区别只在"越过新建分支"——用平台 PR 分支填充本地分支，之后继续更新原 PR。

封装 7 步：解析 PR → 重复 PR 识别（同 raw 已有 merged → 提示关闭）→ doing 认领判定（他人持有拒绝，take-over 留痕）→ 正常 wt-create → fetch/reset 到平台 PR head → 同步 test 工位 → 打印标准后续步骤。

## 边界

不放宽任何 gate；不改 pr-create/merge 后半段；不与 C-20261204T134806Z-A（claim 租约）重叠。

## 外部锚点

https://github.com/chatterzhao/freely/issues/5068 、https://gitee.com/zhaoquan/freely/issues/IL1EZD （本 issue）；重复 PR 实证 https://gitee.com/zhaoquan/freely/pulls/245 （merged）与 https://gitee.com/zhaoquan/freely/pulls/236 （重复）。
