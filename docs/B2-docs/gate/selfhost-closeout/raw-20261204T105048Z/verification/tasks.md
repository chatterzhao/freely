# Tasks — raw-20261204T105048Z

- [x] T1 扩展 `test-meta-scaffold.py`：linked scaffold、阶段一致性、dropped closeout_note
- [x] T2 `raw_metadata_contract.py` 增加 `LINKED_PHASES`，允许 absorbed→dropped 并清空吸收指针
- [x] T3 `governance-merge-gate` 复用 `LINKED_PHASES`，补 dropped linked closeout_note 检查与 dropped-code 分支作用域
- [x] T4 `meta_scaffold.py` 增加 `scaffold_linked` 与 CLI 参数
- [x] T5 更新 `freely-doc-B2_IBM-execution/SKILL.md` 为唯一 YAML 模板并指向 scaffold
- [x] T6 交付 superseded 收口能力（093053Z 实物修正移交 raw-20261204T120324Z / #4833）
- [x] T7 新增 `orphan_prune.py` 与 `test-wt-orphan-prune.py`
- [x] T8 `wt-close` 接入 `--prune-orphan-dir`，默认 dry-run 与四类拒绝
- [x] T9 运行三个测试脚本并保存 evidence
- [x] T10 运行 `bash bin/freely meta check --raw-key 20261204T105048Z`
- [x] T11 清理 `fix-raw-20261130T073134Z` 残留并留痕
- [x] T12 更新 pre-tests actual_output / red-green-status 与 milestone completed_issues
