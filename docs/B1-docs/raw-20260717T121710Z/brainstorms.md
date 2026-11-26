---
b1_id: B1-20260717T121710Z
phase_state: dropped
source_raw: raw-20260717T121710Z
source_url: https://github.com/chatterzhao/freely/issues/3977
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM（dropped 判定，簇规范）: worker launch verification blocked systemically

> 本判定覆盖 `raw-20260717T121710Z`（#3977，规范）、`raw-20260720T034538Z`（#4044）、
> `raw-20260720T044032Z`（#4049）；`raw-20260717T103026Z`（#3973）为其重复副本。
> 结论：**不再成立（已被合并工作覆盖）→ dropped**。本轮不写实现、不新增 candidate、不放宽任何门禁。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  1. 症状/字段名：`manager_worker_launch_verification_blocked`、`VERIFICATION_METADATA_PRESENT`、`worker-verification-contract.env` → `docs/system/workspace/scripts/runtime/freely:12314-12390`（contract 写入 / stub）、`:12412-12523`（缺失字段判定 / launchable 判定）、`:18502-18508`（recovery 写 blocked）；`docs/system/workspace/scripts/tests/test-freely-manager-runtime-recovery-blocks-without-verification-contract`。
  2. 机制/命令名：`a2a-exit --state submitted --role worker`、`launch_worker_from_manager_prompt_if_needed`、`recover_expected_running_workcells`、`rebind_active_worker_runtime_control_plane_if_needed` → `docs/system/workspace/scripts/runtime/freely:11472-11522`、`:13419-13500`、`:18486-18511`；`bin/a2a-exit`。
  3. 门禁/契约名：`verification contract` / 12 fields / `pretests-retirement-gate` / `target_lane=premerge-integration` → `docs/system/workspace/scripts/quality/pretests-gate`、`docs/system/workspace/scripts/quality/pretests-retirement-gate`、`docs/system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md:371-384`。
  4. 相关 raw key / issue：本簇 3977/4044/4049/3973 vs 覆盖者 `raw-20260621T090002Z`（#3210）、hotfix `raw-20260503T1520Z` → `docs/B1-docs/raw-20260621T090002Z/issue.md`、`.freely/goal-arch-debt.md:23,46,1642-1646,1864-1868`。

- 怀疑多份文档: 是——同一机制同时存在（a）当前生效 runtime 实现（freely 脚本两路径 warn+continue）、（b）历史覆盖者 issue/merge（#3210、`dc05ec9da`/`7fd1c9f47`）、（c）2026-07 历史报告（基于当时已修复代码链路上的陈旧 workcell 观测）。只读（c）会误判为「仍开」。

- 三类分层表:
  - 当前生效实现：`docs/system/workspace/scripts/runtime/freely:11494-11509`（rebind 路径）与 `:13458-13472`（launch 路径）——权重：现状（metadata 不完整仅告警并继续）。
  - 历史局部文档：`docs/B1-docs/raw-20260717T121710Z/issue.md`、`:raw-20260720T034538Z/issue.md`、`:raw-20260720T044032Z/issue.md`——权重：仅背景，描述的是 07 月轮次观测，不是当前实现。
  - 当前权威恢复点：`docs/B1-docs/raw-20260621T090002Z/issue.md`（#3210，absorbed+closed）+ merge `0cb64a54c` / commit `7fd1c9f47`、`e57ff1880` / commit `dc05ec9da`——权重：当前真相（同根因已收敛并合并）。

- 矛盾清单:
  - 历史 raw 称「all fields empty → VERIFICATION_METADATA_PRESENT=false → 全部 block」，但当前实现中 `worker_prompt_has_any_verification_metadata=false`（零字段）根本不进入 block 分支，只写 stub 并继续 launch（`freely:13458-13475`）。二者冲突，以当前实现为准。
  - 历史 raw 建议「closeout worker 跳过 contract 检查 / 恢复路径跳过 contract」，但恢复路径 fail-closed 是刻意设计（`test-freely-manager-runtime-recovery-blocks-without-verification-contract`）；真正的设计修正已由 #3210 完成——把完整 12 字段要求限定在 merge gate（test-pre-merge），launch/rebind 不再阻断。历史建议若照做会削弱门禁，不予采纳。
  - `.freely/goal-arch-debt.md:46` 的历史复核记为「仍成立」，`:23` 又记「按簇 dropped，不单独占轮次」；本判定以源码 + 覆盖 merge 为证，採后者并给出可核查证据。

- 二元决策: **dropped**。覆盖者：`raw-20260621T090002Z` / GitHub #3210（`docs/B1-docs/raw-20260621T090002Z/issue.md`，原文「所有 a2a-exit 委派的 worker 全部被 verification_blocked 拦截，无一启动。A2A task 累积在 submitted 状态，跨 session 变成僵尸。」，phase_state=absorbed、platform_state=closed）+ commit `dc05ec9da`（`e57ff1880` merge）+ commit `7fd1c9f47`（`0cb64a54c` merge）。

### 外部锚点（引用原文，至少两类）

- 覆盖者 issue 原文: `docs/B1-docs/raw-20260621T090002Z/issue.md`「verification gate 是为 test-pre-merge family 设计的……但 gate 没有区分 worktree 类型——它对 fix/raw-* 工位的常规 worker 也执行相同的检查」。
- 门禁/源码注释与理由: `docs/system/workspace/scripts/runtime/freely:11507-11508`「Continue with rebind — don't block on incomplete metadata. Full 12-field verification is enforced at merge gate for test-pre-merge family.」；`:13472`「Continue with launch — don't block on incomplete metadata」。
- 覆盖 commit 原文: `dc05ec9da`（2026-05-03）「Change: warn + chat-inbox feedback + continue launch for incomplete metadata, instead of blocking with return 1. Root cause of 100% worker launch failure rate since ACP refactor.」；`7fd1c9f47`（2026-06-21）「Path A (rebind) was blocking worker rebind when verification metadata was incomplete (return 1)... This caused all workers to launch successfully on cycle 1 (Path B, fork) but fail on cycle 2 (Path A, rebind) — accumulating zombie submitted tasks. Fix: Path A now matches Path B」。
- 既有验收测试: `docs/system/workspace/scripts/tests/test-freely-manager-worker-launch-legacy-prompt-without-verification-metadata:107-117`「legacy prompt without verification metadata should still launch ... [PASS] manager launch accepts legacy worker prompt without verification metadata」。
- 既有同类实现（刻意保留的反向断言）: `docs/system/workspace/scripts/tests/test-freely-manager-runtime-recovery-blocks-without-verification-contract`（缺 contract 时 fail-closed，合理，不是本簇 bug）。

- 判定（五选一，必须给证据）: **实现偏差 → 已由覆盖者修复（本轮判「诉求已被覆盖」）**。证据：上述 #3210 + 两个 merge + 当前两路径代码。不是「设计错误」——不改任何门禁/契约。
- 与既有断言的冲突: 无。保留 recovery fail-closed 断言与 test-pre-merge 12 字段断言，未修改/删除任何既有测试。
- 影响面: 仅治理层——4 条 raw 的 `phase_state` 与判定文档；runtime / quality gate / B2 契约零改动。

## 0.1 全局适配反思（四问）

- Q1 类别: 治理元数据修复（历史 proposed 空壳 raw 生命周期收口），**不是**流程能力变更。
- Q2 职责边界: worker launch verification 的最终判定权属于 `docs/system/workspace/scripts/runtime/freely` 与 `pretests-gate` / merge gate；本轮只认定历史 raw 已被覆盖，不接管判定权。
- Q3 结构性冲突: 无。若照 #4049 字面「给 closeout worker 放宽恢复门禁」，会产生「同一 contract 两套判定」的反设计——因此不按字面实现。
- Q4 门禁失配: 无。门禁维度（merge gate 的 12 字段）与本轮维度（历史 raw 是否仍成立）不一致，但本轮**不改判据模型、不绕过、不放宽**，只做只读判定与治理收口。

## Input

- 三份历史 raw（2026-07-17 / 07-20）描述同一症状：`a2a-exit --state submitted --role worker` 后 worker 全部 `manager_worker_launch_verification_blocked`，workcell 变僵尸；#4044 列出 12 个空字段，#4049 指向 `launch_worker_from_manager_prompt_if_needed` / `recover_expected_running_workcells`。

## Problem

- 历史 triage 记「仍成立」，但这是把 07 月观测当作当前事实。真实情况：同根因问题已在 2026-05（hotfix）与 2026-06（#3210 / `7fd1c9f47`）收敛，且两条 launch 路径当前都是「不完整元数据仅告警 + 继续」。
- 历史 raw 提出的「恢复路径跳过 contract 检查」会削弱刻意设计的 fail-closed 门禁，且已被更好的方案（launch 阶段不阻断 + 12 字段只在 merge gate 强制）取代。

## Brainstorm

### Option A: 按 #4049 字面改 runtime——给 closeout worker 在恢复路径跳过 contract 检查
- 需要改 `recover_expected_running_workcells` 的 fail-closed 判定，与 `test-freely-manager-runtime-recovery-blocks-without-verification-contract` 冲突；没有「当初设计错误」的证据（L0.3 举证不满足）。否决。

### Option B: 为 `write_worker_verification_contract_file` 填充默认值（#4049 另一建议）
- 当前在零元数据场景根本不需要 contract 完整（`has_any_verification_metadata=0` → 不阻断，只写 stub 记录来源）；填充假默认值会制造第二套语义与伪证据。否决。

### Option C: 判定为「已被覆盖」，按簇 dropped，平台留痕 + 关单
- 有具体覆盖者（#3210 / 两个已合并 commit）与当前源码双重证据；不写实现、不动门禁；符合 B1 skill「dropped 举证责任」与 `.freely/goal-arch-debt.md:1655`「判定不占独立 PR」。采纳。

## Decision: Option C（dropped）

- 理由：覆盖证据完整且可逐字核查；继续实现会产生重复修复并可能削弱既有 fail-closed 门禁。

## 覆盖证据（core）

| 证据 | 位置 | 原文/事实 |
|---|---|---|
| 同根因覆盖 issue | `docs/B1-docs/raw-20260621T090002Z/issue.md`（#3210, absorbed/closed） | 「所有 a2a-exit 委派的 worker 全部被 verification_blocked 拦截，无一启动。A2A task 累积在 submitted 状态，跨 session 变成僵尸」 |
| 覆盖 merge | `0cb64a54c`（2026-06-21）→ `7fd1c9f47` | rebind 路径与 launch 路径对齐：不完整 metadata 不阻断 |
| 覆盖 hotfix | `e57ff1880`（2026-05-03）→ `dc05ec9da` | 100% launch failure 根因修复：warn + continue 替代 return 1 |
| 当前 launch 路径 | `runtime/freely:13458-13472` | `has_any_verification_metadata=1` 且缺字段 → log_warn + chat guidance +「Continue with launch」 |
| 当前 rebind 路径 | `runtime/freely:11494-11509` | 同上 +「Full 12-field verification ... at merge gate for test-pre-merge family」 |
| 保留的 fail-closed | `runtime/freely:18502-18508` + `test-freely-manager-runtime-recovery-blocks-without-verification-contract` | 只有恢复路径在**完全没有 launchable contract** 时写 blocked——这是刻意设计，不是本簇 bug |

## 重复副本判定

- `raw-20260717T103026Z`（#3973）：同一轮次（round 040）首次发现，正文与 #3977 同根因同症状，无独立诉求；`.freely/goal-arch-debt.md:23,1864` 已明确「#3973→3977（重复）」。按重复副本关闭，不单独修复、不单独占轮次。

## Candidate

- 无 candidate（dropped 在 B1 §0 终止，不 promote，不建 milestone）。

## 结论留痕

- 本判定以 `freely comment --issue raw-{key} --file ...` 写入双平台；平台若已 closed 则以本地判定文档 + `.freely/goal-arch-debt.md` / `.workbuddy/memory/` 留痕为准。
