# PRD: develop 同步幂等与冲突标记 fail-closed

## Goal
消除 pr-create 在 fix 工位改共享 develop ref 造成的假脏，阻止残留冲突标记落盘，阻止同一 raw 分支重复合并进 develop。

## 模块
1. `worktree/pr-create-guarded` Step 1b：checked-out 分支 clean + `git merge --ff-only`；非 checked-out 分支保持 `git update-ref`。fetch 失败/分叉 warning 语义不变。
2. `docs/system/workspace/hooks/`：新增共享冲突标记 guard，pre-commit 与 reference-transaction 均调用；命中 `<<<<<<<`/`=======`/`>>>>>>>` 行首标记即 exit 1（fail-closed，非 WARN）。
3. `worktree/pr-merge-guarded`：merge 前检测 develop 历史是否已有同 raw key 的 merge commit，有则输出幂等退出，不生成新 merge commit。
4. `scripts/tests/test-develop-ref-sync-idempotency.py`：覆盖上述三个改动面。

## 实现顺序
RED（先写测试确认失败）→ 实现三个改动面 → GREEN → test-pre-merge 验证 → PR → merge → wt-close。

## Dev-Loop Handoff
- pre-tests：`verification/pre-tests.md`（AT-001~AT-003）
- tasks：`verification/tasks.md`
- IDN：`code-reviews/implementation-decision-note.md`
- 不做：历史 merge 删除、develop 保护放宽、Step 3 `--no-rebase` 语义改变、Option B 多命令判据模型改造。
