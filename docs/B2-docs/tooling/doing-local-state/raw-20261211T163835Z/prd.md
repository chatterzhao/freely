# PRD: Stable local doing labels
- issue_id: I-20261211T163835Z-A
## Goal
doing 标签有官方 CLI + 独立稳定存储 + scan 只读合并 + 1h stale 判断。
## 实现方案
1. doing_local_state.py：state_path=.freely/state/doing-local.json；mark/unmark/get/is_stale/merge_into_scan（只读）。
2. bin/freely-doing 加 mark/unmark/get/stale；runtime dispatch 加 doing-mark/unmark/get/stale。
3. task-lifecycle-scan.py 写 latest.json 前只读合并（失败降级不影响 scan）。
4. 测试 test-doing-local-state.py 16 ok + CLI 端到端。
## Dev-Loop Handoff
- 改动：doing_local_state.py + freely-doing + runtime freely + task-lifecycle-scan.py + 测试
- RED→GREEN：无模块 → 16 ok
