# Tasks: I-20261130T095609Z-A

- [x] B1: 新增 `docs/system/workspace/scripts/runtime/utf8_text_io.py` 与 hostile-locale 单测（9/9 GREEN，PYTHONUTF8=1 与 host GBK 双模式）。
- [x] B2: 新增 `docs/system/workspace/scripts/runtime/utf8-env.sh`，接入 `bin/freely`、`bin/freely-package`、`bin/issue-sync`、`bin/gitee-issue`、`bin/raw-issue-pull`、`pr-create-guarded`。
- [x] B3: 迁移 P0 文本边界：platform-adapter（36 处 subprocess → run_text + configure_stdio）、gitee-issue（run_text + configure_stdio）、pr_body（run_text + configure_stdio）；issue_create_contract 原本已显式 UTF-8；runtime 内联 Python 由入口 PYTHONUTF8=1 覆盖。
- [x] B4: 迁移 P1 调用方：`worktree_seed.py` manifest 读取改 strict UTF-8（含单文件复制场景的 fallback）；package-seed-parity 经同一 seeder 生效。
- [x] B5: hostile-locale 矩阵（Windows GBK + LC_ALL=C）与 seed 回归 18/18 通过。
- [x] B6: POSIX 车道落地——WSL Ubuntu 22.04 LC_ALL=C 复跑 18/18；修复 stdio 测试用 argv 传非 ASCII 源码的跨平台缺陷（改 stdin）。
- [x] B7: IBM 收口物料对齐（candidate milestone bullet、milestone committed/completed 队列、issue strict frontmatter、review artifact、Real-Environment pass）。
- [x] B8: 测试工位 `bin/test-all --ci` 对照 develop 基线：失败集 35=35，0 新增（WinError 193/rc=127 等 Windows 环境项）；并修复 `run_text` 对无 `args`/`stderr` 测试替身的不兼容。

后续受门禁保护的收口切片（按 pipeline 顺序执行）：
1. `test-pre-merge` 工位跑 `test-gate run --command "bin/test-all --ci"` → GREEN
2. `pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded`
3. `wt-close` → 打包安装核对；bootstrap/activate 复测归 raw-20261130T073134Z

## 附带修复（同分支验证时发现）

- `bin/freely-package`：allowlist 循环剥离 CRLF（Windows checkout 下 allowlist 为 CRLF，导致全部路径判缺失）。
- `bin/freely-package`：containment 预创建输出父目录，避免 `cd` 失败时把路径塌缩成 `/<basename>`。
- `run-utf8-regression.sh`：Windows bootstrap 测试文件在合并前不存在时跳过（跨分支 tolerance）。
- `test-utf8-text-io.py`：stdio 用例改从 stdin 喂脚本，避免 POSIX C locale 下 argv 编码失败。
- `governance-merge-gate`：git 输出按 UTF-8 显式解码（GBK 下 `UnicodeDecodeError` 崩溃），并接入 `configure_stdio()` 修复警告中的 `→` 乱码。
- `runtime/freely abs_path_or_fail`：接受 `D:/`、`D:\` 盘符绝对路径；否则 Windows 下 merge hook 的 `project_root` 原生路径被拒绝（AT-008，与 bootstrap raw-20261130T073134Z 同一契约）。
