# PRD: gate range uses merge-base
- issue_id: I-20261211T174336Z-A
## Goal
并发推送下 governance gate 不再把上游编辑误判为本分支改动，减少反复 merge/re-push 循环，门禁强度不变。
## 实现方案
1. governance-merge-gate 新增 _normalize_range(rng)：two-dot A..B → merge-base(A,B)..B；three-dot 原样；失败 fail-open。
2. main() 在 USE_RANGE_VIEW 前 args.range = _normalize_range(args.range)。
3. 测试 test-gate-range-merge-base.py：临时 git repo 模拟 develop 前进 + fix 落后，验证 shared.py（上游编辑）不出现在 changed_paths，own.py 出现；6 ok；cross-raw 9 ok 回归。
## Dev-Loop Handoff
- 改动：governance-merge-gate + 新测试
- RED→GREEN：无 normalizer → 6 ok
- 边界：不跳过 gate；three-dot 不重复处理
