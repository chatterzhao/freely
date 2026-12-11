# Candidates

## C-20261210T122017Z-A: freely issue-index 子命令接线

- candidate_format_version: v2
- title: 修复 AGENTS 声明的 freely issue-index 未接线（unknown command）
- status: promoted
- decision_reason: AGENTS「常用工具路径」声明 `freely issue-index` 可执行，但 `bin/freely` thin 分发块无 `issue-index` 分支、runtime case 分发表亦无，实跑报 `unknown command`；底层 `bin/issue-index` 与 lifecycle 脚本存在且正确，缺陷在入口接线，且 wrapper 未传 `--project` 会把索引落到错误项目根。
- next_action: 修改 `bin/freely` 补 thin 分发 + `bin/issue-index` 补 `--project "$ROOT_DIR"` + 新增 dispatch 测试 → pr-create → pr-review → pr-merge
- revisit_trigger: N/A（已 promote）
- design_verdict: bug（入口接线缺失，设计正确实现未跟）
- anchor_refs:
  - AGENTS.md「常用工具路径」`freely issue-index — Issue 索引管理`
  - bin/freely:93-104（thin 分发块，含 issue-adopt/credentials-setup/wt-adopt-pr）
  - bin/issue-index:1-4
  - docs/system/workspace/scripts/lifecycle/issue-index:13
  - https://github.com/chatterzhao/freely/issues/5324
- acceptance_criteria:
  - `bin/freely` 的 thin 分发块含 `issue-index` 分支，转发到 `bin/issue-index`
  - `bin/issue-index` 向 lifecycle 脚本传 `--project "$ROOT_DIR"`
  - `freely issue-index` 实跑退出码 0，不再报 `unknown command`
  - 新增 dispatch 测试在基线（未修）报 FAIL、修复后 PASS
  - 不改 lifecycle 脚本逻辑、不改 runtime 分发表、check-bin-projection 等检查保持通过
- promotion_gate: B1 判定继续，无覆盖者；实现设计正确，无反向依赖
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: AGENTS 声明、bin/freely thin 分发清单、runtime 分发表、bin wrapper 四处交叉比对，确认缺陷是单点入口接线遗漏，底层实现无需改
  - verdict: pass
- promoted_issue_id: I-20261210T122017Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/issues/I-20261210T122017Z-A.md
- milestone: M-20261210T122017Z-A
- session_refs: []
