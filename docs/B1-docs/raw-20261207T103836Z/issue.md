---
local_id: raw-20261207T103836Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T103836Z-A
platform_ids:
  gitee:
    issue_id: IL13QM
    url: https://gitee.com/zhaoquan/freely/issues/IL13QM
    synced_at: ''
  github:
    issue_id: '4965'
    url: https://github.com/chatterzhao/freely/issues/4965
    synced_at: ''
primary_platform: gitee
source_candidate: docs/B1-docs/raw-20261207T103836Z/candidates.md#C-20261207T103836Z-A
promoted_children:
- I-20261207T103836Z-A
canonical_issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:38:48Z'
  gitee: '2026-12-08T04:38:48Z'
hash: ''
created_at: '2026-12-07T18:38:55+08:00'
updated_at: '2026-12-08T04:38:48Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
severity: P1
completed_at: '2026-12-08T04:40:00Z'
platform_state: closed
---

# fix: doing 认领检查与写入解耦（只读 doing-status + 本地 session 归属）

## 现象

`doing` 认领机制只有两个入口，都是写操作：

- `platform-adapter.py claim-doing <raw_key>`：读平台标签 → 若无人认领则**打 doing 标签**（写）
- `platform-adapter.py release-doing <raw_key>`：**摘 doing 标签**（写）

**没有只读查询**"这个 raw 现在是不是 doing、谁持有"的命令。实际踩坑：想"查一下状态"调用了 `claim-doing`，结果它把 doing 打上了（返回 `acquired: true`），随后 `wt-create` 被"已被他人认领"拦下、工位没建成。一个查询动作产生了副作用。

## 根因

1. **检查与写入耦合**：`claim_doing()` 把"查询平台标签"和"写标签"放同一个函数/CLI，没有独立只读层。任何想检查的地方只能调这个会占坑的命令。
2. **无本地归属记录**：`claim_doing()` 返回 `holders` 只有平台名，不记 device/agent/session。原始设计 raw-20261205T084654Z 明确只做"平台 doing 标签"；003924Z 的 B1 评审**明确裁决**"doing 语义上无法区分 self/other，用可操作恢复命令而非伪造识别"——当时是有意不做本地识别。
3. **无交接/放弃机制**：全仓 grep 确认没有任何"任务交接/转移/主动放弃"命令。`release-doing` 只在 `wt-close`（正常收口）和 wt-create 错误提示文本里出现。多 session / 多 agent harness 协作时，无法把任务从一个 session 转给另一个。
4. **所有检查点被迫用写命令**：`wt-create:426-428` 的"认领检查"就是调 `claim-doing`——名义检查、实际占坑。其他需要判断 doing 的地方（扫描、看板、AI 选任务、诊断）都没有安全入口。

## 边界澄清（重要，避免范围膨胀）

用户明确原则：**线上（跨设备）doing 标签就够了，不加复杂性**。

- **不属于本 raw**：特例手工恢复——"我误标记了自己/中途失败的残留，手工 `release-doing` 再重试"。这是 003924Z 已裁决的既有出口，用现有 API 即可，**不新建 raw、不新建命令**。
- **属于本 raw**：
  1. **只读解耦查询**（诊断/检查不产生副作用）
  2. **本地 session/agent/device 归属**（解决同机多 session/harness 争抢）
  3. **交接/放弃任务命令**（session 间转移认领，不抢）
  4. **所有检查点替换为只读方法**（如 wt-create）

## 期望交付

### 1. 只读解耦查询（核心）
- `platform-adapter.py doing-status <raw_key>`：**只读**返回每平台 doing 状态 + issue id + 本地记录，**零写入**。
- `claim_doing()` 内部复用这个只读层做判断，但查询独立可用。
- `freely doing-status <raw_key>` 封装命令，AI 和人都用它查，不再误用 `claim-doing`。

### 2. 本地归属记录（同机多 session）
- 按 raw-key 在 `.freely/`（gitignored）记：session id、agent/harness、device、时间戳、工位路径。
- `wt-create` 决策链：先只读查平台 doing（跨设备）→ 无 doing 时查本地记录：
  - 本地记录属于当前 session → 幂等放行（resume）
  - 属于别的 session/agent → 拒绝，提示找其他任务或走交接
  - 都无 → 写平台 doing + 本地记录，建工位
- 同一 session 内 subagent 自行调度，不需要本地锁。

### 3. 交接/放弃命令（新增，本次确认要加）
- `freely doing-handoff <raw_key> --to <session|agent>`：把本地归属记录转给目标 session/agent（平台 doing 标签不变——线上仍只知道"有人在做"）。
- `freely doing-abandon <raw_key>`：主动放弃——清本地记录 + 摘平台 doing，任务回到可认领池。
- `wt-close` 正常收口同时清平台 doing + 本地记录。
- 交接/放弃都要写审计记录（谁、何时、从谁到谁），可追溯。

### 4. 替换所有检查点
- `wt-create:426-428` 改用 `doing-status` 做检查，不再调 `claim-doing` 做检查。
- 全仓 grep 所有"判断 doing"的地方（含 skill/commands.md 文档示例）同步替换。
- 新增 CI 防回归断言：禁止在只读检查语境调用 `claim-doing`（fail-closed）。

## 不退化边界

- 线上仍只用 doing 标签，不引入云端新真源（跨设备仍靠平台）。
- 不改 doing 语义、不改 wt-create 参数/resume 语义。
- 读失败仍是 debt 不是事实（不阻塞）。
- 本地记录 + 交接命令是同机协作辅助，不替代平台 doing。

## 验收标准

1. `doing-status <key>` 连续调用 N 次平台状态零变化（真只读）——RED/GREEN 证据。
2. 同机两个不同 session 对同一 raw：第一个成功，第二个被拒（即使平台 doing 因故未生效）。
3. 同一 session 重跑 wt-create：幂等放行。
4. `doing-handoff` 后原 session 不再能认领、新 session 可以；平台 doing 不变。
5. `doing-abandon` / `wt-close` 后平台 doing + 本地记录都清除，任务可再认领。
6. wt-create 检查路径用只读 `doing-status`（代码 + 测试断言）。
7. 全量 `bin/test-all --ci` 绿，证据绑定最终 HEAD。

## 与已有关系

- raw-20261205T084654Z（doing 认领，已合并）：本 raw 补齐其有意未做的本地归属 + 解耦查询，不是推翻。
- raw-20261206T003924Z（claim rc 可达，已合并）：其裁决"特例手工 release"保留不变，本 raw 不重复。
- raw-20261207T095011Z / T100345Z：独立，不阻塞。

### comment-20261208T043847Z
- source: system
- event: promote_finalized
- children: ["I-20261207T103836Z-A"]

拆解为以下任务:
1. [I-20261207T103836Z-A](will-be-updated)
