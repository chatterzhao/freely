---
schema_version: '1'
local_id: raw-20261206T015117Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T103836Z-A
platform_ids:
  gitee:
    issue_id: IL0QD4
    url: https://gitee.com/zhaoquan/freely/issues/IL0QD4
    synced_at: ''
  github:
    issue_id: '4856'
    url: https://github.com/chatterzhao/freely/issues/4856
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:51:34Z'
  gitee: '2026-12-08T04:45:56Z'
hash: ''
created_at: '2026-12-06T01:51:17Z'
updated_at: '2026-12-08T04:51:34Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T103836Z-A
source_candidate: ''
completed_at: '2026-12-08T04:45:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-create 部分失败重跑时正确处理 doing（失败清理 + 自身残留自恢复）

## fix: wt-create 部分失败重跑时正确处理 doing（失败清理 + 自身残留自恢复）

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T015117Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-06T01:51:17Z |
| updated | 2026-12-06T01:51:17Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T015117Z`。实现前请用 `wt-create --raw-key 20261206T015117Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象 / 触发场景

`wt-create` 开工前用平台 `doing` 标签做跨设备/跨会话认领（raw-20261205T084654Z）。但"部分失败需重跑"的场景处理不当：

- 场景：`wt-create` 已在任一平台（甚至已在所有平台）成功打上 `doing`，随后 wt-create 的**后续步骤**（replica 校验、建 dev/test 工位、pull raw、issue-sync create、test 工位初始化等）失败，需要重新执行 `wt-create`。
- 现象：重跑时 `claim-doing` 看到 `doing` 已存在 → 判定"已被他人认领" → 拒绝建工位；而该 `doing` 其实是**自己上一次失败**打上的 → 持有者本人无法安全重跑（再叠加 IL0Q90 的 `set -e` 静默退出，连"已被认领"提示都没有）。
- 本质：认领缺少"失败清理兜底"与"自身残留识别"；平台 `doing` 与本地状态未收敛一致。

## 目标

让 wt-create 在"自己已成功打 doing 但后续失败需重跑"时能正确处理 doing：

1. **失败即清理**：自己成功打上的 doing，wt-create 过程中任何失败都应（尽力）从平台移除，并本地记录失败。
2. **可自恢复**：清理失败 / 进程被硬杀残留的"自身"doing，重跑时能被识别为自身遗留并接管，而不是被误挡。
3. **绝不误伤**：只移除/接管本机自身打上的 doing，绝不摘除或覆盖他人/其它设备的 doing。
4. **幂等 + 性能**：正常路径不新增平台往返；清理只在失败路径发生；自恢复判定为本地廉价操作。

## 设计

### A. 本地"认领归属记录"（不是失败日志）
- 路径：机器级 `~/.freely/state/claims/<project_id>/<raw>.json`；`project_id = hash(git rev-parse --git-common-dir)`（同一仓库所有工位共享、跨项目隔离）。
- 字段：`raw_key, project_id, claim_id(uuid), pid, host, started_at, updated_at, phase(claiming|claimed|released|cleanup_failed), platforms_stamped[]`。
- 只在"本机自己打过 doing"时有意义，是判断"能否接管"的唯一本地依据。

### B. 写 / 清时机（崩溃安全）
- claim-doing 之前先原子落盘 `phase=claiming`（tmp+rename）。
- claim 返回 acquired → `phase=claimed`、`platforms_stamped=实际打上的平台`。
- wt-create 完全成功 → 删除归属记录（doing 有意保留，进入开发）。
- 任何非零退出（错误/中断）且 `phase=claimed` → 进入失败清理。

### C. 失败清理（EXIT trap 集中化）
顺序：① 先在 `platforms_stamped` 上摘 doing（先释放跨设备可见的资源）→ ② 回滚半建 worktree/branch（收拢现有散落的 `worktree remove`/`branch -D`）→ ③ 更新归属记录 + 追加失败收据 + 复位 `scan_state`。
- 清理成功 → `phase=released`（立即失去"我的"身份，以后绝不会再误摘别人的）。
- 清理部分/全失败 → `phase=cleanup_failed`（doing 仍在，留作下次接管依据）。

### D. 自恢复（重跑时识别自身残留）
claim 被挡（rc=3）时读本机归属记录：
- 无记录 → 别人的 → 挡住（给 `release-doing` 提示）。
- 有记录 且 `pid` 已死（复用 `freely_lock.process_alive`）或超 TTL → 自身残留 → 接管（补齐缺失平台 + 刷新记录）。
- 有记录 且 `pid` 存活且非本进程 → 本机另一活会话 → 挡。

### E. 绝不误伤（"移除后被别人领走"的处理）
- `doing` 标签本身就是锁：我持有期间别人抢不到，所以"移除自己打的 doing"是安全的。
- 危险的是"事后误摘别人的"：靠 ①一旦 `released` 就不再当自己是 owner；②重跑先验 `pid`/TTL 归属，杜绝无脑摘。
- 严格版（可选）：claim 时写 `claim_id` 注释/次级标签，摘前比对 id，仅匹配才摘。

### F. 性能
- 正常路径（无 doing）：额外成本仅本地写一个 json（µs 级），不增加平台往返。
- 失败清理的 `remove_label` 只在失败路径发生。
- 重跑自恢复判定为本地 `pid`/TTL 检查（`ps -p` 毫秒级），可先读本地记录短路，避免多余平台读；`claim-doing` 的逐平台 `fetch_issue`/`add_label` 目前串行（sum 延迟），可改线程池并行（≈max 延迟）；避免对已存在 `doing` 标签重复 ensure-create。

## 影响 / 兼容
- 前置依赖：先修 IL0Q90（`set -e` 吞 rc）——否则 `_doing_owned` 设不上，清理/自恢复分支不可达。
- 兼容线上已存在的裸 `doing` 标签（当作"未知持有者"→挡 + 提示 `release-doing`）。
- 复用现有 `resume_mode`（dev 分支在但工位不全→resume 补建；test 分支无 dev→拒绝；齐全→no-op），不重复造轮子。

## 验收标准
1. 自己打 doing 后 wt-create 任一后续步骤失败：平台 doing 被移除（可见平台），本地记为失败；重跑 wt-create 能干净新建，不再被自身 doing 挡。
2. 摘 doing 失败 / 进程被硬杀：重跑凭本机归属记录（pid 死 / TTL）识别为自身遗留并能接管继续。
3. 他人 / 其它设备持有 doing 时：重跑仍被挡，且不摘除他人 doing。
4. 正常路径（无 doing）行为与现状一致，不新增平台往返；claim 关键路径延迟不劣化（若做并行则更优）。
5. 回归用例覆盖"部分失败→清理→重跑"、"清理失败→重跑接管"、"他人持有→拒绝"，并接入 test-all CORE/CI_CORE。

### comment-20261208T044527Z
- source: system
- event: promote_finalized
- children: ["I-20261206T015117Z-A"]

拆解为以下任务:
1. [I-20261206T015117Z-A](will-be-updated)


## 终态：absorbed into I-20261207T103836Z-A（执行中发现的覆盖证据）

- 覆盖者：`I-20261207T103836Z-A`（`docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md`）。
- 实现证据：develop 提交 `5dc1f8f05 feat(claim): decouple doing status query from claim writes`（merge `9b489edf6`）在 `platform-adapter.py` 引入 `wt-claim-decision` / `doing-status` / `doing-handoff` / `doing-abandon` 与本地认领归属记录；`wt-create` 认领块改为“只读 doing-status → 决策（local_owned→resume 幂等放行 / holder→拒绝 / degraded→不阻塞）”。
- 结论：本 raw 的诉求（认领检查与写入解耦、避免重跑被自身残留挡、同机多 session 归属、交接/放弃）已被 I-20261207T103836Z-A 承接；本工位原拟的 `claim_record.py + EXIT 清理` 方案与其重复，故不再落地，改为 absorbed 收口，避免双实现冲突。
- 后续（可选增强，不在本 raw）：在 upstream 认领生命周期之上补充“失败即释放 doing”的 EXIT 兜底，可作为新 candidate 评估；当前 upstream 已用 resume 语义解决“重跑被挡”的用户问题。
