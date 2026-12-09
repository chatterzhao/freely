# PRD: Gitee v5 API 使用矩阵与逐项收敛

- issue_id: I-20261208T061941Z-A
- raw: raw-20261208T061941Z (Gitee IL1A4W / GitHub #5007)
- epic/story: platform / gitee-v5-api-governance

## Goal

以实测/官方文档为准，产出可验收的 Gitee v5 API 使用矩阵；统一两通道的 token/timeout 策略；
label 改用原子端点消除读-改-写竞态；约束三处全量枚举为有界降级；对能力缺口给出书面结论。
所有改动不破坏既有 PR 流程与 get/list/create/update/comment/delete-comment/close/reopen/delete-branch 语义。

## 实现方案

1. 文档：
   - `api-usage-matrix.md`（操作方法 → v5 端点 → 当前实现 → 目标实现 → 优先级 → 契约测试点；
     通道边界、全量枚举不可替代论证、能力缺口结论、RED→GREEN 状态）。
   - B1（brainstorms.md、candidates.md）与 B2（I-*、b-I-*、prd、pre-tests、tasks、IDN、progress）、
     `docs/milestones.md`、`docs/epics-map.svg`。
2. `docs/system/workspace/scripts/runtime/gitee-issue.py`：
   - `COMMAND_NAMES` 纳入 `label`；`api_request` 新增 `json_body`（JSON 数组，Bearer + 可配 timeout 不变）；
   - 新增 `repo_path_labels` 与 `cmd_label`（add→POST / replace→PUT / remove→DELETE / list→GET）。
3. `docs/system/workspace/scripts/sync/platform-adapter.py`：
   - 新增 `gitee_runtime()`（单次加载 gitee-issue.py，复用 `request_timeout_secs()`）与
     `gitee_enum_timeout_secs()`（默认 5s，env 可配）；
   - `_api` 改 Bearer header、token 不进 URL、默认复用共享 timeout；`_run` 支持 `timeout=`；
   - `add_label`/`remove_label` 改原子 `label` 子命令，删除 `_current_labels`；
   - `ensure_pr`/`list_open_issues`/`list_open_issue_records` 枚举读传短 timeout；
   - `merge_pr`/`close_pr` 保留 skipped。
4. 测试：`test-gitee-issue-label.py`、`test-platform-adapter-gitee-api-unified.py`；登记进
   `bin/test-all` CORE/CI_CORE（含已落地的 search 两测试）。

## Dev-Loop Handoff

- RED：新增测试在未实现时 9 errors + 6 failures/4 errors（见 `verification/test-evidence/red-*.log`）。
- GREEN：11 + 15 测试全绿；既有 search 17/2 与 delete-branch/reopen/search-known-id 8/2/3 全绿。
- 无 waiver、无 scope-skipping；合并/PR 由 team-lead  centrally 协调，本工位不执行。
