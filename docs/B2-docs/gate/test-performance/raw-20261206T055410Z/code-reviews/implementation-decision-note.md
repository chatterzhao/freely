# Implementation Decision Note — I-20261206T055410Z-A

- issue_id: I-20261206T055410Z-A

## Implementation Decision Note

- decision: RED probe 调用 `run.sh` 时加 `zz-probe` prefix filter，只跑注入的单个失败测试。
- why_this: 断言目标只是「runner 能在测试失败时变红」，与语料库规模无关；run.sh 原生支持 prefix filter，1 个测试即可完整验证该能力，且不受无关测试稳定性干扰。实测 `run.sh zz-probe` 输出 `=== unit: 1 file(s), 1 ok, 1 failed`、rc=1、含失败标记，与原断言完全吻合。
- alternatives_considered:
  - 给 RED probe 加缓存 → 否决：缓存可能重放绿结果，削弱变红验证，违反 fail-closed。
  - 提高 600s timeout → 否决：只掩盖慢，不修根因；raw-125040Z 验收原则禁止。
  - 拆分 test-runtime-tdd-evidence.py → 否决：超出本 raw 范围，静态断言已足够钉住契约。
- boundary_non_goals: 不改 run.sh filter 语义；不删弱任何既有断言；不降低 CI_CORE；端到端第一段 GREEN corpus 的慢由 raw-125040Z 覆盖。
- residual_risk: 本机 python 冷启动退化（32-49s）时，test-runtime-tdd-evidence.py 第一段 GREEN corpus 仍 >10 分钟；本修复只解决第二段 RED probe。端到端全量绿需环境恢复后验证。
