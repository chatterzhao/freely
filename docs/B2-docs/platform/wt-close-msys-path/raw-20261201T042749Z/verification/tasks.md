# Tasks: I-20261201T042749Z-A

- [x] B1: 预研并物化 candidate C-20261201T042749Z-A（brainstorms + candidates）。
- [x] B2: 物化 I-20261201T042749Z-A、prd.md、pre-tests.md、tasks.md，milestones committed/completed 队列。
- [x] B3: 抽取修复前函数体，记录 AT-001/AT-002 RED（acceptance-1/2.log）。
- [x] B4: 修复 `worktree/wt-close::_fm_get`（stdin + 显式 UTF-8）与 `bin/freely-package`（`_as_native_path` containment）。
- [x] B5: default env（无路径覆盖）真实复跑：AT-001/002 抽取真实脚本函数 RED→GREEN；真实 `freely-package` 接受 MSYS `--output`（acceptance-3 GREEN-1，剩余 abort 属既有 allowlist 缺陷 raw-20261130T150738Z）；wt-close default env 进入前置 closeout 门禁（GREEN-2）。
- [x] B6: IBM 收口物料对齐（candidate milestone bullet、issue strict frontmatter、review artifact、Real-Environment pass）。
- [x] B7: 固化函数级回归测试 `tests/unit/t-native-path-01.sh`（AT-004），`run.sh native-path` 7/7 绿；对 pre-fix 函数同一输入为 RED（acceptance-4.log）。
- [x] B8: 收口时发现同族缺陷：`bin/issue-sync` 派生路径交给原生 python3 打不开，comment/create/close 静默空转（GitHub 缺收尾评论、platform_ids 未回填）。规范化 ROOT_DIR 为原生形式，真实双平台收口成功（AT-005，acceptance-5.log）；回归测试扩至 9 项。

后续受门禁保护的收口切片（按 pipeline 顺序执行）：
1. `test-pre-merge` 工位 `bin/test-gate run --command "bash docs/system/workspace/scripts/tests/unit/run.sh native-path"` → GREEN（全量套件在 Windows 基线已知失败：develop 3147c0f2a 上同样 35 failed，与本改动无关）
2. `pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded`
3. `wt-close --raw-key 20261201T042749Z`（default env，phase absorbed 后）→ 以真实收尾验证 AT-001 读取路径；install-state 刷新复测受既有 allowlist 缺陷 raw-20261130T150738Z 限制
