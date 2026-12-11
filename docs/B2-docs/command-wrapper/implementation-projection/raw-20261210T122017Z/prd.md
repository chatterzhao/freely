# PRD — freely issue-index 子命令接线

## Goal

让 `AGENTS.md`「常用工具路径」声明的 `freely issue-index` 真正可执行，消除「按文档操作立即 unknown command」的 dogfood 踩坑，并保证索引落在当前项目根（而非错误目录）。

## 实现方案

1. `bin/freely`：在 thin-command 分发块（与 `issue-adopt`/`credentials-setup`/`wt-adopt-pr` 同区）新增：
   ```
   if [[ "${1:-}" == "issue-index" ]]; then
     shift
     exec "$ROOT_DIR/bin/issue-index" "$@"
   fi
   ```
   放在最终 `exec bash "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely" "$@"` 之前。
2. `bin/issue-index`：把 `exec bash "$ROOT_DIR/docs/system/workspace/scripts/lifecycle/issue-index" "$@"` 改为 `exec bash "$ROOT_DIR/docs/system/workspace/scripts/lifecycle/issue-index" --project "$ROOT_DIR" "$@"`（lifecycle 脚本 `case "$1")` 已接受 `--project`）。
3. 新增 `docs/system/workspace/scripts/tests/test-issue-index-dispatch.py`：
   - S1/S2 静态断言两处入口接线存在；
   - E1/E2 端到端执行 `freely issue-index`，断言退出码 0、无 `unknown command`；
   - 支持 `--project <path>`，同一脚本可对未修基线跑出 RED、对修复树跑出 GREEN。

## Dev-Loop Handoff

- 严格 TDD：先对未修基线跑测试确认 RED（0 ok / 4 failed），再应用入口改动，再跑 GREEN（4 ok / 0 failed）。
- 不触碰 `docs/system/workspace/scripts/lifecycle/issue-index` 索引逻辑，不在 runtime 巨石 case 分发表加分支，不顺带修其它无路由 bin 脚本。
- 完成后在 test-pre-merge 工位同步 dev 提交、重跑测试与 check-bin-projection，再走 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。
