# Tasks: scan 父状态过滤

- A1: `read_issues_dir` linked 分支补采 `promoted_from`
- A2: 新增纯函数 `linked_parent_raw_key(i_iss)`（promoted_from → source_raw → I-* name 正则）
- A3: I-* 循环加父状态判定（absorbed / 非终态 / worktree / 未知父 → skip）
- A4: 新增 AT-001 单测与 AT-002 集成测试，跑 RED→GREEN
- A5: 全量 scan 相关测试回归 + 真实项目 scan 复验（i_non_terminal 假任务消失）
