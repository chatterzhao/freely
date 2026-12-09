# Tasks: 治理文档与能力真源对齐

- issue_id: I-20261209T032410Z-A

1. **T1 补强 agents parity 断言**：`test-example-runtime-parity.py check_agents` 增加「`AGENTS.md` 与 `docs/system/workspace/AGENTS.md.example` 逐字一致」与「AGENTS.md 无重复 `- docs/B2-docs/`」断言。
2. **T2 补强 project-docs 断言**：`test-project-docs.py` 增加「README 相对路径可解析」与「project-docs 在 AGENTS/README/CONSTITUTION 三分层可检索」断言，外加「ibm-framework.md 无 `物化到 docs/B1-docs/`」断言。
3. **T3 回写真源**：`cp AGENTS.md docs/system/workspace/AGENTS.md.example`（根已先修正）。
4. **T4 修 AGENTS.md**：删重复 `- docs/B2-docs/`；能力目录补 `- docs/project-docs/`。
5. **T5 修 ibm-framework.md:149**：`docs/B1-docs/` → `docs/B2-docs/`。
6. **T6 修 project-docs/README.md 链接**：5 处裸前缀补 `../`（bin→../../bin、docs/system→../system、templates→../../templates）。
7. **T7 登记 project-docs**：README.md 仓库结构、CONSTITUTION.md §5 各加一行 `docs/project-docs/`。
8. **T8 RED→GREEN 证据**：先跑 RED（改测试未改文档），再改文档跑 GREEN，收集 evidence。