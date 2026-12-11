# Candidates

## C-20261210T140952Z-A: ACP v2 入口缺失时显式回退 legacy

- candidate_format_version: v2
- title: 修复 acp-bridge 在 SDK 可用但 v2 入口缺失时静默 SystemExit
- status: promoted
- design_verdict: bug（实现偏差——Phase 1 final 删除 v2 入口后入口点未同步）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/acp-bridge.py:26-32（硬失败）
  - docs/system/workspace/scripts/runtime/acp-bridge.py:4-5（legacy fallback 设计意图）
  - commit 3a3eca930（SDK as hard requirement，删除 v2 入口）
- decision_reason: SDK 可用 + v2 缺席是受支持的配置状态，必须回退同文件 legacy 并给出可操作诊断，不能 SystemExit 再被上层吞成模糊提示
- next_action: B2 物化 I-20261210T140952Z-A + pre-tests + tasks；RED 复现 SystemExit，GREEN 验证回退
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 模拟 SDK 可导入且 v2 路径不存在时，入口点不抛 SystemExit("ACP_SDK_V2_MISSING")
  - 该场景下记录 `sdk_v2_entry_missing` 且 stderr 含可操作诊断（提示 FREELY_ACP_LEGACY_FALLBACK / 恢复入口）
  - 该场景下进入 legacy 分支（同文件实现存在）
  - 显式 FREELY_ACP_LEGACY_FALLBACK=1 行为不变
- promotion_gate: B1 判定继续；acp-bridge.py 为 runtime 文件，需 RED 证据
- open_questions: []
- promoted_issue_id: I-20261210T140952Z-A
- promoted_issue_path: docs/B2-docs/runtime/acp-bridge-fallback/raw-20261210T140952Z/issues/I-20261210T140952Z-A.md
- milestone: M-20261210T140952Z-A
- session_refs: []
