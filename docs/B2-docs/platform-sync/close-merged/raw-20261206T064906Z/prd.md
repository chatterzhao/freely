# PRD — 吸收归属与 content_diverged 处置引导

- issue_id: I-20261206T064906Z-A

## Goal

让「raw 吸收后平台副本仍 open」这一事实在门禁处可诊断、可恢复、可预防：B1/B2 引导明确要求 `promote-finalize`，`content_diverged` 给出可执行命令，pr-create 失败块给出特征判据；判定逻辑零变化。

## 用户场景

1. 执行者在有凭证环境按 B1/B2 吸收 raw：skill 明示必须执行 `freely issue-sync promote-finalize <raw_id>`；无凭证时必须记 sync-debt 并留待办，不能只改 frontmatter。
2. 执行者因历史原因手工改了 frontmatter，pr-create Step 0b 报 `content_diverged`：日志直接给出「本地 absorbed + 平台 open ⇒ 未走 promote-finalize」和两条封装命令，无需人工猜方向。
3. 维护者跑回归：`ok` / `decision` 与基线一致，所有既有 fail-closed 测试保持通过。

## 实现方案

- `raw_reconciliation.py`：两个 `content_diverged` 分支补 `suggested_command`。
- `pr-create-guarded`：Step 0b 失败块追加判据与命令。
- 文档：workflow / B1 / B2 SKILL、`commands.md` 全链路图、`ibm-framework.md` sync 触发表。
- 测试：新增结构断言测试，既有 reconciliation 测试作护栏。

## Dev-Loop Handoff

1. 先运行新测试确认 RED（字段/文案/文档均缺失）。
2. 按上列 5 个文件（3 SKILL + commands + ibm-framework）与 2 个实现文件（raw_reconciliation.py、pr-create-guarded）修改。
3. GREEN：新测试 + `test-raw-title-normalize.py` + `test-raw-reconciliation.py` 全绿，证据写入 `verification/test-evidence/`。
4. 不写 `pre-tests.md`，不手工改门禁判定。
