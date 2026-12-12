# PRD: doing TOCTOU mitigation
- issue_id: I-20261211T163827Z-A
## Goal
agent 可在 wt-create 前用本地 doing 缓存先占住任务，带 marked_at；被抢占时按 1h 判断，缩小 TOCTOU 窗口。
## 实现方案
1. 复用 doing_local_state.py（mark/get/stale/merge_into_scan）：stable state 独立 scan 快照。
2. CLI doing mark/unmark/get/stale + scan 只读合并。
3. CAS guidance：平台 label claim 无 compare-and-set；agent 在 claim 被拒时读取本地标记 + doing-status，若 holder 非己且 marked_at<1h 则跳过该任务选下一个；若>1h 可询问抢单。此 guidance 写入本 prd，不改平台写语义。
4. 测试 test-doing-local-state.py 16 ok。
## Dev-Loop Handoff
- 改动：doing_local_state.py + CLI dispatch + scan 合并 + 测试（复用 163835Z）
- RED→GREEN：无本地缓存 → 16 ok
