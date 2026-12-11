# PRD: scan 按父 RAW 状态过滤在研 I-* 假任务

## Goal

让 `task-source-scan` 不再把处于正常在研态的 I-* issue 当成「文档错位」任务派给 Manager，同时在真正的孤立/父已终结错位场景仍保留上报。

## 模块

1. **数据采集**：`read_issues_dir` 的 linked 分支增加 `promoted_from` 字段。
2. **父 key 解析**：新增纯函数 `linked_parent_raw_key(i_iss) -> str`，优先级 `promoted_from` → `source_raw` → 名称 `I-{raw_key}-{suffix}`。
3. **过滤判定**：I-* 循环在 `phase not in LINKED_TERMINAL_PHASES` 时，先解析父 key；父 RAW 为 absorbed、非终态、有 active worktree，或父不存在/无关系 → `continue`；否则上报。

## 非目标

- 不改生命周期契约/门禁；不改 `RAW_TERMINAL_PHASES` / `LINKED_TERMINAL_PHASES`。
- 不实现独立的孤儿 I-* 扫描。

## 验收映射

AT-001 覆盖模块 1+2；AT-002 覆盖模块 3 的跳过与保留上报两侧。
