# Tasks: I-20261130T095609Z-A

- [x] B1: 新增 `docs/system/workspace/scripts/runtime/utf8_text_io.py` 与 hostile-locale 单测（9/9 GREEN，PYTHONUTF8=1 与 host GBK 双模式）。
- [x] B2: 新增 `docs/system/workspace/scripts/runtime/utf8-env.sh`，接入 `bin/freely`、`bin/freely-package`、`bin/issue-sync`、`bin/gitee-issue`、`bin/raw-issue-pull`、`pr-create-guarded`。
- [x] B3: 迁移 P0 文本边界：platform-adapter（36 处 subprocess → run_text + configure_stdio）、gitee-issue（run_text + configure_stdio）、pr_body（run_text + configure_stdio）；issue_create_contract 原本已显式 UTF-8；runtime 内联 Python 由入口 PYTHONUTF8=1 覆盖。
- [x] B4: 迁移 P1 调用方：`worktree_seed.py` manifest 读取改 strict UTF-8（含单文件复制场景的 fallback）；package-seed-parity 经同一 seeder 生效。
- [x] B5: hostile-locale 矩阵（Windows GBK + LC_ALL=C）与 seed 回归 18/18 通过；POSIX macOS/Linux 本机不可执行，留给 CI/换机复测（AT-006 partial）。
- [ ] B6: test-pre-merge 全绿，执行 pr-create/review/merge/wt-close。当前阻塞：AT-006 POSIX pending、AT-007 完整 activate 依赖 raw-20261130T150738Z。

## 附带修复（同分支验证时发现）

- `bin/freely-package`：allowlist 循环剥离 CRLF（Windows checkout 下 allowlist 为 CRLF，导致全部路径判缺失）。
- `bin/freely-package`：containment 预创建输出父目录，避免 `cd` 失败时把路径塌缩成 `/<basename>`。
- `run-utf8-regression.sh`：Windows bootstrap 测试文件在合并前不存在时跳过（跨分支 tolerance）。
