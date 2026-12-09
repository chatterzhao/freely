# Pre-Tests: acp.args 多元素分隔符统一
- issue_id: I-20261209T080618Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 查询层对多元素 list 字段输出空白分隔的参数串
- acceptance_target: raw 期望「acp.args 多元素能被正确传递为多个独立参数」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 在项目 overlay 声明 [qoder.acp] args = ["--acp", "--dangerously-skip-permissions"]，调用 tool-registry-query.py 查询 acp.args，断言输出为两个空白分隔参数
- target_environment: test-pre-merge-20261209T080618Z-acp-args-multielement
- required_evidence: test-acp-tool-config.py 多元素用例通过，输出为 `--acp --dangerously-skip-permissions`
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py
- expected_output: `[ok] TC14 multi-element acp.args output is space-separated`，全部用例 PASS
- expected_RED_output: `[FAIL] TC14 multi-element acp.args output is space-separated :: val='--acp,--dangerously-skip-permissions'`
- actual_RED_output: `[FAIL] TC14 multi-element acp.args output is space-separated :: val='--acp,--dangerously-skip-permissions'`；`[FAIL] TC14 multi-element acp.args splits into 2 argv :: argv=['--acp,--dangerously-skip-permissions']`；SUMMARY: 18 ok, 2 failed
- actual_output: `[ok] TC14 multi-element acp.args output is space-separated` / `[ok] TC14 multi-element acp.args splits into 2 argv` / SUMMARY: 20 ok, 0 failed
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 在基线代码上运行新增的多元素用例，确认输出仍为逗号串而失败，证明 bug 存在

### acceptance-2
- id: AT-002
- requirement: 单元素 acp.args 工具输出不变
- acceptance_target: raw 验收「单元素工具行为不变（opencode / cline 不回归）」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 查询系统 registry 的 opencode acp.args 与 cline acp.args，断言分别输出 `acp` 与 `--acp`
- target_environment: test-pre-merge-20261209T080618Z-acp-args-multielement
- required_evidence: test-acp-tool-config.py 单元素断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py
- expected_output: `[ok] TC15 single-element acp.args unchanged (opencode/cline)`，全部用例 PASS
- expected_RED_output: 单元素用例在基线即通过（回归保护，非缺陷复现）
- actual_RED_output: `[ok] TC15 single-element acp.args unchanged (opencode)` / `[ok] TC15 single-element acp.args unchanged (cline)`
- actual_output: `[ok] TC15 single-element acp.args unchanged (opencode)` / `[ok] TC15 single-element acp.args unchanged (cline)` / SUMMARY: 20 ok, 0 failed
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护用例在基线通过属预期；缺陷复现由 AT-001 承担

## Unit
- acceptance_target: tool-registry-query.py 的 list 序列化函数输出
- testing_layer: unit
- target_environment: fix/raw-20261209T080618Z-acp-args-multielement
- required_evidence: 直接调用查询脚本断言 stdout 为空白分隔参数
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-acp-args-multielement-query-01.py`，断言 3 项单元测试通过（多元素空白分隔、argv 拆分、单元素回归）。

## Integration
- acceptance_target: overlay 声明 → 查询层 → shell read -ra / Python split 的端到端参数流
- testing_layer: integration
- target_environment: test-pre-merge-20261209T080618Z-acp-args-multielement
- required_evidence: test-acp-tool-config.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行 `python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py`，断言 overlay 声明的多元素 acp.args 经查询层输出后为两个独立参数。

## End-to-End
- acceptance_target: 多元素 acp.args 不再产生非法单 argv（以查询输出与消费层拆分为代理）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080618Z-acp-args-multielement → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 pr-create-guarded / pr-merge-guarded 的 dry-run 与正式门禁收据证明该改动可沿 fix → develop 晋级，无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 消费层为纯字符串拆分，查询输出对齐后无需真实 ACP server 即可验证参数边界；真实 ACP 启动属于下游工具环境，不在本修复边界
1. 以 test-gate run 的 EVIDENCE_SHA256 与 pre-tests 两条 acceptance 的真实输出作替身证据；真实 ACP server 启动属下游环境。
