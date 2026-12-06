# Tasks — I-20261206T064906Z-A

- issue_id: I-20261206T064906Z-A
- owner_issue_path: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/issues/I-20261206T064906Z-A.md

- [x] A1 新增 `test-absorb-finalize-guidance.py`，覆盖 AT-001/AT-002 的 `suggested_command` 结构断言与 `ok/decision` 不变断言
- [x] A2 修改 `pr-create-guarded` Step 0b 失败块，补 promote-finalize / update / close 命令与 absorbed+open 判据，保留 exit 1
- [x] A3 修改 workflow/B1/B2 三个 SKILL 与 `commands.md` 全链路图，写入 `promote-finalize` 作为吸收唯一入口
- [x] A4 修改 `ibm-framework.md` sync 触发表，新增「raw 吸收」一行
- [x] A5 在 test-pre-merge 工位执行 AT-005 端到端回归并写入证据日志
