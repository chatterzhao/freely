# PRD: wt-create doing 标签认领（跨设备/跨会话抢先占坑）

- issue_id: I-20261205T084654Z-A
- source_raw: raw-20261205T084654Z
- workflow_kind: feature
- milestone: M-20261205T084654Z-A
- story: git-worktree/wt-create（复用既有 story）

## 目标

让多设备 / 多会话并行时不会重复抢做同一个 raw：`wt-create` 在**建工位之前**用平台 issue 的 `doing` 标签做"占坑"认领。抢到才建工位；抢不到就打印 **AI 可读**提示并退出，引导 AI 换任务、并避开与被占任务有依赖/紧密联系的任务。

## 唯一改动范围

- `docs/system/workspace/scripts/sync/platform-adapter.py`：`PlatformHandler.add_label/remove_label`（GitHub REST + Gitee `gitee-issue.py` CLI）；模块级 `claim_doing`/`release_doing`；CLI `claim-doing`/`release-doing`。
- `docs/system/workspace/scripts/worktree/wt-create`：全新创建路径在建工位前调用 `claim-doing`；claimed → 打印提示并退出非 0。
- `docs/system/workspace/scripts/worktree/wt-close`：三处平台关闭成功点调用 `_release_doing_readonly` 释放标签。
- `docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py` + `bin/test-all` CORE/CI_CORE 登记。

## 不退化边界

- 不改 `wt-create` 参数 / 幂等 resume / 恢复语义；认领检查**只加在全新创建路径**（`using_new=1 && resume_mode=0`），resume/恢复不重复认领。
- 不改 raw 生命周期三态；`doing` 只是平台标签，不是新真源、不是新状态机。
- 认领读失败（平台不可达/无副本）→ 记 degraded / sync-debt、**不阻塞**建工位（与既有"不可读是债不是事实"一致）。
- 不自动改 issue 正文/标题；只操作 `doing` 标签。
- 不改 `create_issue` 既有 `labels` 行为。

## 功能需求

- FR-1：`claim_doing` 解析每平台 issue → 读标签；**任一平台已有 `doing`** → 返回 `claimed=True, holders=[...]` 且**不写任何平台**。
- FR-2：全无 `doing` → 每平台 `add_label(doing)`；全部成功 → `acquired=True`。
- FR-3：`release_doing` 各平台 `remove_label(doing)`；幂等（无该标签时 `already=True`）。
- FR-4：`wt-create` 全新创建前调用；claimed → 打印含"任务已被他人认领、去找其他任务、有依赖/紧密关系的任务也别抢"的可读提示，退出 1，**不建工位**。
- FR-5：`wt-close` 正常 / already-closed / dropped 三处关闭成功点释放 `doing`，断言失败不阻塞收口。

## 验收

- AT-001（unit，4 项）RED→GREEN：无 doing→acquire 两端、任一 doing→拒绝且不写、release 摘除、读失败不认领。
- 真实平台验证（Gitee IL0NEM / GitHub #4843）：首次 `claim-doing` 两端 acquired；二次返回 claimed + holders=[gitee,github]；`release-doing` 两端清空。
- `bin/test-all` CORE+CI_CORE 已登记；不做回归退化。
