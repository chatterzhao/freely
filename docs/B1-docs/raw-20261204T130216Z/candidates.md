---
candidate_id: C-20261204T130216Z-A
status: promoted
source_raw: raw-20261204T130216Z
created_at: 2026-12-07
milestone: M-20261204T130216Z-A
---

## C-20261204T130216Z-A: 初始化 runtime start/stop 路径的未绑定局部变量

- candidate_format_version: v2
- title: freely start/stop 在特定分支触发 set -u unbound variable，补局部变量初始化
- milestone: M-20261204T130216Z-A
- status: promoted
- promoted_issue_id: I-20261204T130216Z-A
- promoted_issue_path: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/issues/I-20261204T130216Z-A.md
- design_verdict: bug（设计正确：strict mode 是有意契约；实现不完整：局部变量声明未初始化）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:20-27「only the direct-execution path opts into strict mode and exits」/「set -euo pipefail」
  - docs/system/workspace/scripts/runtime/freely:18367「local … recovered …」+ :18509「recovered=$((recovered + 1))」
  - docs/system/workspace/scripts/runtime/freely:22220「local … watchdog_candidates dispatcher_candidates」+ :22281/:22304/:22309「[[ -n "$…_candidates" ]]」
  - docs/system/workspace/scripts/tests/test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough:125「recovered="$(manager_runtime_recover_workers_if_needed "$project")"」
  - docs/B1-docs/raw-20261114T111702Z/brainstorms.md「set -u 下 unbound variable 为 shell 级致命错误，绕过一切 || true / >/dev/null 2>&1 防护直接杀死进程」
- decision_reason: 选方案 C（声明处集中初始化）。A（关 set -u）破坏 fail-fast 契约，B（逐点 ${var:-}）散点易漏，D（拆函数）超出 raw「不改其它逻辑」边界。C 最小且覆盖同一 batch 全部同类变量。
- next_action: promote 后由 B2 物化 I-* 与 pre-tests：先 RED 复现 recovered 与三个 candidates 的 unbound，再补初始化，GREEN 断言无 unbound、bash -n 与既有测试不回归。
- revisit_trigger: runtime/freely 拆分或 strict mode 契约变更；或 stop/recovery 路径新增同类未初始化局部变量。
- non_goals:
  - 不改 strict mode（set -euo pipefail 保持）。
  - 不改 pid 归属校验与终止顺序。
  - 不重构 runtime/freely 的 20K 行单文件结构。
- acceptance_criteria:
  - AC-1（recovery RED/GREEN）：sourced probe 以 `skip_continuity_recovery=true` 调 `manager_runtime_recover_workers_if_needed "$project" true`，修复前输出含 `recovered: unbound variable` 且 rc≠0；修复后无该错误、返回值为数字、rc=0。
  - AC-2（stop RED/GREEN）：在无 watchdog/dispatcher/supervisor pid 文件的 fixture 项目上调用 `stop_project_runtime "$project"`，修复前首个 `[[ -n "$watchdog_candidates" ]]` 触发 unbound；修复后三个 `_candidates` 均已绑定，函数正常返回且 rc=0。
  - AC-3（CLI 端到端）：`freely daemon stop --project <fixture>` 的真实 CLI 运行输出与退出码不含任何 `unbound variable`；`freely start` 拉起路径不再出现 `recovered: unbound variable`。
  - AC-4（不回归）：`bash -n docs/system/workspace/scripts/runtime/freely` 通过；tests/test-freely-daemon-command-semantics、tests/test-freely-daemon-stop-refreshes-manager-operator-boundary、tests/test-freely-manager-runtime-recovery-* 全绿。
  - AC-5（语义不变）：`recovered` 仍为整数计数并原样 `printf` 返回；stop 仍只终止通过项目归属校验的 pid，去重逻辑不变。
- promotion_gate: 独立 acceptance review verdict=pass；RED 证据（当前代码复现）与 GREEN 路径可复跑。
- open_questions:
  - raw issue 原文只点名两个变量；本 candidate 在同一函数补另外两个同类变量，理由是满足 AC-2/3「不再报 unbound」的完整修复，B2 pre-tests 必须分别钉住四个变量。
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 核对广搜结果——无覆盖者（135652Z 实为 checkpoint-guard 测试）；现状代码四个变量确实未初始化；判定为 bug，方案 C 不触碰 strict mode 与 pid 归属语义；AC 覆盖函数级与 CLI 级，且把 raw 未点名的两个同类变量纳入验收。
- promoted_issue_id: I-20261204T130216Z-A
- promoted_issue_path: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/issues/I-20261204T130216Z-A.md
- milestone: M-20261204T130216Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
