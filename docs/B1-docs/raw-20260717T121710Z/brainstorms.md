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

## 0.2 dropped docs-only closeout lane：门禁失配诊断与能力缺口

> 本节不是新的 drop 判定，而是**本簇收口自身暴露出的流程能力缺口**：
> 11 条 dropped raw 的判定文档要进 develop，却在 pr-merge 副本对账处硬失败。
> 根因是「门禁测的是实现产物，dropped 携带的是判定证据」——B1 Q4 门禁维度失配。

### 0.2.1 失配的准确形态

现有一整套门禁按**实现交付**设计：B2 产物（`pre-tests.md` / I-* issue / `code-reviews/`）、测试执行证据（`test-gate.env`）、五阶段 review 签名、dev↔test 一致性。dropped 的 closeout 变更**天然不含**任何一项，也不该含。这不是"放宽某一条判据"，是维度不同（同 §0.1 Q4 的判断）。

已落地的半步：`phase_gate.py:1-9` 明确 `dropped + docs only -> allow (closeout docs carry judgment evidence)`，`pr-create-guarded:62-65` 的 Step 0b 已改调它。除此之外全部门禁仍按 absorbed 假设。

### 0.2.2 逐门禁现状（源码行号已核对）

| 门禁 | 位置 | 缺失/不满足时行为 | 对 dropped+docs-only 的正确语义 |
|---|---|---|---|
| Step 0b 阶段门 | `pr-create-guarded:62-65` → `phase_gate.py:55-78` | 已放行 dropped+docs-only ✓ | 保留（本条即单源雏形） |
| 副本对账 local 维度 | `raw-reconciliation-gate.py:94-103` | local 无 H1 → `missing_local_title` → exit 1 | closeout 正文是判定证据、不是平台镜像，**跳过 local 维度**；平台间 facts 保持 fail-closed |
| 副本对账 content | `raw_reconciliation.py:192-204` | local 正文≠平台正文 → `content_diverged` | 同上：dropped closeout 正文必然不同于原 issue，属预期而非漂移 |
| 只读对账封装 | `worktree-common.sh:306-348` | 固定 `--require-local`，facts 即 return 1 | 传入 lane 判定，仅 dropped+docs-only 降级 local 维度 |
| 五阶段 review 签名 | `pr-create-guarded:233-288` | DB 可用时 `MISSING:b1` 必 exit 1 | lane 只需 B1 review verdict（判定本身要独立复核），B2/RED/dev/GREEN 自然不存在 |
| pretests 证据 | `pr-create-guarded:314-357` | test 工位缺 `test-gate.env` → exit 1 | lane 无代码可测，**跳过**；保留 `:296-308` tracked 文件守卫 |
| pr-review I-* 发现 | `pr-review-guarded` I-* 段 | 要求 I-* issue / `verification_artifact_dir` | lane 跳过 I-*；review 只审 L0 + 判定证据 + 白名单路径 |
| wt-close 阶段门 | `wt-close:610-635` | 只认 `completed`/`absorbed`，dropped → exit 1 | 加 `dropped` 为合法终态 |
| wt-close 测试工位 | `wt-close:650-661` | 无 test 工位 → exit 1 | lane 跳过（无测试可跑） |
| wt-close dev↔test | `worktree-common.sh:212-222` | 工位缺失即 return 0 | 已天然跳过 ✓ |
| merge 侧 dropped 白名单 | `governance-merge-gate:1067-1079` | 白名单仅 2 项 | 与 `phase_gate.py:27-33` 的 5 项**已漂移**，须单源化 |

### 0.2.3 白名单：内容一致，但保障是悬空的

- `phase_gate.py:27-33`：`docs/B1-docs/`、`docs/B2-docs/`、`docs/milestones.md`、`AGENTS.md`、`docs/system/workspace/agents/`
- `governance-merge-gate:1067-1074`：同样 5 项（`1070` 两前缀 + `1071-1073` 三条追加）——**当前内容一致，不存在事实漂移**。
- 但 `phase_gate.py:24-26` 的注释声明 "t-phase-gate-01.sh fails if the two drift"，而 `docs/system/workspace/scripts/tests/` 下**并不存在 `t-phase-gate-01.sh`**（实测 `ls` 只有 `test-pr-create-dropped-closeout.py`、`test-raw-reconciliation.py`、`test-wt-close-dropped-closeout.py`）。
- 结论：两处 tuple 靠人工同步，注释承诺的自动漂移防护是**悬空引用**。后续任何一侧新增前缀都不会被发现。

### 0.2.4 自举悖论（本簇自身即第一个受害者）

lane 的修复本身要改 `docs/system/workspace/scripts/`，而 `phase_gate.py:64-72` 规定 dropped 不得携带 governance docs 之外的任何文件。于是：

- 若本工位只带判定文档 → 卡在副本对账（未修）。
- 若本工位同时带 lane 代码 → 卡在 `phase_gate.py:66-72`（dropped 携代码）。

三种解法与取舍：

| 解法 | 做法 | 代价 |
|---|---|---|
| A 前置 lane PR | lane 能力先以**独立工位**（absorbed）合入 develop，本工位 rebase 后走通 | 干净，但需多一个工位 |
| B 扩白名单 | 把门禁脚本纳入 dropped 白名单 | **否决**：等于给 dropped 开后门，任何 dropped 都能改门禁 |
| C 手工强推 | `wt-close --force` 抹除 | **否决**：develop 不留判定证据，与本簇初衷相反 |

结论：**A 是唯一自洽解**。lane 属于"流程基础设施"，其诉求不是 #3977 的诉求，不能借用 dropped 通道；而判定文档的通道又依赖 lane 先存在。顺序不可颠倒。

### 0.2.5 lane 判据应长什么样（供实现参照）

单一真源放在 lifecycle 层，输出三态：

```
classify(phase_state, changed_paths) -> "absorbed" | "dropped-docs-only" | "deny"
  absorbed                          -> allow
  dropped & 变更全在白名单           -> dropped-docs-only
  dropped & 任一非白名单路径         -> deny（附越界文件清单）
  其他                              -> deny
```

四条判据边界（缺一即回归）：

1. **只读门禁保持 write-free**：`raw-reconciliation-gate.py` / `pretests-retirement-gate` / `governance-merge-gate` 只判定，不建工位、不写平台。
2. **lane 不等于免检**：B1 review verdict 仍是硬要求，判定证据必须被独立复核。
3. **平台间 facts 不降级**：lane 只豁免 local↔platform 比较，`missing_replica` / `non_canonical_title` / 平台间 `content_diverged` 照旧阻断。
4. **不得用于 absorbed**：absorbed 分支仍走完整实现类门禁。

### 0.2.6 验收判据

- RED：删除 test 工位、置 `phase_state=dropped` 后跑 `wt-close`，当前 exit 1；目标为放行且不产生测试证据。
- GREEN：`dropped + 仅 docs/B1-docs/` → `pr-create` / `pr-review` / `pr-merge` / `wt-close` 四步全通；`dropped + 一个 scripts 文件` → Step 0b 仍 deny。
- GREEN：`absorbed` 分支行为零变化（回归）。
- GREEN：白名单单源化后，两处判据对同一份变更给出相同结论。

### 0.2.7 落地结果（A 方案已合入 develop）

能力缺口已按 0.2.4 的 A 方案前置落地，本工位因此不再是「无路可走」而是 lane 的第一个真实使用者。

- 承载工位：`raw-20261129T064402Z`（candidate `C-20261129T064402Z-A` → `I-20261129T064402Z-A` → milestone `M-20261129T064402Z-A`），PR #4770 / Gitee #168，已合入 develop `5319ca614`。
- 判据单一真源：`docs/system/workspace/scripts/lifecycle/dropped_lane.py` 的 `GOVERNANCE_DOC_PREFIXES` + `classify(phase, changed_paths) -> (lane, message)`，三态 `absorbed` / `dropped-docs-only` / `deny`——与 0.2.5 的签名逐字一致。
- 消费方：`phase_gate.py`（改为消费并重新导出，保留 `read_phase` / `code_paths_among` 兼容别名）、`raw-reconciliation-gate.py`（新增 `--dropped-docs-only`，只在 receipt 记 `lane` / `local_checks=skipped`）、`pr-create-guarded`（Step 0b/0c/2c2/2d）、`pr-review-guarded`（lane 时 verification 目录改为 B1 `code-reviews/`）、`pr-merge-guarded`（review 文件搜索加入 `docs/B1-docs`）、`wt-close`（`dropped` 入相位白名单，跳过 test 工位与 pretests-retirement）。
- 注入点收敛：lane flag 只在 `worktree-common.sh` 一处注入（`freely_wt_raw_closeout_lane` 判据只看相位、不看 `git diff`，合并后 `develop...HEAD` 为空时仍生效），三个对账调用点零改动。
- 与 0.2.3「单源化」的差异（按实际取舍记录）：`governance-merge-gate` 的 dropped 白名单**未改成导入**，仍是字面量；单源由 `tests/unit/t-phase-gate-01.sh` 的集合等价断言保证——它解析 merge gate 的 `p.startswith(...)` 字面量集合与 `dropped_lane.GOVERNANCE_DOC_PREFIXES` 比对，漂移即红。理由：merge gate 是审计侧旁路，导入会引入运行时耦合，而断言已能达到「不同步就不通过」的同等强度。
- 验证：47 项断言全绿（11 + 4 + 8 + 10 + 7 + 7）+ e2e 5 ok（`lane=dropped-docs-only local_checks=skipped`），`absorbed` 路径零回归，`wt-close --force` 路径零改动。
- 残余风险（本工位亲历，需后续单独解决）：owner lane 下 `pr-review-guarded` 恒走 manual 回退，而每调用一次都会消耗一次 ACP 轮次预算（`.freely/run/review-session.env` 的 `ROUND`），第 4 次即升级为「超过 3 轮」硬阻断，且无封装命令可解——manual 模式的 verdict 只从文档读，轮次预算对它没有意义。dropped closeout 在本环境必然走 manual，故该缺陷会让每个 dropped 工位在收口处复现一次。处置方式：删除本地未跟踪的会话状态后继续（不触碰任何已合入证据），并另立 raw issue 修正「manual 不消耗轮次」。

## 结论留痕

- 本判定以 `freely comment --issue raw-{key} --file ...` 写入双平台；平台若已 closed 则以本地判定文档 + `.freely/goal-arch-debt.md` / `.workbuddy/memory/` 留痕为准。
