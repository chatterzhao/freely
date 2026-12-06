---
schema_version: '1'
local_id: raw-20261206T064906Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261206T064906Z-A
platform_ids:
  github:
    issue_id: '4860'
    url: https://github.com/chatterzhao/freely/issues/4860
    synced_at: ''
  gitee:
    issue_id: IL0RUG
    url: https://gitee.com/zhaoquan/freely/issues/IL0RUG
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/issues/I-20261206T064906Z-A.md
last_synced_comment_at:
  github: '2026-12-06T07:45:41Z'
  gitee: '2026-12-06T07:45:41Z'
hash: ''
created_at: '2026-12-06T06:49:06Z'
updated_at: '2026-12-06T07:45:50Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261206T064906Z-A
source_candidate: ''
completed_at: '2026-12-06T07:45:41Z'
closeout_note: ''
severity: P1
---

# fix: 吸收未同步缺归属与处置引导（promote-finalize 缺位，content_diverged 不指路）

workflow_kind: fix

## fix: 吸收未同步缺归属与处置引导（promote-finalize 缺位，content_diverged 不指路）

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T064906Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-06T06:49:06Z |
| updated | 2026-12-06T06:49:06Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T064906Z`。实现前请用 `wt-create --raw-key 20261206T064906Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

本次 `raw-20261206T003924Z` 的真实链路，可完整复现：

1. 上游在**无平台凭证**的环境完成吸收：手工编辑 `docs/B1-docs/raw-20261206T003924Z/issue.md`，把 `phase_state: absorbed`、`absorbed_into: I-20261206T003924Z-A`、`completed_at` 写入（对应提交 `bc7265e8a` → `f3de385cf` → `71e137604`），**未执行 `freely issue-sync promote-finalize`**。
2. 结果：本地进入 `absorbed`，但两个平台副本仍停在 `proposed` / `open`——正文表格仍是 `phase_state | proposed`，issue 状态 `open`，也没有关闭评论。
3. 该不一致在中间环节**完全不报错**，直到 `freely pr-create-guarded` 的 Step 0b 对账才暴露：

```
[raw-reconciliation] decision=block ok=False
[raw-reconciliation] local: content_diverged — local canonical content differs from platforms
[PR-CREATE] raw replicas are inconsistent; resolve explicitly, then retry.
```

4. 报错只说「resolve explicitly」，**未提示该检查/执行哪些命令**，也未提示「`phase_state=absorbed` 而平台仍 `open`」这个特征判据。恢复过程需要人工判定方向（推本地 vs 拉平台），并连带排查了 H1 前缀导致投影重复表头、评论标题格式不被识别等问题，最终靠手工执行 `freely issue-sync update` + `freely issue-sync close` 才放行。

## 根因

两个独立缺口，都在「文档/引导」层，均不涉及门禁判定逻辑：

**缺口一：吸收步骤没有归属**

`bin/issue-sync.d/cmd-promote-finalize.sh` 的定位就是 "absorb the raw and close it everywhere"，它一次性完成三件事：本地 `phase_state → absorbed`、推送关闭评论、`cmd_close` 关闭平台 raw 副本。这是唯一正确的单一入口，且幂等。

但它：
- 在 8 个 `SKILL.md` 中**一次都未出现**（全仓库只在 `commands.md:271` 有一行表格）；
- `docs/system/workspace/ibm-framework.md` L209–214 的「issue 生命周期中的 sync 触发点」表**没有「raw 吸收 → 关闭平台副本」这一行**；
- `freely-doc-B1_IBM-execution` 对「吸收」的描述只是要求写 `phase_state: absorbed` + `absorbed_into` 字段。

结果是「手工改 frontmatter 字段」成为事实上的合法吸收路径，绕过 `promote-finalize`，平台副本永久滞后。

**缺口二：`content_diverged` 诊断不指路**

- `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`：`non_canonical_title` 诊断携带 `suggested_command`（L153），而 `content_diverged` **没有**；
- `docs/system/workspace/scripts/worktree/pr-create-guarded:113` 的失败文案只有 `[PR-CREATE] raw replicas are inconsistent; resolve explicitly, then retry.`，不含任何命令。

## 方案 A：补引导（零行为变化，不改判定）

1. `content_diverged` 诊断增加 `suggested_command` 字段，platform scope 与 local scope 分别给出对应命令；输出结构与既有 `non_canonical_title` 保持同构，便于调用方统一渲染。
2. `pr-create-guarded` Step 0b 失败块追加：
   - 该检查/执行的两条命令（`freely issue-sync update <raw_key>`、`freely issue-sync close <raw_key>`）；
   - 特征判据：「若本地 `phase_state=absorbed` 而平台 issue 仍 `open`，说明吸收时未走 `freely issue-sync promote-finalize`」；
   - 指向 `promote-finalize` 作为正向路径。
3. 不改任何 fail-closed 判定：`content_diverged` 仍然阻断，`ok/decision` 计算逻辑不变。

## 方案 B：给吸收步骤指定归属（修根因）

1. `freely-doc-B1_IBM-execution` / `freely-doc-B2_IBM-execution` 把「吸收」写成一个显式可执行步骤：必须运行 `freely issue-sync promote-finalize <raw_id>`；无平台凭证时**不得**只改 frontmatter，须显式记录 sync-debt 并留下待办。
2. 增加可校验判据：吸收完成后 `phase_state=absorbed` 必须伴随平台副本 `closed`；不满足时给出可执行提示（复用方案 A 的文案）。
3. 把该步骤补入两处 canonical 链路图：`freely-workflow-guarded-execution` SKILL（L42 全链路、L344 顺序不可变）与 `docs/system/workspace/commands.md:309`。
4. `ibm-framework.md` 的 sync 触发表补一行：「raw 吸收 | `issue-sync promote-finalize` | B1/B2 吸收收口步骤」。

## 明确不做

- **不新增 `issue-sync reconcile` 之类合并命令**，也不把 `update` + `close` 合成一步：`issue-sync update` 是显式 operator 命令（`cmd-update.sh` 注释：No de-duplication here，caller 的意图就是变更），`close` 有独立终态门与 raw/linked 两条严格校验路径。合并会削弱可诊断性与「单一路径」原则；正确做法是**引导分别调用**。
- **不在 `pr-create-guarded` 内自动修复**：违反 read-only 生命周期门禁不变量（`raw-reconciliation-gate.py` docstring "Read-only lifecycle gate"；`worktree-common.sh:328` 函数名与注释「facts never improve with another attempt，只对 unknown 重试」；`pr-create-guarded:105-111` 注释 "Other facts … are never auto-repaired"），且会在合并决策前关闭平台 issue，语义无法回滚。

## L0.3 举证（本改动涉及引导/契约文本）

1. **当初为什么这样设计**：门禁被刻意设计为只读且事实级 fail-closed——`raw-reconciliation-gate.py` docstring 写 "Read-only lifecycle gate"；`worktree-common.sh` 的 `freely_wt_assert_raw_reconciled_readonly` 注释写 "facts never improve with another attempt"，仅对 `unknown`（传输抖动）重试；`pr-create-guarded:105-111` 注释写 "Other facts (ambiguous / content_diverged / missing) are never auto-repaired"。
2. **现在为什么必须改**：依据同仓库既定约定，`absorbed` 的 raw 其 `platform_state` 应为 `closed`、平台 issue 应已关闭（例：`raw-20261205T084654Z`、`raw-20261204T124211Z` 等均为 `absorbed` + `platform_state: closed`）。当前缺的是「谁在何时执行」的规定与报错时的处置引导，不是判定逻辑本身。
3. **判定**：**实现/文档不达标（补引导与归属）**，非设计错误。门禁判定逻辑一行不改。
4. **强度不降**：仅新增诊断字段与文档步骤。`content_diverged` 继续阻断，`ok/decision` 同输入同输出；无任何 fail-closed 改 fail-open、无 WARN 替代 block。

## 验收标准

1. 构造「本地 absorbed + 平台 open」的副本集，`pr-create-guarded` Step 0b 的失败输出必须包含：`content_diverged`、`suggested_command`、以及明确判据（`phase_state=absorbed` 而平台 `open` ⇒ 吸收未走 `promote-finalize`）。
2. 按更新后的 B1/B2 skill 走完吸收（执行 `promote-finalize`），副本一致，`pr-create-guarded` 一次通过，无需人工判断方向。
3. 回归测试：
   - 断言 `content_diverged` 诊断携带 `suggested_command`；
   - 断言两处 canonical 链路图与 B1/B2 skill 中出现 `promote-finalize`；
   - 断言 `raw-reconciliation-gate` 对同一输入仍输出相同 `ok/decision`（引导字段不参与判定）。
4. `ibm-framework.md` 的 sync 触发表包含「raw 吸收」一行。

## 影响 / 兼容

- 纯增量：新增诊断字段、新增文档步骤、补充报错文案；无 schema 破坏性变更（消费方若未读取 `suggested_command` 不受影响）。
- 不改 `platform-adapter`、不改 `issue-sync` 子命令语义、不改任何门禁判定。

### comment-20261206T074541Z
- source: system
- event: promote_finalized
- children: ["I-20261206T064906Z-A"]

拆解为以下任务:
1. [I-20261206T064906Z-A](will-be-updated)
