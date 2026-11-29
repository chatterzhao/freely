# Implementation Decision Note

- issue_id: I-20261129T064402Z-A

## decision

引入 `docs/system/workspace/scripts/lifecycle/dropped_lane.py` 作为 dropped docs-only closeout lane 的唯一判据来源；`phase_gate.py` 改为消费并重新导出；`raw-reconciliation-gate.py` 增加显式 `--dropped-docs-only`；`worktree-common.sh` 统一注入，使三个对账调用点（pr-merge / pr-review / wt-close）零改动生效；`pr-create` / `pr-review` / `wt-close` 各自消费同一相位判据。

## why_this

1. **Q4 门禁失配必须以判据模型解决**：六处硬阻塞共享同一根因（把 closeout 判定证据当实现产物测）。逐处加 `if` 会产生 6 份判据，无法被单一测试锁死。
2. **对账只应按相位判定，不按 git diff**：合并后 `develop...HEAD` 为空，若用 diff 判据，收口阶段 lane 会失效——而收口正是 `wt-close:603` 调用对账的时刻。
3. **注入点收敛在一处**：`worktree-common.sh` 是对账的唯一封装，flag 注入放在这里，避免在 pr-merge / pr-review / wt-close 各写一遍检测代码。
4. **显式 flag + receipt 字段**：只读门禁不得静默改变判据，必须在 receipt 里留下 `lane` 与 `local_checks=skipped`，让"跳过了什么"可审计。

## alternatives

| 方案 | 否决理由 |
|---|---|
| 每个门禁各自加 dropped 特判 | 6 份判据独立演化；`phase_gate.py` 的注释已证明只有测试能锁住等价，代码复制锁不住 |
| 扩 dropped 白名单允许携带 scripts | 给 dropped 开"可改门禁"的后门，破坏唯一边界 |
| 让 closeout 文档补 H1、正文同步到平台 | 已关闭平台 issue 不可改正文；判定证据会被迫退化成平台副本，丢失"为什么 drop" |
| `wt-close --force` 收口（既有路径） | 保留不动，但会丢弃本地判定文档，与"判定证据进 develop"的目标相反 |

## boundary

**in scope**：`dropped_lane.py`（新）、`phase_gate.py`、`raw-reconciliation-gate.py`、`worktree-common.sh`、`pr-create-guarded`、`pr-review-guarded`、`pr-merge-guarded`、`wt-close`、三个测试文件。

**out of scope**：`raw_metadata_contract.py`（终态字段要求不变）、`governance-merge-gate`（白名单保持字面量，由测试绑定）、`platform-adapter.py`（平台写通道不变）、`test-wt-close-dropped-closeout.py`（`--force` 路径断言必须保留）。

## residual_risk

1. **`governance-merge-gate` 仍维护字面量白名单**：靠 `t-phase-gate-01.sh:19-44` 的集合等价断言绑定。若该测试被删除或改写为弱断言，两处会漂移。缓解：`dropped_lane.py` docstring 显式声明该依赖，测试断言保持原样。
2. **`pr-review` 的 lane 分支跳过 I-* 校验**：若历史 dropped raw 仍残留 I-*，lane 不会审查它。缓解：merge gate 仍校验 governance 产物；且 dropped 的 I-* 本不应继续推进。
3. **相位判据不看分支改动**：理论上一个 dropped 分支若偷偷改了代码，对账不会拦。缓解：该职责归 `phase_gate`（Step 0b）与 `governance-merge-gate:1067`，二者仍 fail-closed，已由 AT-001 的 "dropped+code 拒绝" 覆盖。
4. **两条 dropped 通道并存**：运维需知道 `--force`（不进 develop）与正常路径（进 develop）的区别。缓解：`wt-close` 的 lane 分支打印明确原因；issue 正文记录该决断。
