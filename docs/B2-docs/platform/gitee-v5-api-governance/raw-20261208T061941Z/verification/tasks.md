# Tasks: I-20261208T061941Z-A Gitee v5 API 使用矩阵与逐项收敛

- owner_issue: I-20261208T061941Z-A
- raw: raw-20261208T061941Z

## 任务分解

1. [T1] 物化 B1（issue.md/brainstorms.md/candidates.md）与 B2（I-*/b-I-*/prd/pre-tests/tasks/IDN/progress）+ milestones + epics-map
   - owner: I-20261208T061941Z-A
   - 关联: AC-1
2. [T2] 产出 `api-usage-matrix.md`（操作方法 → 端点 → 现状 → 目标 → 优先级 → 契约测试点；通道边界、枚举论证、能力缺口结论）
   - owner: I-20261208T061941Z-A
   - 关联: AC-1, AC-5, AC-6
3. [T3] RED：新增 `test-gitee-issue-label.py`、`test-platform-adapter-gitee-api-unified.py` 并确认失败
   - owner: I-20261208T061941Z-A
   - 关联: AC-2, AC-3, AC-5, AC-8
4. [T4] `gitee-issue.py`：COMMAND_NAMES 纳入 label；`api_request` 新增 `json_body`；新增 `repo_path_labels`/`cmd_label` 与 label 子命令
   - owner: I-20261208T061941Z-A
   - 关联: AC-3
5. [T5] `platform-adapter.py`：新增 `gitee_runtime()`/`gitee_enum_timeout_secs()`；`_api` 改 Bearer + 共享 timeout；`_run` 支持 timeout；label 改原子写；枚举传短 timeout
   - owner: I-20261208T061941Z-A
   - 关联: AC-2, AC-3, AC-5
6. [T6] GREEN：全部契约测试通过；既有 search/delete-branch/reopen/search-known-id 不回归；登记 `bin/test-all` CORE/CI_CORE
   - owner: I-20261208T061941Z-A
   - 关联: AC-4, AC-7, AC-8
7. [T7] 写证据日志（RED/GREEN，git add -f）并提交；不执行 pr-create/pr-merge（team-lead 集中协调）
   - owner: I-20261208T061941Z-A
