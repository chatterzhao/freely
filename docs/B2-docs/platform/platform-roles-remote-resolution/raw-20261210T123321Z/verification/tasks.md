# Tasks: I-20261210T123321Z-A

- [x] T-001 `cmd_feedback` create 分支在 adapter 调用前 `source_config "$SELF_ROOT"`
- [x] T-002 `_primary_platform` 优先取 FREELY_PRIMARY_PLATFORM，缺省回退 configured 首项
- [x] T-003 RED→GREEN：新增 test-feedback-platform-roles.py AT-001..AT-004，修复前 RED、修复后 GREEN
- [x] T-004 `freely check-cross-platform` 通过（纯 bash + env）
- [x] T-005 RED/GREEN 证据落 verification/test-evidence/，pre-tests red-green-status=green
- [x] T-006 普通 git add/commit（不 --no-verify）；不 push / 不 merge / 不建 PR（由工位 owner 执行）
