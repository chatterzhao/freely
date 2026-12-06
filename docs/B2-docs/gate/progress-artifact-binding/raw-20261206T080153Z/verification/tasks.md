# Tasks: I-20261206T080153Z-A

- issue_id: I-20261206T080153Z-A
- owner: dev-loop

- [ ] T1 在 `governance-merge-gate` 暴露 canonical/legacy progress 路径谓词，并替换 `progress_paths` 硬编码
- [ ] T2 更新 `freely-dev-loop-execution` 情景 B：canonical 路径 + 显式 issue_id/issue_path 绑定
- [ ] T3 新增 `test-progress-gate-binding`：canonical bound 通过、unbound 拒绝
- [ ] T4 新增 `test-progress-path-contract.py`：契约断言与 skill 示例对齐断言
- [ ] T5 更新 `docs/epics-map.svg` 新增 story `gate/progress-artifact-binding`
- [ ] T6 RED→dev→GREEN 证据回写 pre-tests.md 并生成 test-evidence 日志
