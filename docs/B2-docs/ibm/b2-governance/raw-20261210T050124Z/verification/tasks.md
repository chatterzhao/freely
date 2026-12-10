# Tasks: I-* 模板验收章节使用 pre_tests_path 真源

- issue_id: I-20261210T050124Z-A

- [ ] A1 `test-meta-scaffold.py` 增加断言：linked `## 验收` 段包含传入 pre_tests_path
- [ ] A2 修改 `scaffold_linked()` 正文使用 `pre_tests_path`
- [ ] A3 跑 RED 记录证据（AT-001/AT-002 失败）
- [ ] A4 跑 GREEN 记录证据（AT-001/AT-002 通过）
- [ ] A5 交叉验证：全仓不再有新建 I-* 模板硬编码相对路径