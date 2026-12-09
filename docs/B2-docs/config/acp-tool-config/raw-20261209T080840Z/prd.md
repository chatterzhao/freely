# PRD: freely init 发现 overlay 工具
- issue_id: I-20261209T080840Z-A
- milestone: M-20261209T080840Z-A
## Goal
修复 init 的 ACP 工具发现调用方式，使 overlay 自定义工具可被发现并自动填 binary 路径。
## 实现方案
将 `_init_acp_tool_setup` 中 `python3 "$registry_query" "$registry" "_list_tools" ""` 改为 `python3 "$registry_query" "$registry" --list`；query 的 `_resolve_registry` 合并 4 层 overlay，自动含自定义工具。
## Dev-Loop Handoff
- phase_state: done_b2_ibm → in_dev
- RED（错误调用必失败）→ 改一行 → GREEN → PR → merge → wt-close
- pre_tests: verification/pre-tests.md
