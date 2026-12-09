# PRD: pr-create 按 raw key 检测已存在 PR 并阻塞引导

## Goal
在 `freely pr-create-guarded`（经 `platform-adapter.guarded_pr_update`）push 分支之前，按 raw key 做跨平台、全状态的 PR 可见性检查，阻止同一 raw 因不同 slug 重复实现而出现互不可见的重复 PR；并对同名分叉给出「他人正在实现」的处置引导。

## 实现方案
1. **检查A（push 前，核心）**
   - 从当前分支名提取 `raw-<key>`（`[0-9]{8}T[0-9]{6}Z`）。
   - `find_prs_by_raw_key(raw_key, platforms)`：对每个平台调 `handler.list_prs(state="all")`，保留 head ref 含 `raw-<key>` 的 PR（number/state/head_ref/head_sha/url/merged）。
   - 平台读取失败 → 该平台 `ok=False`，整体 fail-closed 为 unknown/debt，绝不当作「无 PR」。
   - 汇总后交给纯函数 `assess_existing_prs` 判定：
     - 无匹配 → `decision=proceed`（现有流程不变）。
     - 全部匹配 `mine`（`is_ancestor(head_sha, local_head)` 真）→ `proceed`（append）。
     - 存在 `others`（非祖先）→ `decision=block`，返回 `render_existing_pr_guidance` 文本，绝不 push/建 PR。
2. **检查B（diverged 增强）**
   - 在 `plan_platform_updates` 判 `diverged` → fail_closed 时，若检查A已发现同 key 他人 PR，recovery 用 `render_existing_pr_guidance`（同一套引导），而非通用 `BRANCH_SYNC_RECOVERY`。
3. **衔接**：`pr_lifecycle.classify_branch` 保持不变；`wt-adopt-pr` 的 raw-key 判重为既有先例，本实现只在 pr-create 侧新增「阻止创建」层，不改收养逻辑。

## Dev-Loop Handoff
- 纯函数放 `pr_lifecycle.py`（无 I/O，便于单测）；handler 方法 + 模块函数 + 接线放 `platform-adapter.py`。
- 单测文件：`docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py`。
- RED：纯函数尚不存在 → ImportError/AttributeError。GREEN：实现后测试通过。
- 不修改 `pr-create-guarded` shell 的行为契约（仍调用 `guarded-pr-update`，返回非 0 时打印结果并以非 0 退出）。
