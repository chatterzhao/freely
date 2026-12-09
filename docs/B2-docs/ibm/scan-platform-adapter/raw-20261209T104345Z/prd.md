# PRD: scan 排除 doing 标签并支持 label 参数

## Goal
平台 open issue 的 `labels` 必须随 `list_open_issue_records()` 一起带出（Gitee + GitHub 含 REST 回退）；`task-source-scan` 默认排除带 `doing` 的候选，显式 `--label <name>` 时按该标签过滤且不再隐式排除 doing。避免自驱 scan 抢占他人已认领任务。

## 实现方案
1. `platform-adapter.py` 新增 `issue_label_names(raw_labels)`：把 GitHub label 对象 / Gitee label 名统一规范为小写名称列表。
2. 三处 record 构造（GitHub REST 回退、GitHub GraphQL 主路径、Gitee CLI 分页）统一加 `"labels": issue_label_names(issue.get("labels"))`。
3. `task-lifecycle-scan.py` 新增纯函数 `filter_open_issues_by_label(platform_issues, label=None)`：
   - `label is None`：排除含 `doing` 的 issue；
   - 显式 `label`：只保留含该标签的 issue（不做 doing 隐式排除）。
4. `get_platform_open_issues(project, label=None)` 在读通道后应用过滤；`scan(project, label=None)` 与 CLI `--label` 贯通。

## Dev-Loop Handoff
- 实现文件：`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`。
- 测试：`docs/system/workspace/scripts/tests/test-scan-label-filter.py`。
- RED：`issue_label_names` / `filter_open_issues_by_label` 不存在 → AttributeError。
- GREEN：全部断言 PASS；Gitee/GitHub record 均含 labels。
