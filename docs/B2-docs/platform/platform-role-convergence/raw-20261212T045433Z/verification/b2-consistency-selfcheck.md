# B2 产物一致性自检（tasks.md G1）

- raw: raw-20261212T045433Z
- milestone: M-20261212T045433Z-A
- 执行位点: dev 工位 `fix/raw-20261212T045433Z-platform-role-convergence`
- 目的: G1 要求在进入 pr-create-guarded 之前，一次性核对 B2 五类产物互相自洽，而不是等到
  promote-finalize 才补字段。本文件记录核对口径与实测结果，可复跑。

## 1. I-* phase_state

| issue | phase_state（issue 文件） | phase_state（milestones.md committed_issues） |
|-------|--------------------------|---------------------------------------------|
| I-20261212T045433Z-A | in_dev | in_dev |
| I-20261212T045433Z-B | in_dev | in_dev |
| I-20261212T045433Z-C | in_dev | in_dev |
| I-20261212T045433Z-D | in_dev | in_dev |

结论：两面一致，无 `done_b2_ibm` 残留。四片均在 dev 实现完成后进入 `in_dev`，等 G2 合并
后在 promote-finalize 阶段统一进终态。

复跑：
```bash
for k in A B C D; do grep -m1 '^phase_state:' docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-$k.md; done
```

## 2. pre-tests.md adequacy v2

| 项 | 数值 |
|----|------|
| acceptance items | 26（AT-A01..A07 / AT-B01..B07 / AT-C01..C07 / AT-D01..D05） |
| red-green-status=green | 22 |
| red-green-status=not_applicable | 4（AT-A07 / AT-B07 / AT-C07 / AT-D05，回归锚点） |
| status=passed | 22 |
| status=pending / red | 0 / 0 |
| artifact_ref 悬空 | 0（26 个 artifact_ref 全部指向 `verification/test-evidence/*.log` 的真实文件） |

四个 `not_applicable` 项的替换证据（`replacement_evidence`）已在 pre-tests.md 内逐条给出，
并在同名 `.log` 中记录原因：`test-platform-capability-roles.py` 全量套件在本机 harness 中把
子进程 `bash` 解析到 WSL 启动器（安全策略拦截），at-014/at-015 无法产出 stdout；该限制在
develop 基线上可复现，非本改动引入。

复跑：
```bash
python3 bin/pretests-gate --project . --issue docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-A.md --require-adequacy
```

## 3. tasks.md

A1~A11 / B1~B11 / C1~C10 / D1~D8 共 40 项全部 `[x]`；治理项 G1~G4 按顺序推进，本文件即
G1 的核对记录。

## 4. Implementation Decision Note

- `code-reviews/implementation-decision-note.md`（总纲，决策边界）
- `code-reviews/code-review-I-20261212T045433Z-{A,B,C,D}.md`（分片实现决策 + 改动摘要表）

四片 issue_id 与 IDN 的 `phase_state: done_b2_ibm` 字段保持 B2 口径；实现侧状态由 I-* 的
`phase_state: in_dev` 承载，两者分开表达，不互相覆盖。

## 5. 治理门禁实测

| 门禁 | 命令 | 结果 |
|------|------|------|
| epics-map | `python3 bin/check-epics-map` | `OK: 26 epics, 388 stories aligned (414 total)` |
| cross-platform | `python3 bin/check-cross-platform` | `ok: no known cross-platform anti-pattern found` |
| governance-merge | `bin/governance-merge-gate --range develop..HEAD` | passed（candidate promoted + promoted_issue_path 齐备） |
| pretests adequacy | `pretests-gate --require-adequacy`（逐 issue） | 仅剩 `task_closeout_incomplete`（治理项未勾选），无产物缺字段 |
| bin projection | `python3 bin/check-bin-projection` | 仅基线 `bin/init-materialize-templates`（45 行 > 40 未登记），本片已移除失效的 `bin/issue-sync-batch.py` 条目 |
| file size | `bash bin/check-file-size` | 14 个基线既存超限文件，本片未新增超限文件类别（`platform-adapter.py` 基线即 ERROR，本片 +698 行仍在同一 ERROR 档） |

file size 说明：本片把 `platform-adapter.py` 从 3895 行改到 4593 行，其中 §D 的 CI 角色消费者
（`_checks_for_platform` / `_verdict` / `ci_checks_for_roles` / `complete_governance_check`）是新增
能力面。把 4593 行降到 1000 以下属于平台适配器整体拆分，超出 raw-20261212T045433Z 的 scope
（本 raw 的边界是「平台角色收敛」，不是「adapter 拆分」），已作为 residual risk 记入 §D 的 IDN，
不在本片顺手扩大改动面。

## 6. 结论

G1 通过：五类产物（I-* phase_state / pre-tests adequacy / tasks / IDN / milestones / epics-map）
互相自洽，剩余未勾选项只有按顺序推进的 G2~G4 治理动作本身。
