# PRD: scan 远端认领守卫

## Goal
消除「平台无 doing label 但远端已有 fix/feature 分支」导致的重复开工与分支分叉。

## 实现方案
1. task-lifecycle-scan.py 新增 list_remote_claimed_keys(project) → dict[raw_key, list[branch]]。
2. scan() 计算 remote_claims；fresh 分支命中则 emitting doing item（ready=false, doing=true, claimed_by=remote_branch, remote_branches=[...]）。
3. CLI 增加 --include-claimed；scan(project, label, include_claimed)。

## Dev-Loop Handoff
- RED: 测试先跑，断言基线无该字段/不排除远端分支 key（FAIL）。
- dev: 新增函数与分支 + 测试脚本。
- GREEN: 测试 3/3 PASS；跑真实 scan 验证远端分支 key 标 doing。
