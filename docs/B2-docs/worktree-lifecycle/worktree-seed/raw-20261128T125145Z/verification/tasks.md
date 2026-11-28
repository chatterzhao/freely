# Tasks — I-20261128T125145Z-A
- T1: 写 AT-001（四象限矩阵）与 AT-002（白名单单源），在 develop 基线跑 RED。
- T2: 新增 `scripts/worktree/phase_gate.py`（纯函数 + CLI，零第三方依赖）。
- T3: `pr-create-guarded` Step 0b 接入模块（模块缺失时回退旧逻辑）。
- T4: AT-002 单元测试锁死白名单与 governance-merge-gate 一致。
- T5: 全量 CI + 封装链收口；随后用新通道解封 cluster-drop 工位。
