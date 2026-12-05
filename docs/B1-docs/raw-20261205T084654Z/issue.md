---
schema_version: '1'
local_id: raw-20261205T084654Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T084654Z-A
platform_ids:
  gitee:
    issue_id: IL0NEM
    url: https://gitee.com/zhaoquan/freely/issues/IL0NEM
    synced_at: ''
  github:
    issue_id: '4843'
    url: https://github.com/chatterzhao/freely/issues/4843
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/issues/I-20261205T084654Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-05T08:46:54Z'
updated_at: '2026-12-05T10:33:10Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T084654Z-A
source_candidate: docs/B1-docs/raw-20261205T084654Z/candidates.md#C-20261205T084654Z-A
completed_at: '2026-12-05T10:12:34Z'
closeout_note: wt-create doing 标签认领实现完成（AT-001 4/4 GREEN，真实双向验证通过）
severity: P2
---

# feat: wt-create doing 标签认领，抢占防重复

workflow_kind: feature

## feat: wt-create doing 标签认领，抢占防重复

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T084654Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-05T08:46:54Z |
| updated | 2026-12-05T08:46:54Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T084654Z`。实现前请用 `wt-create --raw-key 20261205T084654Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景 / 问题

多个设备 / 多个会话（多 AI 实例）并行工作时，会**同时抢做同一个 issue**，导致重复劳动、互相覆盖、浪费算力与 token。当前 `wt-create` 在创建工位前**不检查任务是否已被他人认领**，谁先跑谁建工位，第二个照建不误。

需要一套**平台可见、跨设备/跨会话**的认领机制：开工前先"占坑"，占不到就换任务。

## 期望（设计）

**用平台 issue 的 `doing` 标签做认领标识，内建于 `wt-create` 第一步（建工位之前）：**

1. `wt-create` 在**创建工位之前**，对 raw issue 在各配置平台上检查 `doing` 标签。
2. **任一平台已有 `doing`** → 认领失败：**不建工位**，打印**AI 可读**的失败提示（见下），退出非 0。
3. **所有平台都无 `doing`** → 给各平台 issue 打上 `doing` 标签，**继续**正常建工位。
4. 认领是**幂等**的：同一会话重跑（resume）不应因自己打的 `doing` 而失败。
5. 任务结束/放弃时**摘掉 `doing`**（`wt-close`/`dropped` 收口时释放），供下一个人认领。

### 认领失败提示（AI 会读，务必写清）

失败时要打印一段**明确、可被 AI 直接遵循**的提示，至少包含：
- 这个任务**已被他人认领（doing）**，请你**去找其他任务**做，不要在本任务上建工位/改代码；
- 额外提醒：**与这个被占任务有依赖关系或紧密联系的任务，也建议不要认领**（避免和对方冲突/返工）；
- 说明如何查看/释放（可选：`doing` 标签由持有者在其收口时释放）。

## 唯一改动范围

1. `docs/system/workspace/scripts/sync/platform-adapter.py`：
   - GitHub / Gitee handler 各新增"给已存在 issue 增/删标签"的能力（读 `fetch_issue` 已返回 labels；新增 `add_issue_label` / `remove_issue_label`；GitHub 用 REST `POST/DELETE /repos/{owner}/{repo}/issues/{n}/labels`，Gitee 用 v5 对应 label API）。
   - 新增 CLI 子命令 `claim-doing <raw_key>`：遍历配置平台→按 raw-key 找到 issue→读标签→**任一有 doing 则返回 claimed**（不写）；**全部无 doing 则对每个平台打 doing**，返回 acquired。幂等。
   - 新增 `release-doing <raw_key>`：遍历平台摘掉 `doing`（收口时用）。
2. `docs/system/workspace/scripts/worktree/wt-create`：在**建工位之前**调用 `claim-doing`；claimed → 打印 AI 可读提示、退出非 0；acquired → 继续。
3. 新增 AT `docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py`：覆盖"有 doing→拒绝、无 doing→打标并放行、幂等、release 释放、任一平台有 doing 即拒绝"，并纳入 `bin/test-all`。
4. `docs/system/workspace/commands.md` / 相关 skill 同步（若 wt-create 行为在文档里有描述）。

## 不退化边界

- 不改 `wt-create` 现有的参数/幂等 resume/恢复语义；认领检查只加在"全新创建"路径，resume/恢复不重复认领（幂等放行）。
- 不改 raw 生命周期三态（proposed/absorbed/dropped）；`doing` 只是平台标签，不是新真源。
- 认领检查读失败（平台不可达）→ 记 sync-debt、**不阻塞**（与现有"不可读平台是债不是事实"一致）。
- 不自动改 issue 正文/标题；只操作 `doing` 标签。

## 验收

- 无 `doing` 的 issue：`wt-create` 会打上 `doing` 并正常建工位。
- 已有 `doing`（模拟他人认领）的 issue：`wt-create` **拒绝**、不建工位、打印含"已被他人认领、请找其他任务、注意依赖/紧密关系任务也别抢"的可读提示。
- 同会话重跑：不因自己已打的 `doing` 失败（幂等）。
- `release-doing`/`wt-close` 能摘除 `doing`。
- 基线（develop）红：当前无 claim 能力。

## 备注

- 触发场景：多设备/多会话并行做 freely 任务时，需避免同一 issue 被重复认领。
- 关联：与"外部 issue 收养"、"wt-close 收口"同属 issue 生命周期，但本条只做**认领占坑**。
