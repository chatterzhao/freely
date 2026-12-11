# PRD: milestone 确定性收口 + detector 模型修复 + 门禁接线

- issue_id: I-20261210T050048Z-A

## Goal

让「已合并并关闭的 I-*」的 milestone 自动进入正确队列（`status: completed` + `completed_at` + `completed_issues`），并让队列漂移能被强制门禁阻断；同时修复 `governance-check` 的判据模型，使其与仓库历史惯例兼容、能读 frontmatter 真源。

## 实现方案

1. `docs/system/workspace/scripts/quality/governance-check::check_milestone_issue_phase_queue_alignment`
   - phase_state 读取改为 frontmatter 优先、正文 `- phase_state:` 回退。
   - 判据改为「有效队列成员」：committed 条目带 `status: completed` 视为完成索引，`completed_issues` 视为完成索引，未标记 completed 的 committed 为活跃 committed。
   - completed 要求「有完成索引且无活跃 committed」；非 completed 要求「有活跃 committed 且无完成索引」。
2. 新增 `docs/system/workspace/scripts/lifecycle/milestone_close.py` + `bin/milestone-close` + `freely milestone-close <issue-id>` 分发。
   - 校验：I-* `phase_state=completed`、平台 `platform_state=closed`、合并已进入 develop。
   - 原子写回：临时文件 + `os.replace`；同时更新 committed 条目与 `completed_issues`。
   - 校验失败 fail-closed（非零退出，不写文件），平台读取失败记 sync-debt 而非跳过。
3. `docs/system/workspace/scripts/quality/governance-merge-gate` 增加队列对齐检查（强制阻断）。
4. 新增测试 `docs/system/workspace/scripts/tests/test-milestone-closeout-governance.py`（单元 + 集成），并用真实仓库实例 M-20261209T080840Z-A 做 E2E。

## Dev-Loop Handoff

- 分支：`fix/raw-20261210T050048Z-b1`
- 测试命令：`python3 docs/system/workspace/scripts/tests/test-milestone-closeout-governance.py`
- 关键点：`governance-check` 是 shell 脚本内嵌 Python，测试需从临时仓库 fixture 调用；`milestone_close.py` 使用仓库根相对路径，不依赖 cwd。
- 不变量：历史 133/40 项不得因本次改动新增 FAIL（否则门禁接线会全量红）。
