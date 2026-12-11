# Tasks: I-20261211T072539Z-A

- T-001: 修改 owner_lane._home() 在 FREELY_HOME 失效时 fallback 到 project
- T-002: 修改 pr-review-guarded owner fallback 分支，FREELY_HOME 失效时回退到 PROJECT_ROOT 的 agent-table
- T-003: 新增单元测试 test-owner-lane-relocation-fallback.py（RED→GREEN）
- T-004: 跑 RED（基线失败）→ 实现 → GREEN → 全量测试 → PR
