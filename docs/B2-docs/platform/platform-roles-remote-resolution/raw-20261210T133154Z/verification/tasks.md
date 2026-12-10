# Tasks: I-20261210T133154Z-A

- [ ] A1 修正 `platform-roles.sh:13` 根路径 `../../../..` → `../../../../..`（4→5 级）
- [ ] A2 新增 `_freely_platform_resolve_remote <project> <platform>`，镜像 `platform-adapter.py:268-284 remote_name()`（remote 名或 URL 含平台名则命中；单非 all remote 回退；否则空）
- [ ] A3 `freely_platform_primary` 返回解析后的真实 git remote 名（配置缺失时仍空）
- [ ] A4 `freely_platform_ci` 返回解析后的真实 git remote 名（未配置时仍空）
- [ ] A5 `freely_platform_code_remotes` 角色模式只输出 primary 的真实 remote（intake 永不进入）；legacy 枚举全部非 all remote 不变
- [ ] A6 RED→GREEN：扩充 `test-platform-capability-roles.py` 新增 AT-014（运行时解析）/ AT-015（legacy 回归），修复前 RED、修复后 GREEN
- [ ] A7 `freely check-cross-platform` 通过（纯 bash + git，无 GNU-only）
- [ ] A8 RED/GREEN 证据落 `verification/test-evidence/`，`pre-tests.md` red-green-status=green
- [ ] A9 普通 `git add/commit`（不 --no-verify）；不 push / 不 merge / 不建 PR（由工位 owner 执行）
