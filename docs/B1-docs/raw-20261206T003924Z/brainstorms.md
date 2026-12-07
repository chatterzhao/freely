---
b1_id: B1-20261206T003924Z
phase_state: completed
source_raw: raw-20261206T003924Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL0Q90
produced_candidate: C-20261206T003924Z-A
created_at: 2026-12-06
---

# B1_IBM: wt-create doing 认领失败静默退出（rc=3 / rc=1）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名: `wt-create` / `worktree` / 工位 → `docs/system/workspace/scripts/worktree/wt-create`（认领段 L414–441）、`bin/worktree-common.sh`
  - 认领名: `claim-doing` / `doing` / `release-doing` → `docs/system/workspace/scripts/sync/platform-adapter.py`（`claim_doing` L1074、`release_doing` L1125、CLI L2266–2273）、`docs/system/workspace/scripts/worktree/wt-close`
  - 流程名: `wt-create` / doing / 认领 → `docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md`、`docs/system/workspace/commands.md`、`docs/milestones.md`（M-20261205T084654Z-A）
  - 历史证据: `raw-20261205T084654Z`（doing 认领 feature）、`raw-20261206T003924Z`（本 issue + 评论）
- 怀疑多份文档: 是——同一认领语义分布在「wt-create shell 门禁」「platform-adapter Python 返回值」「B1/B2 历史文档」「commands.md」四处；其中 `commands.md` 尚未记录 doing 认领步骤（历史局部文档，只作背景）。
- 三类分层表:
  - 当前生效实现: `wt-create` L414–441（rc 处理）、`platform-adapter.py` `claim_doing`（退出码 0/3/1）
  - 历史局部文档: `docs/B1-docs/raw-20261205T084654Z/**`、`docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/**`（只描述“有 doing 拒绝”，未覆盖 rc 传播）
  - 当前权威恢复点: `wt-create` 源码 + `platform-adapter.py` CLI 退出码契约；`docs/CONSTITUTION.md §5`（禁止绕过门禁）
- 矛盾清单:
  - `wt-create` 注释与设计写“读失败(degraded) → 是债不是事实：记警告、不阻塞建工位”，但 `set -e` 下 rc=1 的赋值直接终止脚本 → **注释/意图与实现冲突**。
  - issue 验收第 2 条要求“识别本会话已认领”，但 `doing` 只是无归属的 label，**语义上无法区分 self/other**（评论已确认）；需把验收落为“给出可操作恢复命令”而非伪造识别。
- 二元决策: **继续**——这是 rc 传播与错误分支可达性的实现 bug，不是设计推翻；修复方向为“保留 doing 门禁 + 让 rc=3/rc=1 分支可达 + 提示可操作恢复命令”。

### 外部锚点（引用原文，≥2 类）
- `platform-adapter.py` CLI（L2266–2269）: `raise SystemExit(0 if result.get("acquired") else (3 if result.get("claimed") else 1))`——**0=acquired、3=claimed、1=degraded** 是既有契约，不能被 shell 静默吞掉。
- `wt-create` 注释（L414–419）: “读失败(degraded) → 是债不是事实：记警告、不阻塞建工位”——rc=1 必须走 `else` 分支而不是中止。
- B1 历史（raw-20261205T084654Z §4 不退化边界）: “不改 `wt-create` 既有参数/幂等 resume/恢复语义；认领只加在‘全新创建’路径”。
- 评论（2026-12-06T01:21:18Z）: 给出已验证修复 `_claim_rc=0; _claim_out="$(...)" || _claim_rc=$?`，并指出 `test-wt-create-doing-claim.py` 只测 Python 侧、缺 shell rc 传播覆盖。

### 判定（五选一，附证据）
- **bug**：shell 在 `set -euo pipefail` 下把 `_claim_out="$(...)"` 的 rc 当作赋值语句失败，rc=3 与 rc=1 都在 `if` 之前退出。证据：评论最小复现 `bash -c 'set -euo pipefail; x="$(bash -c "exit 3")"; rc=$?; echo reached'` 无输出、rc=3；现网现象只打印认领检查行后静默 rc=3。

### 与既有断言的冲突
- 无设计冲突。修复只改 rc 捕获与提示文本，不放宽“任一平台有 doing 即拒绝”的门禁；验收第 2 条按评论降级为“给恢复命令”，不引入 `doing/<device>` 新协议（避免偏离极简 label 方案）。

### 影响面
- `docs/system/workspace/scripts/worktree/wt-create`（认领段）
- 新增 shell 级回归测试（真实执行 wt-create 认领路径）
- `docs/system/workspace/commands.md`（wt-create 封装步骤补 doing 认领一行）
- 不触碰 `platform-adapter.py` 的 claim/release 语义、wt-close 释放路径、raw 生命周期三态

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（跨设备/会话认领）的**错误处理缺陷**，不是新能力。
- Q2 职责边界: 认领事实仍由 `platform-adapter.claim_doing` 拥有；`wt-create` 只负责解释 rc 并给出可操作提示。最终判定仍是平台 `doing` label。
- Q3 结构性冲突: 若按字面“识别本会话已认领”实现，需要引入 `doing/<device>` 或认领 comment 作为第二真源 → 与“doing 只是平台标签、不是本地新真源”冲突。故不实现 self/other 识别，改为明确恢复命令。
- Q4 门禁失配: 现有 Python 单测覆盖 claim 逻辑，但门禁维度是“Python 返回值”，漏掉“shell 退出码传播”。本轮补 shell 级测试，测的正是缺失维度；不放宽任何门禁。

## 1. 问题与根因
- **现象**: 首次 `wt-create` 已打 `doing` 后在 scan 阶段被 SIGTERM 中断，重试只输出 `wt-create: 认领检查（平台 doing 标签）...`，随后 rc=3 静默退出，无“已被认领”提示块。
- **根因**: `wt-create` L421–423 用 `_claim_out="$(...)"` 命令替换赋值，再在下一行读 `$?`。`set -e` 下该赋值语句的退出码等于命令替换退出码；`claim-doing` 返回 3（claimed）时赋值本身失败 → 脚本在 `if [[ $_claim_rc -eq 3 ]]` 前退出，提示块不可达。
- **扩展根因**: 同一写法也使 rc=1（平台不可读/degraded）静默中止，`else` 的“记 sync-debt、不阻塞建工位”成为死代码，违反既有设计意图。

## 2. 设计（方案 A：`||` 捕获 rc + 可操作提示）
1. 认领前先 `_claim_rc=0`（满足 `set -u`），把命令替换改为 `_claim_out="$(...)" || _claim_rc=$?`，使失败不触发 `set -e`。
2. rc=3 分支保留拒绝与“换任务/注意依赖”提示，并新增：
   - 明确“doing 标签无法区分自己的中断残留与他人占位”；
   - 给持有者本人恢复命令 `platform-adapter.py release-doing <raw_key>` 与 `freely wt-close --raw-key <raw_key>`；
   - 声明不确定时不要释放他人占位。
3. rc=0 保持不变；else（rc=1/degraded）保持“记 sync-debt、不阻塞”并输出适配器原始信息。
4. 新增 shell 级回归：在临时 git 仓库中真实执行 `wt-create` 的认领段，用桩 `platform-adapter.py` 模拟 rc=3 / rc=1，断言提示块、恢复命令、退出码与“未继续到 base 校验”。

### 备选方案（已否决）
- 只改 rc=3 不改 rc=1：评论指出 rc=1 同样是生产路径，会留下死代码 → 否决。
- 捕获 `$?` 后继续用 rc=3 作为进程退出码：调用方无法区分“静默失败”和“已提示的拒绝”；统一为 rc=1（与 claimed 拒绝一致）更稳定、可断言 → 否决保留 3。
- 引入 `doing/<device>` 归属：可识别 self/other，但新增第二真源与兼容成本，超出本 issue 的“恢复可操作”目标 → 本 issue 不做，留作后续独立 raw。

## 3. 唯一改动范围
1. `docs/system/workspace/scripts/worktree/wt-create`：认领段 rc 捕获、提示块恢复命令。
2. 新增 `docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`（shell 级真实执行），并登记 `bin/test-all`。
3. `docs/system/workspace/commands.md`：wt-create 封装步骤补 doing 认领说明。

## 4. 不退化边界
- 不放宽 doing 门禁：任一平台有 doing 仍拒绝建工位，且不写任何平台。
- 不改 resume/恢复模式：认领检查仍只在 `using_new=1 && resume_mode=0` 时执行。
- 不改 `platform-adapter.claim_doing` / `release_doing` 的返回值契约。
- 不引入 `doing/<device>` 等新标签协议。
- rc=1 仍不阻塞工位创建（修复后真正可达）。

## 5. 验收
- claim-doing rc=3：wt-create 打印含“已被其他会话/设备认领”的提示块与 `release-doing` 恢复命令，退出码稳定为 1，且不进入 base 校验/建工位。
- claim-doing rc=1：wt-create 打印“认领检查未完/记 sync-debt、不阻塞”并继续后续流程（不因 rc=1 静默中止）。
- 回归测试在基线上 RED（现状 rc=3 静默、无提示块），修复后 GREEN。
- 既有 Python claim 单测与相关 wt-create 测试不退化。
