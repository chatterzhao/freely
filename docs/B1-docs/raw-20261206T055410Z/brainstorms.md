---
b1_id: B1-20261206T055410Z
phase_state: completed
source_raw: raw-20261206T055410Z
source_url: https://github.com/chatterzhao/freely/issues/4857
produced_candidate: C-20261206T055410Z-A
created_at: 2026-12-06
---

# B1_IBM: RED probe 用 filter 只跑单个测试

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 被测测试 | `test-runtime-tdd-evidence.py`, `runner_checks`, `probe_dir`, `zz-probe` | `docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py` |
| 消费者 | `bin/test-all --ci`, `CI_CORE`, `test-runtime-unit` | `bin/test-all` |
| runner 能力 | `run.sh <prefix>`, `filter`, `--list` | `docs/system/workspace/scripts/tests/unit/run.sh` |
| 历史决策 | `raw-20261202T125040Z`, `run_cached.sh`, 两轮 unit 套件 | `docs/B1-docs/raw-20261202T125040Z/issue.md` |

**怀疑多份文档**：是。125040Z 覆盖了"两轮 unit 套件导致 37min"，但其修复只把第一轮 GREEN 改为缓存版；第二轮 RED probe 仍故意绕缓存全跑，注释明确写"never served from cache"。

| 层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `test-runtime-tdd-evidence.py:126-153` | 现状真源 |
| runner 契约 | `unit/run.sh:16-40`（prefix filter） | 可用能力 |
| 历史文档 | raw-20261202T125040Z | 意图背景，已 completed/closed |

**矛盾清单**：断言目标是"runner 能在测试失败时变红"（单点），实现代价却是复制整个 unit 目录并跑全部 44 个测试。run.sh 早已具备 prefix filter，未被使用。

## 1. 观察

- 本机连续 3 次全量 `bin/test-all --ci`（合计约 2.5 小时）均卡在 `test-runtime-tdd-evidence.py` 的 RED probe：`subprocess.TimeoutExpired ... run.sh timed out after 600 seconds`。
- 失败是超时而非断言失败；三个超时测试单独跑均 43s 绿，代码无回归。
- 实测 `bash run.sh zz-probe` 只跑 1 个测试（0.1s），返回 rc=1 且输出含 "probe fails on purpose"——完全满足原断言。

## 2. 设计意图结论

断言本身（fail-closed：rc≠0 + failure marker）正确，必须保留。缺陷纯粹在验证路径的成本：为证明单点能力重放整个语料库。缩小到 1 个 injected 测试后：
- 验证更精确（不受无关测试稳定性干扰）；
- 门禁强度不降（断言不变）；
- 慢环境可用性大幅提升。

## 3. 方案选择

- 候选 A（采用）：RED probe 调用加 `zz-probe` prefix filter，只跑注入的失败测试。
- 候选 B（否决）：给 RED probe 也加缓存——会削弱"能变红"的验证（缓存可能重放绿结果），违反 fail-closed。
- 候选 C（否决）：提高 600s timeout——只是掩盖慢，不修根因，且被 raw-125040Z 的验收原则禁止。

## 4. 边界

- 不改 run.sh 的 filter 语义（顺带发现的 `--list` 与 prefix 不能共存是非阻塞 quirk，留给后续评估）。
- 不删、不弱化 test-runtime-tdd-evidence.py 的任何断言。
- 不降低 CI_CORE 覆盖。
