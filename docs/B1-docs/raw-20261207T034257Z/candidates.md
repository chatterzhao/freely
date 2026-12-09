---
candidate_id: C-20261207T034257Z-A
status: promoted
source_raw: raw-20261207T034257Z
created_at: 2026-12-07
milestone: M-20261207T034257Z-A
---

# Candidates — raw-20261207T034257Z

## C-20261207T034257Z-A: daemon stop 候选 pid 变量 set -u 安全初始化

- candidate_format_version: v2
- title: daemon stop 候选 pid 变量未初始化导致 unbound 崩溃
- status: promoted
- design_verdict: bug
- anchor_refs:
  - `docs/system/workspace/scripts/runtime/freely:27`「set -euo pipefail」
  - `docs/system/workspace/scripts/runtime/freely:22220`「local sdir run_dir stop_marker supervisor_candidates sp watchdog_candidates dispatcher_candidates」
  - `docs/system/workspace/scripts/runtime/freely:22281`「if [[ -n "$watchdog_candidates" ]]; then」
  - 复现：GitHub #4824 / Gitee IL067Y「watchdog_candidates: unbound variable」
- decision_reason: 三候选变量只声明未初始化，在无 pid 文件的最常见路径被无条件引用，`set -u` 下必然 unbound；一处空串初始化即可覆盖全部引用点，最小且零副作用。
- next_action: 进入 B2 物化 I-20261207T034257Z-A；实现三个候选变量初始化；补回归测试（RED→GREEN）。
- revisit_trigger: 若未来 stop 路径需要区分"未发现候选"与"候选为空"语义，回 B1 重审。
- acceptance_criteria:
  - `stop_project_runtime()` 中 `supervisor_candidates` / `watchdog_candidates` / `dispatcher_candidates` 在 `set -u` 下始终已初始化。
  - 在无任何 pid 文件的已初始化临时项目上执行 `daemon stop`，不再出现 `unbound variable`。
  - 不引入新功能、不改 stop 的进程回收语义、不改对外命令签名。
- promotion_gate: 回归测试 GREEN，且既有 runtime 相关测试不退化。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 静态确认三变量声明未初始化 + 无条件引用；实测复现 `line 22281: watchdog_candidates: unbound variable`（rc=1）。修复方向为最小空串初始化。
  - verdict: pass
- promoted_issue_id: I-20261207T034257Z-A
- promoted_issue_path: docs/B2-docs/runtime/daemon/raw-20261207T034257Z/issues/I-20261207T034257Z-A.md
- milestone: M-20261207T034257Z-A
- session_refs: []
